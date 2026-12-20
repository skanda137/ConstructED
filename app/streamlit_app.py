import json
import os
from pathlib import Path

import streamlit as st

from classifier import diagnose, diagnose_followup, load_questions, load_misconceptions

DATA_DIR = Path(__file__).parent.parent / "data"

st.set_page_config(page_title="Misconception Radar", page_icon="🎯", layout="wide")

# Community Cloud stores top-level secrets here; export only the supported settings.
try:
    for setting in ("LLM_API_KEY", "LLM_PROVIDER", "LLM_MODEL", "LLM_BASE_URL"):
        if setting in st.secrets and setting not in os.environ:
            os.environ[setting] = str(st.secrets[setting])
except FileNotFoundError:
    pass

api_ready = bool(os.environ.get("LLM_API_KEY"))
if not api_ready:
    st.info("Live diagnosis needs a model API key. You can still explore the questions and saved benchmark.")


def show_model_error(error):
    # Provider exceptions may include request details. Keep those out of the public page.
    if isinstance(error, (ValueError, TypeError, KeyError, AttributeError)):
        st.error("The model returned an invalid diagnosis. Please try again.")
    else:
        st.error("Diagnosis could not finish. Check the model configuration, connection, and provider quota, then retry.")


st.title("🎯 Misconception Radar")
st.caption(
    "Diagnoses *why* a conceptual physics answer is wrong — including compound "
    "and right-answer-wrong-reasoning cases — then checks whether the next reply "
    "shows improved reasoning."
)

taxonomy = load_misconceptions()
questions = load_questions()["questions"]

with st.sidebar:
    if api_ready:
        st.caption(f"Live provider: {os.environ.get('LLM_SERVICE', os.environ.get('LLM_PROVIDER', 'Configured provider'))}")
        if os.environ.get("LLM_MODEL"):
            st.caption(f"Model: {os.environ['LLM_MODEL']}")
    st.subheader("About")
    st.write(
        "Built for ConstructEd 2026. Misconception taxonomy mapped to exact "
        "Force Concept Inventory codes (Hestenes, Wells & Swackhamer, 1992, Table II)."
    )
    st.subheader("Known misconceptions tracked")
    for m in taxonomy["misconceptions"]:
        st.markdown(f"- **{m['name']}** (`{m['fci_code']}`, items {m['fci_items']})")
    eval_path = DATA_DIR / "eval_results.json"
    if eval_path.exists():
        results = json.loads(eval_path.read_text())
        st.subheader("Saved synthetic benchmark")
        st.metric("Exact-match rate", f"{results['taxonomy_classifier']['overall_exact_match_rate']:.1%}")
        st.caption(f"on {results['n_cases']} labeled synthetic cases — see eval.py")
        st.caption("Saved historical results; these do not benchmark the currently selected live model.")
    else:
        st.info("Run `python3 eval.py` to populate benchmark metrics here.")

tab_student, tab_teacher = st.tabs(["🧑‍🎓 Student Diagnosis", "🧑‍🏫 Teacher Radar View"])

# ----------------------------------------------------------------------------
# STUDENT DIAGNOSIS TAB
# ----------------------------------------------------------------------------
with tab_student:
    use_custom = st.toggle("Use a custom question instead of the seed bank", value=False)

    if use_custom:
        col1, col2 = st.columns(2)
        with col1:
            q_prompt = st.text_area("Your question:", height=100,
                                     placeholder="e.g. A box slides down a frictionless ramp...")
        with col2:
            q_correct = st.text_area("Correct answer / reasoning:", height=100,
                                      placeholder="What should a sound answer say?")
    else:
        q_options = {q["prompt"]: q for q in questions}
        selected_prompt = st.selectbox("Pick a conceptual question:", list(q_options.keys()))
        q = q_options[selected_prompt]
        q_prompt, q_correct = q["prompt"], q["correct_answer"]
        st.markdown(f"**Question:** {q_prompt}")

    student_answer = st.text_area(
        "Student's answer (paste or type a free-text response):",
        placeholder="e.g. At the top of its path the ball has zero velocity, so it has zero acceleration too.",
        height=120,
        key="student_answer",
    )

    if "diagnosis" not in st.session_state:
        st.session_state.diagnosis = None
        st.session_state.followup_diagnosis = None

    current_inputs = (q_prompt, q_correct, student_answer)
    if st.session_state.get("diagnosed_inputs") != current_inputs:
        st.session_state.diagnosis = None
        st.session_state.followup_diagnosis = None
        st.session_state.pop("student_reply", None)

    if st.button("Diagnose", type="primary", disabled=not api_ready):
        if not student_answer.strip() or not q_prompt.strip() or not q_correct.strip():
            st.warning("Fill in the question, correct answer, and student answer first.")
        else:
            with st.spinner("Analyzing reasoning..."):
                try:
                    st.session_state.diagnosis = None
                    st.session_state.followup_diagnosis = None
                    st.session_state.pop("student_reply", None)
                    result = diagnose(q_prompt, q_correct, student_answer)
                    st.session_state.diagnosed_inputs = current_inputs
                    st.session_state.diagnosis = result
                    st.session_state.followup_diagnosis = None
                    st.session_state.q_prompt = q_prompt
                    st.session_state.q_correct = q_correct
                    st.session_state.original_answer = student_answer
                except Exception as e:
                    show_model_error(e)

    result = st.session_state.diagnosis
    if result:
        if result.needs_clarification:
            st.info("More reasoning needed: " + result.explanation)
        elif result.is_correct:
            st.success("✅ No known misconception detected — reasoning looks sound.")
        elif result.misconceptions:
            for hit in result.misconceptions:
                if hit.id == "novel":
                    st.info(f"🆕 Novel misconception detected (not in taxonomy), confidence {hit.confidence:.0%}")
                else:
                    st.error(f"🎯 **{hit.name}** (`{hit.id}`) — confidence {hit.confidence:.0%}")
            st.write(f"**Why:** {result.explanation}")
        else:
            st.warning("Model returned no misconceptions but did not mark the answer correct — check raw output below.")

        for hit in result.misconceptions:
            st.write("Evidence in the student’s words:")
            st.text(hit.evidence_quote)
        if result.misconceptions:
            st.caption("Confidence is reported by the model and has not been calibrated against real student data.")

        if result.socratic_followup or result.clarification_question:
            st.markdown("---")
            st.markdown("**Socratic follow-up for the student:**")
            st.markdown(f"> {result.clarification_question or result.socratic_followup}")

            student_reply = st.text_area(
                "Student's reply to the follow-up (multi-turn verification):",
                key="student_reply",
                height=100,
            )
            if st.session_state.get("checked_reply") != student_reply:
                st.session_state.followup_diagnosis = None
            if st.button("Re-diagnose after reply", disabled=not api_ready):
                if student_reply.strip():
                    with st.spinner("Checking if the nudge worked..."):
                        try:
                            followup = diagnose_followup(
                                st.session_state.q_prompt,
                                st.session_state.q_correct,
                                st.session_state.original_answer,
                                result,
                                student_reply,
                            )
                            st.session_state.followup_diagnosis = followup
                            st.session_state.checked_reply = student_reply
                        except Exception as e:
                            st.session_state.followup_diagnosis = None
                            show_model_error(e)
                else:
                    st.warning("Enter the student's reply first.")

        fu = st.session_state.followup_diagnosis
        if fu:
            st.markdown("---")
            st.markdown("**Before → After**")
            before_ids = set(result.misconception_ids)
            after_ids = set(fu.misconception_ids)
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Before:**")
                st.write("Needs clarification" if result.needs_clarification else (sorted(before_ids) or "✅ correct"))
            with c2:
                st.markdown("**After:**")
                st.write("Needs clarification" if fu.needs_clarification else (sorted(after_ids) or "✅ correct"))
            if fu.needs_clarification:
                st.info("More reasoning needed: " + fu.clarification_question)
            elif fu.is_correct and not result.is_correct:
                st.success("The reply now appears to use sound reasoning. Lasting understanding has not been measured.")
            elif after_ids == before_ids:
                st.warning("⚠️ Same misconception(s) persist — the nudge didn't land.")
            else:
                st.info("↔️ Misconception shifted (partially resolved or changed) — see explanation.")
            st.write(f"**Explanation:** {fu.explanation}")
            if fu.socratic_followup:
                st.markdown(f"> {fu.socratic_followup}")

        with st.expander("Raw model output (debug)"):
            st.code(result.raw_model_output)
            if fu:
                st.code(fu.raw_model_output)

# ----------------------------------------------------------------------------
# TEACHER RADAR VIEW TAB
# ----------------------------------------------------------------------------
with tab_teacher:
    st.markdown("Misconception frequency across **25 simulated student responses**. This is demo data, not a real classroom study.")

    results_path = DATA_DIR / "classroom_results.json"
    if not results_path.exists():
        st.info("The teacher chart will appear after classroom analysis has been generated. Run the classroom precompute script with a model API key before deploying.")
    else:
        results = json.loads(results_path.read_text())
        freq = results["misconception_frequency"]
        name_by_id = {m["id"]: m["name"] for m in taxonomy["misconceptions"]}

        all_ids = [m["id"] for m in taxonomy["misconceptions"]]
        values = [freq.get(mid, 0) for mid in all_ids]
        labels = [name_by_id[mid] for mid in all_ids]

        import plotly.graph_objects as go
        fig = go.Figure(data=go.Scatterpolar(
            r=values + [values[0]],
            theta=labels + [labels[0]],
            fill="toself",
            name="Class-wide frequency",
        ))
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, max(values + [1])])),
            showlegend=False,
            title=f"Misconception frequency across {results['n_students']} students",
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("**Raw counts:**")
        for mid, count in sorted(freq.items(), key=lambda x: -x[1]):
            st.write(f"- {name_by_id.get(mid, mid)}: **{count}** / {results['n_students']} students")

        with st.expander("Per-student breakdown"):
            st.json(results["per_student"])
