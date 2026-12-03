import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT, T } from "./theme";

// Map pin that drops in with a bounce, then a label pill slides out.
// (x, y) is the point of the pin on the ground, in frame coordinates.

type Props = {
  x: number;
  y: number;
  label?: string;
  color?: string;
  enterAt?: number;
  exitAt?: number;
  size?: number;
};

export const LocationPin: React.FC<Props> = ({ x, y, label, color = T.headline, enterAt = 0, exitAt, size = 1 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame - enterAt;
  const drop = spring({ frame: t, fps, config: { damping: 9, stiffness: 140, mass: 0.6 } });
  const fall = (1 - drop) * -160;
  const labelIn = interpolate(t, [10, 18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const out = exitAt === undefined ? 1 : interpolate(frame, [exitAt - 6, exitAt], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const visible = t >= 0 ? 1 : 0;

  return (
    <div style={{ position: "absolute", left: x, top: y, opacity: visible * out }}>
      <svg width={140 * size} height={40 * size} viewBox="-70 -20 140 40" style={{ position: "absolute", left: -70 * size, top: -20 * size }}>
        <ellipse cx={0} cy={0} rx={30 * (0.5 + drop * 0.5)} ry={9 * (0.5 + drop * 0.5)} fill={T.ink} opacity={0.2} />
      </svg>
      <svg
        width={90 * size}
        height={120 * size}
        viewBox="-45 -116 90 120"
        style={{ position: "absolute", left: -45 * size, top: (-116 + fall) * size, overflow: "visible" }}
      >
        <path d="M0,0 C-10,-30 -38,-50 -38,-76 A38,38 0 1 1 38,-76 C38,-50 10,-30 0,0 Z" fill={color} stroke={T.ink} strokeWidth={4} strokeLinejoin="round" />
        <circle cx={0} cy={-76} r={15} fill={T.paper} stroke={T.ink} strokeWidth={3} />
      </svg>
      {label ? (
        <div
          style={{
            position: "absolute",
            left: 34 * size,
            top: (-118 + fall) * size,
            padding: "8px 18px",
            borderRadius: 999,
            backgroundColor: T.brand,
            color: "#FFFFFF",
            fontFamily: FONT,
            fontWeight: 700,
            fontSize: 26 * size,
            whiteSpace: "nowrap",
            border: `3px solid ${T.ink}`,
            opacity: labelIn,
            transform: `translateX(${(1 - labelIn) * -16}px)`,
          }}
        >
          {label}
        </div>
      ) : null}
    </div>
  );
};
