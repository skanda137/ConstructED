import { useEffect, useRef, useState } from "react";
import type { CSSProperties, PointerEvent } from "react";
import { RotateCcw } from "lucide-react";

const reducedQuery = "(prefers-reduced-motion: reduce)";

export function useReducedMotion() {
  const [reduced, setReduced] = useState(
    () => window.matchMedia(reducedQuery).matches,
  );
  useEffect(() => {
    const media = window.matchMedia(reducedQuery);
    const update = () => setReduced(media.matches);
    media.addEventListener("change", update);
    return () => media.removeEventListener("change", update);
  }, []);
  return reduced;
}

type Dot = {
  homeX: number;
  homeY: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
  angle: number;
  bright: boolean;
};

/** Radar made of dots. The cursor pushes dots away and they spring back. */
export function ParticleRadar({ playing }: { playing: boolean }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const canvas = canvasRef.current!,
      host = canvas.parentElement!,
      ctx = canvas.getContext("2d")!;
    const cursor = { x: -999, y: -999 };
    let dots: Dot[] = [],
      width = 0,
      height = 0,
      frame = 0,
      visible = true,
      sweep = 5.2;
    const draw = () => {
      ctx.clearRect(0, 0, width, height);
      for (const dot of dots) {
        const behind = (sweep - dot.angle + Math.PI * 4) % (Math.PI * 2);
        const glow = Math.max(0, 1 - behind / 1.5);
        ctx.globalAlpha = Math.min(1, (dot.bright ? 0.5 : 0.2) + glow * 0.6);
        ctx.fillStyle = dot.bright || glow > 0.55 ? "#ccf481" : "#9ab178";
        const size = dot.bright ? 2.6 : 1.7;
        ctx.fillRect(dot.x - size / 2, dot.y - size / 2, size, size);
      }
      ctx.globalAlpha = 1;
    };
    const step = () => {
      sweep = (sweep + 0.009) % (Math.PI * 2);
      for (const dot of dots) {
        const dx = dot.x - cursor.x,
          dy = dot.y - cursor.y,
          distance = Math.hypot(dx, dy);
        if (distance < 95 && distance > 0) {
          const push = ((95 - distance) / 95) * 2.6;
          dot.vx += (dx / distance) * push;
          dot.vy += (dy / distance) * push;
        }
        dot.vx = (dot.vx + (dot.homeX - dot.x) * 0.045) * 0.86;
        dot.vy = (dot.vy + (dot.homeY - dot.y) * 0.045) * 0.86;
        dot.x += dot.vx;
        dot.y += dot.vy;
      }
      draw();
      frame = requestAnimationFrame(step);
    };
    const run = () => {
      cancelAnimationFrame(frame);
      if (playing && visible && !document.hidden)
        frame = requestAnimationFrame(step);
    };
    const layout = () => {
      const ratio = Math.min(window.devicePixelRatio || 1, 2);
      width = host.clientWidth;
      height = host.clientHeight;
      canvas.width = width * ratio;
      canvas.height = height * ratio;
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      const cx = width * 0.52,
        cy = height * 0.55,
        gap = width < 650 ? 17 : 19,
        rings = Math.ceil((width * 0.5) / gap);
      dots = [];
      for (let ring = 1; ring <= rings; ring++) {
        const count = ring * 6;
        for (let i = 0; i < count; i++) {
          const angle = (i / count) * Math.PI * 2 + ring * 0.17,
            x = cx + Math.cos(angle) * ring * gap,
            y = cy + Math.sin(angle) * ring * gap;
          if (x < -10 || x > width + 10 || y < -10 || y > height + 10) continue;
          dots.push({
            homeX: x,
            homeY: y,
            x,
            y,
            vx: 0,
            vy: 0,
            angle: (angle + Math.PI * 2) % (Math.PI * 2),
            bright: Math.sin(i * 13.7 + ring * 2.2) > 0.86,
          });
        }
      }
      draw();
    };
    const move = (event: globalThis.PointerEvent) => {
      const box = host.getBoundingClientRect();
      cursor.x = event.clientX - box.left;
      cursor.y = event.clientY - box.top;
    };
    const leave = () => {
      cursor.x = cursor.y = -999;
    };
    const resize = new ResizeObserver(layout);
    const onScreen = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      run();
    });
    resize.observe(host);
    onScreen.observe(host);
    host.addEventListener("pointermove", move);
    host.addEventListener("pointerleave", leave);
    document.addEventListener("visibilitychange", run);
    layout();
    run();
    return () => {
      cancelAnimationFrame(frame);
      resize.disconnect();
      onScreen.disconnect();
      host.removeEventListener("pointermove", move);
      host.removeEventListener("pointerleave", leave);
      document.removeEventListener("visibilitychange", run);
    };
  }, [playing]);
  return (
    <canvas ref={canvasRef} className="particle-radar" aria-hidden="true" />
  );
}

/** Wipe across a marked answer to see the reasoning underneath it. */
export function AnswerXray() {
  const reduced = useReducedMotion();
  const [reveal, setReveal] = useState(() => (reduced ? 100 : 0));
  const touched = useRef(false);
  useEffect(() => {
    if (reduced) {
      setReveal(100);
      return;
    }
    let frame = 0,
      start = 0;
    const tick = (now: number) => {
      if (touched.current) return;
      start ||= now;
      const t = Math.min(1, Math.max(0, (now - start - 1300) / 1500));
      setReveal(Math.round((1 - Math.pow(1 - t, 3)) * 100));
      if (t < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [reduced]);
  const set = (value: number) => {
    touched.current = true;
    setReveal(Math.round(Math.max(0, Math.min(100, value))));
  };
  const wipe = (event: PointerEvent<HTMLElement>) => {
    if (event.pointerType !== "mouse") return;
    const box = event.currentTarget.getBoundingClientRect();
    // The last few pixels count as fully open or closed.
    set(((event.clientX - box.left - 14) / (box.width - 28)) * 100);
  };
  const answer = (
    <>
      <span className="xray-question">
        A bowling ball and a tennis ball drop together. No air.
      </span>
      <span className="xray-answer">
        “They land together.” <b className="xray-correct">Correct</b>
      </span>
    </>
  );
  return (
    <figure
      className="xray"
      style={{ "--reveal": `${reveal}%` } as CSSProperties}
      onPointerMove={wipe}
    >
      <div className="xray-layer xray-paper" aria-hidden="true">
        <span className="xray-label">What a grade shows</span>
        {answer}
        <span className="xray-reason xray-blank">
          <i />
          <i />
          Reason not checked
        </span>
      </div>
      <div className="xray-layer xray-blueprint" aria-hidden="true">
        <span className="xray-label">What we show</span>
        {answer}
        <span className="xray-reason">
          “…because <mark>with no air there is no gravity</mark>.”{" "}
          <b className="xray-wrong">Wrong idea</b>
        </span>
      </div>
      <span className="xray-handle" aria-hidden="true" />
      <input
        type="range"
        min={0}
        max={100}
        step={5}
        value={reveal}
        aria-label="Reveal the reasoning behind the answer"
        aria-valuetext={
          reveal >= 95
            ? "Reasoning revealed"
            : reveal <= 5
              ? "Only the answer is visible"
              : `${reveal}% revealed`
        }
        aria-describedby="xray-text"
        onChange={(event) => set(Number(event.target.value))}
      />
      <figcaption id="xray-text" className="sr-only">
        Example. The answer “They land together” is correct. The reason, “with
        no air there is no gravity”, is a wrong idea.
      </figcaption>
    </figure>
  );
}

/** Shown only after the Moon question is accepted, because it gives the answer. */
export function MoonLanding() {
  const [run, setRun] = useState(0);
  return (
    <figure className="moon">
      <svg
        key={run}
        viewBox="0 0 360 170"
        role="img"
        aria-label="A 1 kilogram rock and a 4 kilogram rock fall on the Moon and land at the same moment."
      >
        <rect width="360" height="170" fill="#0c0f0b" />
        {[
          [24, 30],
          [70, 62],
          [118, 22],
          [176, 48],
          [214, 18],
          [262, 70],
          [334, 92],
          [46, 98],
        ].map(([x, y]) => (
          <circle key={x} cx={x} cy={y} r="1" fill="#f0f2e9" opacity=".55" />
        ))}
        <circle cx="308" cy="36" r="13" fill="#7fa9b8" />
        <path d="M298 32q8-9 17-6q-3 8-9 9t-8-3Z" fill="#9bc964" />
        <path d="M0 142Q60 132 130 140T260 138T360 142V170H0Z" fill="#8d928a" />
        <ellipse cx="66" cy="153" rx="22" ry="4" fill="#6f746d" />
        <ellipse cx="296" cy="156" rx="28" ry="5" fill="#6f746d" />
        <g className="moon-rock">
          <path d="M122 126l7-7 9 1 5 8-3 9-11 2-8-5Z" fill="#c9cec3" />
          <text x="132" y="112">
            1 kg
          </text>
        </g>
        <g className="moon-rock">
          <path d="M206 112l14-9 17 4 7 14-6 14-20 4-14-9Z" fill="#c9cec3" />
          <text x="225" y="95">
            4 kg
          </text>
        </g>
      </svg>
      <figcaption>
        <span>
          No air, but still gravity. Both land at the same moment. A 1.2 m drop
          takes about 1.2 seconds on the Moon, shown at real speed.
        </span>
        <button
          type="button"
          className="text-button"
          onClick={() => setRun(run + 1)}
        >
          <RotateCcw size={13} /> Replay
        </button>
      </figcaption>
    </figure>
  );
}

const layers = [
  {
    title: "The answer",
    text: "“They land together.” It’s correct, so most checks stop here.",
    card: "They land together.",
  },
  {
    title: "The reasoning",
    text: "The reason is judged on its own, apart from the final answer.",
    card: "“…because with no air…”",
  },
  {
    title: "The exact words",
    text: "Every label must quote the student. If the words aren’t in the answer, code rejects the diagnosis.",
    card: "“no air there is no gravity”",
  },
  {
    title: "One better question",
    text: "It asks a question and holds back the solution, so the student does the correcting.",
    card: "Would the balls fall at all?",
  },
];

/** The four layers of a diagnosis separate as the section scrolls into view. */
export function ExplodedDiagnosis() {
  const section = useRef<HTMLElement>(null);
  const reduced = useReducedMotion();
  useEffect(() => {
    const element = section.current!;
    if (reduced) {
      element.style.setProperty("--spread", "1");
      return;
    }
    let frame = 0;
    const update = () => {
      frame = 0;
      const { top } = element.getBoundingClientRect(),
        view = window.innerHeight;
      const progress = (view * 0.88 - top) / (view * 0.55);
      element.style.setProperty(
        "--spread",
        Math.max(0, Math.min(1, progress)).toFixed(3),
      );
    };
    const schedule = () => {
      frame ||= requestAnimationFrame(update);
    };
    update();
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", schedule);
      window.removeEventListener("resize", schedule);
    };
  }, [reduced]);
  return (
    <section
      className="exploded"
      ref={section}
      aria-labelledby="exploded-title"
    >
      <div className="exploded-copy">
        <h2 id="exploded-title">What’s inside one answer</h2>
        <ol>
          {layers.map((layer) => (
            <li key={layer.title}>
              <strong>{layer.title}</strong>
              <span>{layer.text}</span>
            </li>
          ))}
        </ol>
      </div>
      <div className="exploded-stage" aria-hidden="true">
        <div className="exploded-stack">
          {layers.map((layer, i) => (
            <div
              key={layer.title}
              className="exploded-layer"
              style={{ "--i": layers.length - 1 - i } as CSSProperties}
            >
              <b>{i + 1}</b>
              {layer.card}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
