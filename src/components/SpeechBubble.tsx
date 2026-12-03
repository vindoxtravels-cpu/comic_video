import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { FONT, T } from "./theme";

// Cloud-edged speech bubble with a two-circle tail (style guide section 5).
// Pops in: scale 0.6 -> 1.08 -> 1 over 8 frames; tail circles 2 frames later.
// Keep text to 3 words or fewer.

type Props = {
  text: string;
  /** Bubble centre, frame coordinates. */
  x: number;
  y: number;
  /** Where the tail points (the speaker's mouth). */
  tailTo: [number, number];
  enterAt?: number;
  exitAt?: number;
  fontSize?: number;
};

export const SpeechBubble: React.FC<Props> = ({ text, x, y, tailTo, enterAt = 0, exitAt, fontSize = 34 }) => {
  const frame = useCurrentFrame();
  const t = frame - enterAt;
  const scale = interpolate(t, [0, 5, 8], [0.6, 1.08, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const appear = interpolate(t, [0, 2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const tail1 = interpolate(t, [2, 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const tail2 = interpolate(t, [4, 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const out = exitAt === undefined ? 1 : interpolate(frame, [exitAt - 5, exitAt], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const rx = Math.max(110, text.length * fontSize * 0.33 + 46);
  const ry = fontSize * 1.45;
  const lobes = 8;
  const lobeR = ry * 0.52;
  const circles = Array.from({ length: lobes }, (_, i) => {
    const a = (i / lobes) * Math.PI * 2 + 0.2;
    return { cx: Math.cos(a) * rx * 0.86, cy: Math.sin(a) * ry * 0.78, r: lobeR * (i % 2 ? 1 : 1.15) };
  });

  // tail: two circles stepping from the bubble edge toward the speaker
  const dx = tailTo[0] - x;
  const dy = tailTo[1] - y;
  const len = Math.hypot(dx, dy) || 1;
  const ux = dx / len;
  const uy = dy / len;
  const edge = Math.min(rx, ry) + lobeR * 0.6;
  const t1 = { cx: ux * (edge + 18), cy: uy * (edge + 18), r: 16 };
  const t2 = { cx: ux * (edge + 50), cy: uy * (edge + 50), r: 9 };

  const pad = rx + lobeR + 80;
  const shape = (fill: string, stroke?: boolean) => (
    <g>
      <ellipse cx={0} cy={0} rx={rx} ry={ry} fill={fill} stroke={stroke ? T.ink : undefined} strokeWidth={stroke ? 6 : undefined} />
      {circles.map((c, i) => (
        <circle key={i} cx={c.cx} cy={c.cy} r={c.r} fill={fill} stroke={stroke ? T.ink : undefined} strokeWidth={stroke ? 6 : undefined} />
      ))}
    </g>
  );

  return (
    <svg
      style={{ position: "absolute", left: x - pad, top: y - pad, overflow: "visible", opacity: appear * out }}
      width={pad * 2}
      height={pad * 2}
      viewBox={`${-pad} ${-pad} ${pad * 2} ${pad * 2}`}
    >
      <g transform={`scale(${tail1})`} style={{ transformOrigin: `${t1.cx}px ${t1.cy}px` }}>
        <circle cx={t1.cx} cy={t1.cy} r={t1.r} fill={T.paper} stroke={T.ink} strokeWidth={3} />
      </g>
      <g transform={`scale(${tail2})`} style={{ transformOrigin: `${t2.cx}px ${t2.cy}px` }}>
        <circle cx={t2.cx} cy={t2.cy} r={t2.r} fill={T.paper} stroke={T.ink} strokeWidth={3} />
      </g>
      <g transform={`scale(${scale})`}>
        {shape(T.ink, true)}
        {shape(T.paper)}
        <text x={0} y={fontSize * 0.36} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={fontSize} fill={T.ink}>
          {text}
        </text>
      </g>
    </svg>
  );
};
