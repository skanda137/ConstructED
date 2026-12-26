import { useEffect, useMemo, useRef, useState } from "react";
import type { FormEvent } from "react";
import {
  AnswerXray,
  ExplodedDiagnosis,
  MoonLanding,
  ParticleRadar,
  useReducedMotion,
} from "./effects";
import { teacherActions } from "./teacherActions";
import {
  ArrowDownToLine,
  ArrowRight,
  BookOpen,
  Check,
  CheckCheck,
  ChevronDown,
  ChevronRight,
  CircleHelp,
  Crosshair,
  FlaskConical,
  Lightbulb,
  LoaderCircle,
  Menu,
  Pause,
  Play,
  Plus,
  Radar,
  RotateCcw,
  Search,
  SlidersHorizontal,
  Sparkles,
  UsersRound,
  X,
} from "lucide-react";
import type { Bootstrap, Concept, Diagnosis, Result, Student } from "./types";

const titles = [
  "A ball at its highest point",
  "A box moving at constant speed",
  "Two objects in free fall",
  "A truck and a car collide",
  "A ball moving in a circle",
  "A rocket drifting in space",
  "Pushing an immovable wall",
  "A book resting on a table",
];
const samples = [
  "At the top the ball stops moving, so its acceleration is zero.",
  "There must be a net forward force, otherwise the moving box would stop.",
  "They land together because with no air there is no gravity, so weight stops mattering.",
  "The truck pushes harder on the car because it has more mass.",
  "An outward centrifugal force pushes the ball away from the center.",
  "The rocket slowly stops once its stored force runs out.",
  "The wall cannot push back because it is not moving.",
  "The table always exerts the same normal force regardless of the number of books.",
];
const shortNames: Record<string, string> = {
  impetus_force: "Stored force",
  motion_implies_force: "Force & motion",
  heavier_falls_faster: "Free fall",
  mass_implies_force: "Mass & force",
  centrifugal_force: "Circular motion",
  velocity_acceleration_confusion: "Velocity & acceleration",
  obstacles_no_force: "Passive obstacles",
  only_active_agents_exert_force: "Passive forces",
  novel: "Unfamiliar error",
};
type TransferQuestion = { id: string; prompt: string };
type Page = "student" | "teacher" | "library";
const readPage = (): Page => {
  const view = new URLSearchParams(window.location.search).get("view");
  return view === "teacher" || view === "library" ? view : "student";
};

async function request<T>(path: string, body?: unknown): Promise<T> {
  const response = await fetch(
    path,
    body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
      : undefined,
  );
  const payload = await response.json();
  if (!response.ok)
    throw new Error(
      typeof payload.detail === "string"
        ? payload.detail
        : "Please check the question and answer fields, then try again.",
    );
  return payload;
}

function RadarIntro({
  onDemo,
  busy,
  ready,
}: {
  onDemo: () => void;
  busy: boolean;
  ready: boolean;
}) {
  const reduced = useReducedMotion();
  const [playing, setPlaying] = useState(!reduced);
  useEffect(() => {
    if (reduced) setPlaying(false);
  }, [reduced]);
  return (
    <section className="intro" aria-labelledby="intro-title">
      <ParticleRadar playing={playing} />
      <div className="intro-copy">
        <h1 id="intro-title">Find the wrong idea behind a right answer.</h1>
        <p>
          A grade can’t tell you why a student was right. This reads the
          explanation, quotes the mistake, and asks one better question.
        </p>
        <div className="intro-actions">
          <button
            className="primary-button"
            type="button"
            onClick={onDemo}
            disabled={busy || !ready}
          >
            {busy ? (
              <LoaderCircle size={17} className="spinner" />
            ) : (
              <Play size={16} />
            )}
            See it work
          </button>
          <small>Live AI, a few seconds. No sign-up.</small>
        </div>
      </div>
      <AnswerXray />
      <button
        className="motion-control icon-button"
        aria-label={playing ? "Pause radar animation" : "Play radar animation"}
        onClick={() => setPlaying(!playing)}
      >
        {playing ? <Pause size={14} /> : <Play size={14} />}
      </button>
    </section>
  );
}

function Step({
  number,
  title,
  active,
}: {
  number: number;
  title: string;
  active?: boolean;
}) {
  return (
    <div className={`section-heading ${active ? "active" : ""}`}>
      <span className="step">{number}</span>
      <h2>{title}</h2>
    </div>
  );
}

export function App() {
  const [data, setData] = useState<Bootstrap | null>(null),
    [bootError, setBootError] = useState("");
  const [page, setPage] = useState<Page>(readPage),
    [mobileMenu, setMobileMenu] = useState(false);
  const [questionId, setQuestionId] = useState("q3"),
    [custom, setCustom] = useState(false),
    [question, setQuestion] = useState(""),
    [reference, setReference] = useState(""),
    [answer, setAnswer] = useState("");
  const [transfer, setTransfer] = useState<TransferQuestion | null>(null);
  const [assessedText, setAssessedText] = useState("");
  const [result, setResult] = useState<Result | null>(null),
    [reply, setReply] = useState(""),
    [after, setAfter] = useState<Diagnosis | null>(null),
    [busy, setBusy] = useState<"initial" | "followup" | null>(null),
    [error, setError] = useState("");
  const [sample, setSample] = useState(false),
    [history, setHistory] = useState<{ label: string; result: Result }[]>([]);
  const dialog = useRef<HTMLDialogElement>(null),
    resultPanel = useRef<HTMLDivElement>(null),
    pending = useRef(0);
  const load = () => {
    setBootError("");
    request<Bootstrap>("/api/bootstrap")
      .then(setData)
      .catch((e) => setBootError(e.message));
  };
  useEffect(load, []);
  useEffect(() => {
    const update = () => setPage(readPage());
    window.addEventListener("popstate", update);
    return () => window.removeEventListener("popstate", update);
  }, []);
  useEffect(() => {
    if (!mobileMenu) return;
    const close = (event: KeyboardEvent) => {
      if (event.key === "Escape") setMobileMenu(false);
    };
    window.addEventListener("keydown", close);
    return () => window.removeEventListener("keydown", close);
  }, [mobileMenu]);
  const invalidate = () => {
    pending.current++;
    setResult(null);
    setAfter(null);
    setTransfer(null);
    setReply("");
    setError("");
    setBusy(null);
  };
  const newDiagnosis = () => {
    invalidate();
    setAnswer("");
    setSample(false);
    navigate("student");
    setTimeout(
      () =>
        document.querySelector<HTMLTextAreaElement>("#student-answer")?.focus(),
      0,
    );
  };
  const currentIndex =
    data?.questions.findIndex((q) => q.id === questionId) ?? 0;
  const currentQuestion = data?.questions.find((q) => q.id === questionId);
  function analyze(event: FormEvent) {
    event.preventDefault();
    if (!answer.trim()) return;
    runDiagnosis(
      custom
        ? { question, reference, answer }
        : { question_id: questionId, answer },
      answer,
      custom ? question : titles[currentIndex],
    );
  }
  function runDemo() {
    const demo = samples[2];
    setCustom(false);
    setQuestionId("q3");
    setAnswer(demo);
    setSample(true);
    runDiagnosis({ question_id: "q3", answer: demo }, demo, titles[2]);
    (window.innerWidth < 950
      ? resultPanel.current
      : document.querySelector(".diagnosis-grid")
    )?.scrollIntoView({
      behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches
        ? "instant"
        : "smooth",
      block: "start",
    });
  }
  async function runDiagnosis(body: object, text: string, label: string) {
    const ticket = ++pending.current;
    setBusy("initial");
    setError("");
    setResult(null);
    setAfter(null);
    setTransfer(null);
    setReply("");
    try {
      const response = await request<Result>("/api/diagnose", body);
      if (ticket !== pending.current) return;
      setResult(response);
      setAssessedText(text.trim());
      setHistory((h) => [{ label, result: response }, ...h].slice(0, 8));
      if (window.innerWidth < 950)
        setTimeout(
          () =>
            resultPanel.current?.scrollIntoView({
              behavior: window.matchMedia("(prefers-reduced-motion: reduce)")
                .matches
                ? "instant"
                : "smooth",
              block: "start",
            }),
          50,
        );
    } catch (e) {
      if (ticket === pending.current) setError((e as Error).message);
    } finally {
      if (ticket === pending.current) setBusy(null);
    }
  }
  async function checkReply(event: FormEvent) {
    event.preventDefault();
    if (!reply.trim() || !result) return;
    const ticket = ++pending.current;
    setBusy("followup");
    setError("");
    setAfter(null);
    setTransfer(null);
    try {
      const response = await request<{
        diagnosis: Diagnosis;
        transfer_question?: TransferQuestion | null;
      }>("/api/followup", { session_id: result.session_id, reply });
      if (ticket === pending.current) {
        setTransfer(response.transfer_question ?? null);
        if (
          result.diagnosis.needs_clarification ||
          after?.needs_clarification
        ) {
          setResult({ ...result, diagnosis: response.diagnosis });
          setHistory((h) =>
            h.map((item) =>
              item.result.session_id === result.session_id
                ? {
                    ...item,
                    result: { ...result, diagnosis: response.diagnosis },
                  }
                : item,
            ),
          );
          setAssessedText(reply.trim());
          setReply("");
        } else setAfter(response.diagnosis);
      }
    } catch (e) {
      if (ticket === pending.current) setError((e as Error).message);
    } finally {
      if (ticket === pending.current) setBusy(null);
    }
  }
  const navigate = (next: Page) => {
    if (next !== page)
      window.history.pushState(
        {},
        "",
        next === "student" ? "/" : `/?view=${next}`,
      );
    setPage(next);
    setMobileMenu(false);
    window.scrollTo(0, 0);
  };
  return (
    <div className="app-shell">
      <a className="skip-link" href="#main">
        Skip to workspace
      </a>
      {mobileMenu && (
        <button
          className="nav-scrim"
          aria-label="Close navigation"
          onClick={() => setMobileMenu(false)}
        />
      )}
      <aside className={`sidebar ${mobileMenu ? "is-open" : ""}`}>
        <a
          href="#"
          className="brand"
          onClick={(e) => {
            e.preventDefault();
            navigate("student");
          }}
          aria-label="Misconception Radar home"
        >
          <span className="brand-symbol">
            <Radar size={27} />
          </span>
          <span>
            Misconception
            <br />
            <strong>Radar</strong>
          </span>
        </a>
        <div className="sidebar-caption">Your workspace</div>
        <nav aria-label="Main navigation">
          <button
            className={page === "student" ? "selected" : ""}
            onClick={() => navigate("student")}
          >
            <Crosshair size={18} />
            Student diagnosis
          </button>
          <button
            className={page === "teacher" ? "selected" : ""}
            onClick={() => navigate("teacher")}
          >
            <UsersRound size={18} />
            Teacher radar
            <span className="nav-count">
              {data?.classroom?.n_students ?? "—"}
            </span>
          </button>
          <button
            className={page === "library" ? "selected" : ""}
            onClick={() => navigate("library")}
          >
            <BookOpen size={18} />
            Concept library
          </button>
        </nav>
        <div className="sidebar-note">
          <FlaskConical size={19} />
          <p>
            Built for deeper
            <br />
            <strong>understanding.</strong>
          </p>
          <span>Physics, one idea at a time.</span>
        </div>
        <div className="sidebar-bottom">
          <button
            className="help-button"
            onClick={() => dialog.current?.showModal()}
          >
            <CircleHelp size={17} />
            How it works
          </button>
          <div className="provider">
            <span className={`status-dot ${data?.ready ? "connected" : ""}`} />
            <div>
              {data?.provider ?? "Connecting"}
              <small>{data?.ready ? "Model configured" : "Setup needed"}</small>
            </div>
            <span className="provider-monogram">MR</span>
          </div>
          <div className="build-credit">Made for ConstructEd</div>
        </div>
      </aside>
      <div className="workspace" inert={mobileMenu}>
        <header className="topbar">
          <div className="breadcrumb">
            <button
              className="mobile-toggle icon-button"
              aria-label="Open navigation"
              onClick={() => setMobileMenu(true)}
            >
              <Menu size={21} />
            </button>
            <span>Workspace</span>
            <ChevronRight size={14} />
            <strong>
              {page === "student"
                ? "Student diagnosis"
                : page === "teacher"
                  ? "Teacher radar"
                  : "Concept library"}
            </strong>
          </div>
          <div className="topbar-right">
            <span className="subject-chip">
              <span />
              Newtonian mechanics
            </span>
            <button className="small-button" onClick={newDiagnosis}>
              <Plus size={16} />
              New diagnosis
            </button>
          </div>
        </header>
        <main id="main" tabIndex={-1}>
          {bootError ? (
            <div className="load-error" role="alert">
              <h1>Let’s reconnect.</h1>
              <p>{bootError}</p>
              <button className="primary-button" onClick={load}>
                Try again
              </button>
            </div>
          ) : !data ? (
            <div className="loading-page" role="status">
              <LoaderCircle className="spinner" />
              Loading your workspace…
            </div>
          ) : (
            <>
              {page === "student" && (
                <>
                  <RadarIntro
                    onDemo={runDemo}
                    busy={busy === "initial"}
                    ready={data.ready}
                  />
                  <div className="workflow-heading">
                    <div>
                      <h2>Start with a question.</h2>
                    </div>
                    <span className="quiet-tag">
                      <FlaskConical size={14} />
                      Conceptual physics
                    </span>
                  </div>
                  <div className="diagnosis-grid">
                    <form className="answer-panel panel" onSubmit={analyze}>
                      <div className="panel-top">
                        <Step number={1} title="Your reasoning" active />
                        <span className="subtle">
                          {custom
                            ? "Custom question"
                            : `${String(currentIndex + 1).padStart(2, "0")} / 08`}
                        </span>
                      </div>
                      <div
                        className="mode-switch"
                        role="group"
                        aria-label="Question source"
                      >
                        <button
                          type="button"
                          aria-pressed={!custom}
                          onClick={() => {
                            if (custom) {
                              invalidate();
                              setCustom(false);
                              setAnswer("");
                              setSample(false);
                            }
                          }}
                        >
                          Question bank
                        </button>
                        <button
                          type="button"
                          aria-pressed={custom}
                          onClick={() => {
                            if (!custom) {
                              invalidate();
                              setCustom(true);
                              setAnswer("");
                              setSample(false);
                            }
                          }}
                        >
                          Write a question
                        </button>
                      </div>
                      {custom ? (
                        <div className="custom-fields">
                          <label htmlFor="custom-question">
                            Your physics question
                          </label>
                          <textarea
                            id="custom-question"
                            value={question}
                            maxLength={3000}
                            rows={3}
                            required
                            onChange={(e) => {
                              invalidate();
                              setQuestion(e.target.value);
                            }}
                            placeholder="Ask a question about motion, forces, or acceleration…"
                          />
                          <label htmlFor="reference">
                            Correct reasoning <span>For the tutor</span>
                          </label>
                          <textarea
                            id="reference"
                            value={reference}
                            maxLength={5000}
                            rows={3}
                            required
                            onChange={(e) => {
                              invalidate();
                              setReference(e.target.value);
                            }}
                            placeholder="Explain the physics a sound answer should include."
                          />
                        </div>
                      ) : (
                        <>
                          <label
                            className="field-label"
                            htmlFor="question-bank"
                          >
                            Choose a question
                          </label>
                          <div className="select-wrap">
                            <select
                              id="question-bank"
                              value={questionId}
                              onChange={(e) => {
                                invalidate();
                                setQuestionId(e.target.value);
                                setAnswer("");
                                setSample(false);
                              }}
                            >
                              {data.questions.map((q, i) => (
                                <option key={q.id} value={q.id}>
                                  {titles[i] ?? q.prompt}
                                </option>
                              ))}
                            </select>
                            <ChevronDown size={16} />
                          </div>
                          <div className="question-block">
                            <span className="question-symbol">
                              <FlaskConical size={18} />
                            </span>
                            <p>{currentQuestion?.prompt}</p>
                          </div>
                        </>
                      )}
                      <div className="answer-label-row">
                        <label htmlFor="student-answer">Your answer</label>
                        {!custom && (
                          <button
                            type="button"
                            className="text-button"
                            onClick={() => {
                              invalidate();
                              setAnswer(samples[currentIndex]);
                              setSample(true);
                            }}
                          >
                            Use an example <Sparkles size={12} />
                          </button>
                        )}
                      </div>
                      <textarea
                        id="student-answer"
                        value={answer}
                        required
                        maxLength={12000}
                        rows={4}
                        onChange={(e) => {
                          invalidate();
                          setAnswer(e.target.value);
                          setSample(false);
                        }}
                        placeholder="Explain your thinking, not just the final answer…"
                      />
                      <div className="answer-hint">
                        <span>
                          {sample
                            ? "Example answer — edit it or try your own."
                            : "A few sentences are enough. Mistakes are welcome."}
                        </span>
                        <span>{answer.length.toLocaleString()} / 12,000</span>
                      </div>
                      <button
                        className="primary-button analyze-button"
                        disabled={
                          !!busy ||
                          !data.ready ||
                          !answer.trim() ||
                          (custom && (!question.trim() || !reference.trim()))
                        }
                        type="submit"
                      >
                        {busy === "initial" ? (
                          <>
                            <LoaderCircle size={18} className="spinner" />
                            Reading your reasoning…
                          </>
                        ) : (
                          <>
                            <Crosshair size={18} />
                            Analyze my reasoning
                            <ArrowRight size={17} />
                          </>
                        )}
                      </button>
                      {!data.ready && (
                        <p className="inline-error">
                          Connect a model API key on the server to start.
                        </p>
                      )}
                      <p className="form-note">
                        <span className="tiny-dot" />
                        Feedback on your reasoning, not a grade.
                      </p>
                    </form>
                    <div
                      className="diagnosis-panel panel"
                      ref={resultPanel}
                      aria-live="polite"
                      aria-busy={!!busy}
                    >
                      <div className="panel-top">
                        <Step
                          number={2}
                          title="Your diagnosis"
                          active={!!result}
                        />
                        <span
                          className={`result-status ${result ? "has-result" : ""}`}
                        >
                          {busy === "initial"
                            ? "Analyzing"
                            : result
                              ? "Ready to explore"
                              : "Waiting for your answer"}
                        </span>
                      </div>
                      {error && (
                        <div className="error-message" role="alert">
                          <CircleHelp size={20} />
                          <div>
                            <strong>Analysis paused</strong>
                            <p>{error}</p>
                          </div>
                        </div>
                      )}
                      {busy === "initial" ? (
                        <div className="empty-diagnosis">
                          <div className="analysis-radar">
                            <Radar
                              size={52}
                              className="spinner"
                              strokeWidth={1}
                            />
                          </div>
                          <h3>Looking beneath the answer.</h3>
                          <p>
                            Connecting your explanation to the physics.
                            <br />
                            Your diagnosis will appear here.
                          </p>
                        </div>
                      ) : !result ? (
                        <div className="empty-diagnosis">
                          <div className="empty-orbit">
                            <div />
                            <Radar size={44} strokeWidth={1} />
                            <span />
                          </div>
                          <h3>Every answer has a story.</h3>
                          <p>
                            Your diagnosis will reveal the idea behind
                            <br className="desktop-only" /> your answer, then
                            help you take it further.
                          </p>
                          <div className="empty-path">
                            <span>
                              <Search size={15} />
                              Spot the idea
                            </span>
                            <ChevronRight size={13} />
                            <span>
                              <Lightbulb size={15} />
                              Rethink it
                            </span>
                          </div>
                        </div>
                      ) : (
                        <>
                          <DiagnosisView
                            result={result.diagnosis}
                            studentText={assessedText}
                            reply={reply}
                            setReply={(value) => {
                              pending.current++;
                              setReply(value);
                              setTransfer(null);
                              if (!after?.needs_clarification) setAfter(null);
                              setBusy(null);
                              setError("");
                            }}
                            after={after}
                            busy={busy === "followup"}
                            onSubmit={checkReply}
                          />
                          {transfer && (
                            <TransferCheck
                              key={result.session_id + transfer.id}
                              sessionId={result.session_id}
                              question={transfer}
                            />
                          )}
                        </>
                      )}
                    </div>
                  </div>
                  <div className="workspace-foot">
                    <span>
                      <BookOpen size={15} />
                      Grounded in 8 documented physics misconceptions.
                    </span>
                    <button
                      className="text-button"
                      onClick={() => navigate("library")}
                    >
                      Explore the concept library
                      <ChevronRight size={14} />
                    </button>
                  </div>
                  {history.length > 0 && (
                    <section className="session-history">
                      <h2>This session</h2>
                      <p>Recent analyses stay here until you refresh.</p>
                      {history.map((item, i) => (
                        <div key={item.result.session_id}>
                          <span>{item.label}</span>
                          <span>
                            {item.result.diagnosis.needs_clarification
                              ? "Needs clarification"
                              : item.result.diagnosis.is_correct
                                ? "Sound reasoning"
                                : `${item.result.diagnosis.misconceptions.length} concept${item.result.diagnosis.misconceptions.length === 1 ? "" : "s"} to revisit`}
                          </span>
                          <span className="subtle">
                            {i === 0 ? "Latest" : "Earlier"}
                          </span>
                        </div>
                      ))}
                    </section>
                  )}
                  <ExplodedDiagnosis />
                </>
              )}
              {page === "teacher" && <Teacher data={data} />}
              {page === "library" && <Library concepts={data.taxonomy} />}
              <footer>
                <span>Misconception Radar</span>
                <span>A thoughtful question can change everything.</span>
                <button onClick={() => dialog.current?.showModal()}>
                  About this prototype
                </button>
              </footer>
            </>
          )}
        </main>
      </div>
      <dialog
        ref={dialog}
        className="help-dialog"
        onClick={(e) => {
          if (e.target === dialog.current) dialog.current?.close();
        }}
      >
        <button
          className="dialog-close icon-button"
          aria-label="Close help"
          onClick={() => dialog.current?.close()}
        >
          <X size={20} />
        </button>
        <Radar size={32} className="lime" />
        <h2>A better question, not just a correction.</h2>
        <p>
          Misconception Radar reads a physics explanation, looks for documented
          reasoning errors, and asks a question to help you reconsider the idea.
        </p>
        <ol>
          <li>Choose a question and explain your answer.</li>
          <li>Read the diagnosis and its targeted follow-up.</li>
          <li>Reply to see how your reasoning changes.</li>
        </ol>
        <div className="method-note">
          <strong>A prototype for understanding</strong>
          <p>
            AI judgments can be wrong. Confidence is not calibrated, and a
            better next reply does not prove lasting learning. Teacher results
            come from 25 simulated responses analyzed with Groq; current live
            diagnoses use {data?.provider ?? "the configured provider"}. Our
            test results come from cases we wrote ourselves, not independent
            accuracy.
          </p>
        </div>
        <button
          className="primary-button"
          onClick={() => dialog.current?.close()}
        >
          Back to the workspace
        </button>
      </dialog>
    </div>
  );
}

function EvidenceView({ result, text }: { result: Diagnosis; text: string }) {
  if (!result.misconceptions.length) return null;
  const ranges: { start: number; end: number; name: string }[] = [];
  for (const hit of result.misconceptions) {
    if (!hit.evidence_quote) continue;
    let start = text.indexOf(hit.evidence_quote);
    while (start !== -1) {
      ranges.push({
        start,
        end: start + hit.evidence_quote.length,
        name: hit.name ?? "Unfamiliar error",
      });
      start = text.indexOf(hit.evidence_quote, start + 1);
    }
  }
  const edges = [
    ...new Set([0, text.length, ...ranges.flatMap((r) => [r.start, r.end])]),
  ].sort((a, b) => a - b);
  return (
    <section className="evidence-view" aria-label="Evidence in your words">
      <h4>Evidence in your words</h4>
      <p>
        {edges.slice(0, -1).map((start, i) => {
          const end = edges[i + 1];
          const hits = ranges.filter((r) => r.start <= start && r.end >= end);
          return hits.length ? (
            <mark key={start} title={hits.map((h) => h.name).join("; ")}>
              {text.slice(start, end)}
            </mark>
          ) : (
            <span key={start}>{text.slice(start, end)}</span>
          );
        })}
      </p>
      <small>
        Highlighted words support the model’s interpretation; that
        interpretation can still be wrong.
      </small>
    </section>
  );
}

function TransferCheck({
  sessionId,
  question,
}: {
  sessionId: string;
  question: TransferQuestion;
}) {
  const [answer, setAnswer] = useState("");
  const [outcome, setOutcome] = useState<Diagnosis | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!answer.trim() || busy) return;
    setBusy(true);
    setError("");
    setOutcome(null);
    try {
      const response = await request<{ diagnosis: Diagnosis }>(
        "/api/transfer",
        {
          session_id: sessionId,
          question_id: question.id,
          reply: answer,
        },
      );
      setOutcome(response.diagnosis);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <section
      className="diagnosis-content transfer-check"
      aria-label="Fresh question check"
    >
      <Step number={3} title="Try a fresh question" active />
      <p>
        Apply the same idea in a different situation. This checks immediate
        transfer for one concept.
      </p>
      <form className="followup-form" onSubmit={submit}>
        <blockquote>{question.prompt}</blockquote>
        <label htmlFor="transfer-answer">
          Your reasoning on the fresh question
        </label>
        <textarea
          id="transfer-answer"
          rows={4}
          value={answer}
          maxLength={12000}
          disabled={busy}
          onChange={(e) => {
            setAnswer(e.target.value);
            setOutcome(null);
            setError("");
          }}
          required
        />
        <button
          className="primary-button"
          disabled={busy || !answer.trim()}
          type="submit"
        >
          {busy ? "Checking fresh reasoning…" : "Check fresh reasoning"}
        </button>
      </form>
      {error && <p role="alert">{error}</p>}
      {outcome && (
        <div
          className={`after-result ${outcome.is_correct ? "resolved" : ""}`}
          aria-live="polite"
        >
          <h4>
            {outcome.needs_clarification
              ? "More reasoning needed"
              : outcome.is_correct
                ? "Sound reasoning on a fresh problem"
                : "Keep exploring the concept"}
          </h4>
          <p>{outcome.explanation}</p>
          {outcome.is_correct && question.id === "t3" && <MoonLanding />}
          <EvidenceView result={outcome} text={answer.trim()} />
          {outcome.clarification_question && (
            <blockquote>{outcome.clarification_question}</blockquote>
          )}
          {outcome.socratic_followup && (
            <blockquote>{outcome.socratic_followup}</blockquote>
          )}
          <small>
            This is a check of immediate reasoning on one new problem. Long-term
            learning remains unmeasured.
          </small>
        </div>
      )}
    </section>
  );
}

function DiagnosisView({
  result,
  studentText,
  reply,
  setReply,
  after,
  busy,
  onSubmit,
}: {
  result: Diagnosis;
  studentText: string;
  reply: string;
  setReply: (v: string) => void;
  after: Diagnosis | null;
  busy: boolean;
  onSubmit: (e: FormEvent) => void;
}) {
  const active = after?.needs_clarification ? after : result;
  return (
    <div className="diagnosis-content">
      <div className={`diagnosis-verdict ${result.is_correct ? "sound" : ""}`}>
        <span>
          {result.is_correct ? (
            <CheckCheck size={20} />
          ) : (
            <Lightbulb size={20} />
          )}
        </span>
        <div>
          <h3>
            {result.needs_clarification
              ? "Tell us a little more."
              : result.is_correct
                ? "Your reasoning looks sound."
                : "An idea worth a second look."}
          </h3>
          <p>
            {result.needs_clarification
              ? "There isn’t enough reasoning to make a diagnosis yet."
              : result.is_correct
                ? "No misconception identified in this explanation."
                : "Let’s look at what is behind your answer."}
          </p>
        </div>
      </div>
      <EvidenceView result={result} text={studentText} />
      {result.misconceptions.map((hit) => (
        <div className="concept-hit" key={hit.id}>
          <div>
            <span className="tiny-dot" />
            <strong>{hit.name ?? "An unfamiliar reasoning error"}</strong>
          </div>
          <span>
            {Math.round(hit.confidence * 100)}%<small>model confidence</small>
          </span>
        </div>
      ))}
      {result.explanation && (
        <p className="diagnosis-explanation">{result.explanation}</p>
      )}
      {!!result.misconceptions.length && (
        <p className="confidence-note">
          Confidence is the model’s estimate, not a measured probability.
        </p>
      )}
      {(active.socratic_followup || active.clarification_question) && (
        <form className="followup-form" onSubmit={onSubmit}>
          <h4>
            <Sparkles size={16} />
            {active.needs_clarification
              ? "Before we diagnose"
              : "A question to think about"}
          </h4>
          <blockquote>
            {active.clarification_question || active.socratic_followup}
          </blockquote>
          <label htmlFor="followup-reply">
            {active.needs_clarification
              ? "Explain your reasoning"
              : "What do you think now?"}
          </label>
          <textarea
            id="followup-reply"
            value={reply}
            maxLength={12000}
            required
            rows={3}
            placeholder="Try explaining it another way…"
            onChange={(e) => setReply(e.target.value)}
          />
          <button
            className="secondary-button"
            type="submit"
            disabled={!reply.trim() || busy}
          >
            {busy ? (
              <>
                <LoaderCircle size={16} className="spinner" />
                Checking your reply…
              </>
            ) : (
              <>
                {active.needs_clarification
                  ? "Submit clarification"
                  : "Check my new reasoning"}
                <ArrowRight size={15} />
              </>
            )}
          </button>
        </form>
      )}
      {after && (
        <div className={`after-result ${after.is_correct ? "resolved" : ""}`}>
          <h4>
            {after.is_correct ? <Check size={18} /> : <RotateCcw size={18} />}{" "}
            {after.needs_clarification
              ? "More reasoning is needed."
              : after.is_correct
                ? "A clearer understanding."
                : "There’s more to explore."}
          </h4>
          <p>{after.explanation}</p>
          <EvidenceView result={after} text={reply.trim()} />
          {after.clarification_question && (
            <blockquote>{after.clarification_question}</blockquote>
          )}
          {after.socratic_followup && (
            <blockquote>{after.socratic_followup}</blockquote>
          )}
          <small>
            This checks your next reply, not long-term understanding.
          </small>
        </div>
      )}
    </div>
  );
}

function Teacher({ data }: { data: Bootstrap }) {
  const [query, setQuery] = useState(""),
    [question, setQuestion] = useState("all"),
    [concept, setConcept] = useState("all"),
    [copied, setCopied] = useState("");
  const students = useMemo(
    () => data.classroom?.per_student ?? [],
    [data.classroom],
  );
  const rows = useMemo(
    () =>
      students.filter(
        (s) =>
          (question === "all" || s.question_id === question) &&
          (concept === "all" || s.misconceptions.includes(concept)) &&
          s.student_id.toLowerCase().includes(query.toLowerCase()),
      ),
    [students, query, question, concept],
  );
  const counts = useMemo(
    () =>
      rows.reduce<Record<string, number>>((acc, s) => {
        s.misconceptions.forEach((id) => (acc[id] = (acc[id] ?? 0) + 1));
        return acc;
      }, {}),
    [rows],
  );
  const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1]);
  const recommended =
    concept !== "all"
      ? concept
      : sorted.find(([id]) => teacherActions[id])?.[0];
  const conceptName = (id: string) =>
    data.taxonomy.find((m) => m.id === id)?.name ?? "Unfamiliar error";
  const reset = () => {
    setQuery("");
    setQuestion("all");
    setConcept("all");
  };
  function exportCsv() {
    const escape = (value: string) => `"${value.replaceAll('"', '""')}"`;
    const csv = [
      "Student,Question,Answer,Reasoning,Concepts",
      ...rows.map((s) =>
        [
          s.student_id,
          titles[data.questions.findIndex((q) => q.id === s.question_id)] ??
            s.question_id,
          s.answer,
          s.is_correct ? "Sound reasoning" : "Revisit reasoning",
          s.misconceptions.map(conceptName).join("; "),
        ]
          .map(escape)
          .join(","),
      ),
    ].join("\r\n");
    const url = URL.createObjectURL(
      new Blob([csv], { type: "text/csv;charset=utf-8" }),
    );
    const link = document.createElement("a");
    link.href = url;
    link.download = "misconception-radar-classroom.csv";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  return (
    <div className="teacher-page">
      <div className="page-heading">
        <div>
          <h1>
            See what the class
            <br />
            is thinking.
          </h1>
          <p>Find the ideas to revisit together.</p>
        </div>
        <button
          className="secondary-button"
          onClick={exportCsv}
          disabled={!rows.length}
        >
          <ArrowDownToLine size={16} />
          Export responses
        </button>
      </div>
      <div className="data-notice">
        <FlaskConical size={17} />
        <p>
          <strong>Simulated classroom</strong> · {students.length} responses we
          wrote, analyzed with Groq. Not a real class. The AI gets some wrong:
          S11’s reasoning looks sound, but it was marked to revisit.
        </p>
      </div>
      {!data.classroom ? (
        <div className="panel missing-classroom">
          <h2>Your class view is not ready yet.</h2>
          <p>
            Generate the simulated classroom analyses before using this view.
          </p>
        </div>
      ) : (
        <>
          <div className="teacher-filters">
            <div className="search-field">
              <Search size={17} />
              <input
                aria-label="Find a student"
                placeholder="Find a student…"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />
            </div>
            <div className="select-wrap">
              <SlidersHorizontal size={15} />
              <select
                aria-label="Filter by question"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
              >
                <option value="all">All questions</option>
                {data.questions.map((q, i) => (
                  <option key={q.id} value={q.id}>
                    {titles[i]}
                  </option>
                ))}
              </select>
              <ChevronDown size={15} />
            </div>
            <button
              className="text-button"
              onClick={reset}
              disabled={query === "" && question === "all" && concept === "all"}
            >
              <RotateCcw size={14} />
              Reset filters
            </button>
            <span className="filter-count">
              {rows.length} of {students.length} responses
            </span>
          </div>
          <div className="teacher-visuals">
            <section className="panel radar-panel">
              <div className="chart-heading">
                <div>
                  <h2>The class radar</h2>
                  <p>Known misconceptions across this selection.</p>
                </div>
                <Radar size={20} />
              </div>
              <ClassRadar counts={counts} concepts={data.taxonomy} />
              <p className="chart-footnote">
                Each axis counts responses containing that misconception.
                <br />
                One response can appear on more than one axis.
              </p>
            </section>
            <section className="panel distribution-panel">
              <div className="chart-heading">
                <div>
                  <h2>Where to focus</h2>
                  <p>Select a concept to inspect its responses.</p>
                </div>
              </div>
              <div className="focus-summary">
                <span>
                  {rows.filter((s) => !s.is_correct).length}
                  <small>responses to revisit</small>
                </span>
                <span>
                  {rows.filter((s) => s.is_correct).length}
                  <small>sound explanations</small>
                </span>
              </div>
              <div className="concept-bars">
                {sorted.length ? (
                  sorted.map(([id, count]) => (
                    <button
                      key={id}
                      className={
                        concept === id ? "bar-row bar-selected" : "bar-row"
                      }
                      onClick={() => setConcept(concept === id ? "all" : id)}
                    >
                      <div>
                        <span>{shortNames[id] ?? conceptName(id)}</span>
                        <strong>
                          {count}
                          <small> / {rows.length}</small>
                        </strong>
                      </div>
                      <div className="bar-track">
                        <span
                          style={{
                            width: `${rows.length ? (count / rows.length) * 100 : 0}%`,
                          }}
                        />
                      </div>
                    </button>
                  ))
                ) : (
                  <p className="no-records">
                    No misconceptions in this selection.
                  </p>
                )}
              </div>
            </section>
          </div>
          {recommended && teacherActions[recommended] && rows.length > 0 && (
            <section
              className="panel teacher-action"
              aria-label="Suggested teaching action"
            >
              <div className="chart-heading">
                <div>
                  <h2>Suggested teaching action</h2>
                  <p>
                    {conceptName(recommended)} · {counts[recommended] ?? 0}{" "}
                    responses in this selection
                  </p>
                </div>
                <button
                  type="button"
                  className="secondary-button"
                  onClick={async () => {
                    const action = teacherActions[recommended];
                    try {
                      await navigator.clipboard.writeText(
                        `${conceptName(recommended)}\n\nDiscuss: ${action.discussion}\n\nTry in class: ${action.activity}\n\nCounterexample: ${action.counterexample}`,
                      );
                      setCopied(recommended);
                    } catch {
                      setCopied("failed");
                    }
                  }}
                >
                  {copied === recommended
                    ? "Plan copied"
                    : copied === "failed"
                      ? "Copy blocked by browser"
                      : "Copy lesson plan"}
                </button>
              </div>
              <div className="teacher-action-grid">
                <div>
                  <h3>Discuss</h3>
                  <p>{teacherActions[recommended].discussion}</p>
                </div>
                <div>
                  <h3>Try in class</h3>
                  <p>{teacherActions[recommended].activity}</p>
                </div>
                <div>
                  <h3>Counterexample</h3>
                  <p>{teacherActions[recommended].counterexample}</p>
                </div>
              </div>
              <p className="chart-footnote">
                Team-authored teaching suggestions. Use your professional
                judgment to adapt them.
              </p>
            </section>
          )}
          <section className="panel response-table">
            <div className="table-heading">
              <div>
                <h2>Behind the pattern</h2>
                <p>Explore the diagnosis for each simulated response.</p>
              </div>
              {concept !== "all" && (
                <button
                  className="filter-pill"
                  onClick={() => setConcept("all")}
                >
                  {shortNames[concept] ?? conceptName(concept)}
                  <X size={13} />
                </button>
              )}
            </div>
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Student</th>
                    <th>Question</th>
                    <th>What they wrote</th>
                    <th>Reasoning</th>
                    <th>Concepts to revisit</th>
                  </tr>
                </thead>
                <tbody>
                  {rows.map((s: Student) => (
                    <tr key={s.student_id}>
                      <td>
                        <span className="student-avatar">
                          {s.student_id.slice(1)}
                        </span>
                        <strong>{s.student_id}</strong>
                      </td>
                      <td>
                        {titles[
                          data.questions.findIndex(
                            (q) => q.id === s.question_id,
                          )
                        ] ?? s.question_id}
                      </td>
                      <td className="student-words">{s.answer}</td>
                      <td>
                        <span
                          className={`table-status ${s.is_correct ? "is-sound" : ""}`}
                        >
                          <span />
                          {s.is_correct ? "Sound reasoning" : "Revisit"}
                        </span>
                      </td>
                      <td>
                        {s.misconceptions.length ? (
                          s.misconceptions.map((id) => (
                            <button
                              className="table-concept"
                              key={id}
                              title={conceptName(id)}
                              onClick={() => setConcept(id)}
                            >
                              {shortNames[id] ?? conceptName(id)}
                            </button>
                          ))
                        ) : (
                          <span className="subtle">
                            No misconception identified
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {!rows.length && (
              <div className="no-records">
                <p>No responses match these filters.</p>
                <button className="text-button" onClick={reset}>
                  Clear filters
                </button>
              </div>
            )}
            <div className="table-bottom">
              <span>{rows.length} responses shown</span>
              <span>Simulated data · Saved analysis</span>
            </div>
          </section>
        </>
      )}
    </div>
  );
}

function ClassRadar({
  counts,
  concepts,
}: {
  counts: Record<string, number>;
  concepts: Concept[];
}) {
  const center = 200,
    radius = 133,
    max = Math.max(1, ...concepts.map((c) => counts[c.id] ?? 0));
  const point = (i: number, r: number) => [
    center + Math.cos((i * Math.PI) / 4 - Math.PI / 2) * r,
    center + Math.sin((i * Math.PI) / 4 - Math.PI / 2) * r,
  ];
  const polygon = (r: number) =>
    concepts.map((_, i) => point(i, r).join(",")).join(" ");
  return (
    <svg
      className="class-radar"
      role="img"
      aria-label={`Misconception frequencies: ${concepts.map((c) => `${c.name}: ${counts[c.id] ?? 0}`).join("; ")}`}
      viewBox="-20 -8 440 420"
    >
      {[0.25, 0.5, 0.75, 1].map((f) => (
        <polygon
          key={f}
          points={polygon(radius * f)}
          fill="none"
          stroke="#353D30"
          strokeWidth="1"
        />
      ))}
      {concepts.map((c, i) => {
        const [x, y] = point(i, radius),
          [tx, ty] = point(i, radius + 28);
        return (
          <g key={c.id}>
            <line x1={center} y1={center} x2={x} y2={y} stroke="#30372D" />
            <text
              x={tx}
              y={ty}
              dy=".3em"
              textAnchor="middle"
              fill="#A7AEA2"
              fontSize="11"
              fontFamily="Figtree, sans-serif"
            >
              {(shortNames[c.id] ?? c.name).split(" & ").map((word, j) => (
                <tspan key={word} x={tx} dy={j ? "1.15em" : 0}>
                  {word}
                </tspan>
              ))}
            </text>
          </g>
        );
      })}
      <polygon
        points={concepts
          .map((c, i) =>
            point(i, ((counts[c.id] ?? 0) / max) * radius).join(","),
          )
          .join(" ")}
        fill="#CCF481"
        fillOpacity=".12"
        stroke="#CCF481"
        strokeWidth="2"
        strokeLinejoin="round"
      />
      {concepts.map((c, i) => {
        const [x, y] = point(i, ((counts[c.id] ?? 0) / max) * radius);
        return (
          <circle key={c.id} cx={x} cy={y} r="3.5" fill="#CCF481">
            <title>
              {c.name}: {counts[c.id] ?? 0} responses
            </title>
          </circle>
        );
      })}
      <text
        x={center + 7}
        y={center - radius + 10}
        fill="#838D7C"
        fontSize="10"
      >
        {max}
      </text>
      <text x={center + 7} y={center - 8} fill="#838D7C" fontSize="10">
        0
      </text>
    </svg>
  );
}

function Library({ concepts }: { concepts: Concept[] }) {
  const [search, setSearch] = useState("");
  const filtered = concepts.filter((c) =>
    `${c.name} ${c.description}`.toLowerCase().includes(search.toLowerCase()),
  );
  return (
    <div className="library-page">
      <div className="page-heading">
        <div>
          <h1>
            The ideas behind
            <br />
            the errors.
          </h1>
          <p>Eight documented misconceptions in Newtonian mechanics.</p>
        </div>
        <BookOpen size={42} strokeWidth={1} className="lime" />
      </div>
      <div className="library-intro">
        <p>
          These are mental models worth exploring, not labels for a learner. The
          taxonomy is mapped to the Force Concept Inventory by Hestenes, Wells &
          Swackhamer (1992, Table II).
        </p>
        <div className="search-field">
          <Search size={17} />
          <input
            aria-label="Search concepts"
            placeholder="Search concepts…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </div>
      <div className="concept-library">
        {filtered.map((c) => (
          <article key={c.id}>
            <div className="library-code">{c.fci_code}</div>
            <div>
              <h2>{c.name}</h2>
              <p>{c.description}</p>
              <small>Force Concept Inventory · Items {c.fci_items}</small>
            </div>
            <Lightbulb size={22} strokeWidth={1.3} />
          </article>
        ))}
      </div>
      {!filtered.length && (
        <p className="no-records">No concepts match your search.</p>
      )}
    </div>
  );
}
