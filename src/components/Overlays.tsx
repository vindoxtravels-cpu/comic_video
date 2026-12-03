import React from "react";
import { AbsoluteFill, interpolate, random, useCurrentFrame } from "remotion";
import { FONT, T } from "./theme";

// Effects and transitions from style guide sections 5 and 8. Frames are
// relative to the enclosing <Sequence> unless an `at` prop says otherwise.

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Colour wash for time of day. golden = scenes 9-10, dusk = rooftop, night = market. */
export const TimeTint: React.FC<{ tint: "golden" | "dusk" | "night"; strength?: number }> = ({ tint, strength = 1 }) => {
  const c = { golden: ["#FFB060", 0.2], dusk: ["#B07CC3", 0.16], night: ["#1E2240", 0.28] }[tint] as [string, number];
  return <AbsoluteFill style={{ backgroundColor: c[0], opacity: c[1] * strength, mixBlendMode: "multiply" }} />;
};

/** Soft dark edges; keeps attention in the centre. */
export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.35 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(22,26,46,${strength}) 100%)` }} />
);

/** Lamp light cone. (x, y) is the lamp; the cone spreads down to the floor. */
export const LightCone: React.FC<{ x: number; y: number; width?: number; height?: number; color?: string; flicker?: boolean }> = ({
  x,
  y,
  width = 360,
  height = 560,
  color = T.glow,
  flicker = false,
}) => {
  const frame = useCurrentFrame();
  const o = flicker ? 0.32 + Math.sin(frame / 4) * 0.03 : 0.35;
  const id = `cone-${Math.round(x)}-${Math.round(y)}`;
  return (
    <svg style={{ position: "absolute", left: 0, top: 0 }} width={1920} height={1080}>
      <defs>
        <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={color} stopOpacity={o} />
          <stop offset="1" stopColor={color} stopOpacity={0} />
        </linearGradient>
      </defs>
      <path d={`M${x - 18},${y} L${x + 18},${y} L${x + width / 2},${y + height} L${x - width / 2},${y + height} Z`} fill={`url(#${id})`} />
    </svg>
  );
};

/** 3-5 "?" glyphs spiral up from a head and fade over 24 frames. */
export const QuestionMarks: React.FC<{ x: number; y: number; count?: number; at?: number }> = ({ x, y, count = 4, at = 0 }) => {
  const frame = useCurrentFrame() - at;
  if (frame < 0 || frame > 30) return null;
  return (
    <>
      {Array.from({ length: count }, (_, i) => {
        const t = interpolate(frame - i * 3, [0, 24], [0, 1], clamp);
        const a = i * 1.7 + t * 2.4;
        const r = 40 + t * 90;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x + Math.cos(a) * r,
              top: y - t * 150 + Math.sin(a) * r * 0.3,
              fontFamily: FONT,
              fontWeight: 800,
              fontSize: 54 - i * 6,
              color: T.brandWarm,
              WebkitTextStroke: `3px ${T.ink}`,
              opacity: t > 0 ? 1 - Math.max(0, t - 0.6) / 0.4 : 0,
              transform: `rotate(${(i % 2 ? 1 : -1) * 14}deg) scale(${0.6 + t * 0.6})`,
            }}
          >
            ?
          </div>
        );
      })}
    </>
  );
};

/** Idea starburst: 8 rays in sun yellow, 12 frames. */
export const IdeaBurst: React.FC<{ x: number; y: number; at?: number; size?: number }> = ({ x, y, at = 0, size = 1 }) => {
  const frame = useCurrentFrame() - at;
  if (frame < 0 || frame > 14) return null;
  const t = interpolate(frame, [0, 12], [0, 1], clamp);
  const o = interpolate(frame, [0, 3, 9, 14], [0, 1, 1, 0], clamp);
  return (
    <svg style={{ position: "absolute", left: x - 120 * size, top: y - 120 * size, opacity: o }} width={240 * size} height={240 * size} viewBox="-120 -120 240 240">
      {Array.from({ length: 8 }, (_, i) => {
        const a = (i / 8) * Math.PI * 2;
        const r0 = 30 + t * 30;
        const r1 = 60 + t * 50;
        return (
          <line key={i} x1={Math.cos(a) * r0} y1={Math.sin(a) * r0} x2={Math.cos(a) * r1} y2={Math.sin(a) * r1} stroke={T.sun} strokeWidth={14} strokeLinecap="round" />
        );
      })}
      <circle r={22 * (0.6 + t * 0.4)} fill={T.sun} stroke={T.ink} strokeWidth={4} />
    </svg>
  );
};

/** Celebration confetti for chorus hits. Deterministic (seeded). */
export const Confetti: React.FC<{ count?: number; at?: number; duration?: number; seed?: string }> = ({ count = 70, at = 0, duration = 60, seed = "confetti" }) => {
  const frame = useCurrentFrame() - at;
  if (frame < 0 || frame > duration) return null;
  const colors = [T.brand, T.brandWarm, T.sun, T.leaf, T.pink, T.cyan];
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: count }, (_, i) => {
        const x0 = random(`${seed}-x-${i}`) * 1920;
        const speed = 6 + random(`${seed}-s-${i}`) * 8;
        const delay = random(`${seed}-d-${i}`) * 12;
        const f = Math.max(0, frame - delay);
        const y = -40 + f * speed;
        const x = x0 + Math.sin(f / 6 + i) * 30;
        const rot = f * (8 + i % 7);
        const fade = interpolate(frame, [duration - 10, duration], [1, 0], clamp);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: 14,
              height: i % 3 === 0 ? 14 : 24,
              borderRadius: i % 3 === 0 ? 7 : 3,
              backgroundColor: colors[i % colors.length],
              transform: `rotate(${rot}deg)`,
              opacity: fade,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

/**
 * Iris wipe (our signature location change): circle closes on (x, y) over
 * `close` frames, holds ink for `hold`, then opens. Put it in a <Sequence>
 * that starts `close` frames before the cut.
 */
export const IrisWipe: React.FC<{ x?: number; y?: number; close?: number; hold?: number; open?: number }> = ({ x = 960, y = 420, close = 10, hold = 2, open = 10 }) => {
  const frame = useCurrentFrame();
  const maxR = Math.hypot(Math.max(x, 1920 - x), Math.max(y, 1080 - y)) + 20;
  const r =
    frame < close
      ? interpolate(frame, [0, close], [maxR, 0], { ...clamp, easing: (v) => v * v })
      : frame < close + hold
        ? 0
        : interpolate(frame, [close + hold, close + hold + open], [0, maxR], { ...clamp, easing: (v) => 1 - (1 - v) * (1 - v) });
  if (frame > close + hold + open) return null;
  return (
    <svg style={{ position: "absolute", left: 0, top: 0 }} width={1920} height={1080}>
      <defs>
        <mask id="iris">
          <rect width={1920} height={1080} fill="white" />
          <circle cx={x} cy={y} r={r} fill="black" />
        </mask>
      </defs>
      <rect width={1920} height={1080} fill={T.ink} mask="url(#iris)" />
    </svg>
  );
};
