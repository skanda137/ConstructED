import {
  AbsoluteFill,
  Interactive,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

/** The procedural field is one generated graphic, not separate editable data points. */
export const RadarScene = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: "#161B13", overflow: "hidden" }}>
      <Interactive.Div
        name="Radar field"
        style={{ position: "absolute", inset: 0 }}
      >
        <svg viewBox="0 0 680 320" width="100%" height="100%" fill="none">
          <defs>
            <radialGradient id="radar-fill">
              <stop stopColor="#9BC964" stopOpacity=".14" />
              <stop offset="1" stopColor="#182110" stopOpacity="0" />
            </radialGradient>
            <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="1">
              <stop stopColor="#CCF481" stopOpacity=".24" />
              <stop offset="1" stopColor="#CCF481" stopOpacity="0" />
            </linearGradient>
            <filter id="grain">
              <feTurbulence
                baseFrequency=".78"
                numOctaves="3"
                seed="7"
                stitchTiles="stitch"
              />
              <feColorMatrix type="saturate" values="0" />
              <feComponentTransfer>
                <feFuncA type="linear" slope=".12" />
              </feComponentTransfer>
              <feBlend in="SourceGraphic" mode="soft-light" />
            </filter>
          </defs>
          <rect width="680" height="320" fill="#171D13" filter="url(#grain)" />
          <circle cx="430" cy="160" r="200" fill="url(#radar-fill)" />
          {[44, 84, 124, 164].map((r) => (
            <circle
              key={r}
              cx="430"
              cy="160"
              r={r}
              stroke="#B4CF96"
              strokeOpacity=".15"
              strokeWidth=".7"
            />
          ))}
          <path
            d="M240 160H620M430 -30V350"
            stroke="#B4CF96"
            strokeOpacity=".13"
            strokeWidth=".7"
          />
          <path
            d="M296 26L564 294M296 294L564 26"
            stroke="#B4CF96"
            strokeOpacity=".08"
            strokeWidth=".7"
          />
          <g
            style={{
              transformOrigin: "430px 160px",
              rotate: `${interpolate(frame, [0, durationInFrames], [0, 360])}deg`,
            }}
          >
            <path
              d="M430 160L430 -8A168 168 0 0 1 598 160Z"
              fill="url(#sweep)"
            />
            <path
              d="M430 160L430 -8"
              stroke="#CCF481"
              strokeOpacity=".65"
              strokeWidth="1"
            />
          </g>
          {Array.from({ length: 18 }, (_, ring) =>
            Array.from({ length: Math.max(6, ring * 7) }, (_, point) => {
              const angle =
                (point / Math.max(6, ring * 7)) * Math.PI * 2 + ring * 0.17;
              const radius = ring * 8.6;
              const highlight = Math.sin(point * 13.7 + ring * 2.2) > 0.65;
              return (
                <circle
                  key={`${ring}-${point}`}
                  cx={430 + Math.cos(angle) * radius}
                  cy={160 + Math.sin(angle) * radius}
                  r={highlight ? 1.25 : 0.65}
                  fill={highlight ? "#CCF481" : "#9AB178"}
                  opacity={highlight ? 0.65 : 0.22}
                />
              );
            }),
          )}
          <circle cx="430" cy="160" r="4" fill="#CCF481" />
          <circle cx="493" cy="93" r="4" fill="#CCF481" />
          <circle cx="358" cy="211" r="3" fill="#CCF481" />
          <path
            d="M493 93L529 57H575M358 211L324 244H278"
            stroke="#CCF481"
            strokeOpacity=".45"
            strokeWidth=".8"
          />
          <text
            x="541"
            y="48"
            fill="#A6BA92"
            fontSize="11"
            fontFamily="sans-serif"
          >
            Reasoning
          </text>
          <text
            x="268"
            y="260"
            fill="#A6BA92"
            fontSize="11"
            fontFamily="sans-serif"
          >
            Understanding
          </text>
        </svg>
      </Interactive.Div>
    </AbsoluteFill>
  );
};
