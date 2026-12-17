import json
from pathlib import Path

import streamlit as st

from classifier import diagnose, diagnose_followup, load_questions, load_misconceptions

DATA_DIR = Path(__file__).parent.parent / "data"

st.set_page_config(page_title="Misconception Radar", page_icon="🎯", layout="wide")

st.title("🎯 Misconception Radar")
st.caption(
    "Diagnoses *why* a conceptual physics answer is wrong — including compound "
    "and right-answer-wrong-reasoning cases — then checks whether a Socratic "
    "nudge actually resolved it."
)

taxonomy = load_misconceptions()
questions = load_questions()["questions"]

with st.sidebar:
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
        st.subheader("Benchmark accuracy")
        st.metric("Exact-match rate", f"{results['taxonomy_classifier']['overall_exact_match_rate']:.0%}")
        st.caption(f"on {results['n_cases']} labeled synthetic cases — see eval.py")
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

    if st.button("Diagnose", type="primary"):
        if not student_answer.strip() or not q_prompt.strip() or not q_correct.strip():
            st.warning("Fill in the question, correct answer, and student answer first.")
        else:
            with st.spinner("Analyzing reasoning..."):
                try:
                    result = diagnose(q_prompt, q_correct, student_answer)
                    st.session_state.diagnosis = result
                    st.session_state.followup_diagnosis = None
                    st.session_state.q_prompt = q_prompt
                    st.session_state.q_correct = q_correct
                    st.session_state.original_answer = student_answer
                except RuntimeError as e:
                    st.error(str(e))

    result = st.session_state.diagnosis
    if result:
        if result.is_correct:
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

        if result.socratic_followup:
            st.markdown("---")
            st.markdown("**Socratic follow-up for the student:**")
            st.markdown(f"> {result.socratic_followup}")

            student_reply = st.text_area(
                "Student's reply to the follow-up (multi-turn verification):",
                key="student_reply",
                height=100,
            )
            if st.button("Re-diagnose after reply"):
                if student_reply.strip():
                    with st.spinner("Checking if the nudge worked..."):
                        followup = diagnose_followup(
                            st.session_state.q_prompt,
                            st.session_state.q_correct,
                            st.session_state.original_answer,
                            result,
                            student_reply,
                        )
                        st.session_state.followup_diagnosis = followup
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
                st.write(sorted(before_ids) or "✅ correct")
            with c2:
                st.markdown("**After:**")
                st.write(sorted(after_ids) or "✅ correct")
            if fu.is_correct and not result.is_correct:
                st.success("🎉 Misconception resolved after the Socratic nudge.")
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
    st.markdown(
        "Shows **which misconceptions are dragging down the whole class**, not just one "
        "student at a time — a radar/heatmap view over a batch of responses."
    )

    results_path = DATA_DIR / "classroom_results.json"
    if not results_path.exists():
        st.warning(
            "No precomputed classroom results yet. Run `python3 scripts/precompute_classroom.py` "
            "with your API key set, or click below to run it live now (25 LLM calls)."
        )
        if st.button("Run live analysis on the 25-student batch now"):
            with st.spinner("Diagnosing 25 student responses — this calls the LLM 25 times..."):
                batch = json.loads((DATA_DIR / "classroom_batch.json").read_text())["responses"]
                q_by_id = {q["id"]: q for q in questions}
                from collections import Counter
                counter = Counter()
                per_student = []
                for resp in batch:
                    q = q_by_id[resp["question_id"]]
                    try:
                        d = diagnose(q["prompt"], q["correct_answer"], resp["answer"])
                    except RuntimeError as e:
                        st.error(str(e))
                        st.stop()
                    for mid in d.misconception_ids:
                        counter[mid] += 1
                    per_student.append({
                        "student_id": resp["student_id"], "question_id": resp["question_id"],
                        "misconceptions": d.misconception_ids, "is_correct": d.is_correct,
                    })
                result = {"n_students": len(batch), "misconception_frequency": dict(counter), "per_student": per_student}
                results_path.write_text(json.dumps(result, indent=2))
                st.rerun()
    else:
        results = json.loads(results_path.read_text())
        freq = results["misconception_frequency"]
        name_by_id = {m["id"]: m["name"] for m in taxonomy["misconceptions"]}

        all_ids = [m["id"] for m in taxonomy["misconceptions"]]
        values = [freq.get(mid, 0) for mid in all_ids]
        labels = [name_by_id[mid] for mid in all_ids]

        try:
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
        except ImportError:
            st.bar_chart({"count": dict(zip(labels, values))})

        st.markdown("**Raw counts:**")
        for mid, count in sorted(freq.items(), key=lambda x: -x[1]):
            st.write(f"- {name_by_id.get(mid, mid)}: **{count}** / {results['n_students']} students")

        if st.button("Re-run live (refresh the numbers above)"):
            results_path.unlink()
            st.rerun()

        with st.expander("Per-student breakdown"):
            st.json(results["per_student"])
