import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { FONT, Mode, T } from "./theme";

// Key-text card, top-left (style guide section 4). Frames are relative to the
// enclosing <Sequence>. Slides in from x-40 over 10 frames, lines stagger by 4,
// fades out over 6 frames before `exitAt`.

type Props = {
  title: string;
  line?: string;
  meaning?: string;
  /** e.g. [3, 20] shows "03 / 20" */
  counter?: [number, number];
  /** Contrast pair: shows `from ⇄ title`, with `from` dimmed. */
  from?: string;
  mode?: Mode;
  enterAt?: number;
  exitAt?: number;
};

const ease = Easing.out(Easing.cubic);

export const TextCard: React.FC<Props> = ({ title, line, meaning, counter, from, mode = "day", enterAt = 0, exitAt }) => {
  const frame = useCurrentFrame();
  const t = frame - enterAt;
  const inP = interpolate(t, [0, 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const outP = exitAt === undefined ? 1 : interpolate(frame, [exitAt - 6, exitAt], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const lineIn = (i: number) => interpolate(t, [4 + i * 4, 12 + i * 4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });

  const night = mode === "night";
  const headText = from ? `${from} ⇄ ${title}` : title;
  // shrink long text to fit the 640 px card (Inter is ~0.56 em per character at weight 800)
  const fit = (text: string, max: number, em: number) => Math.min(max, Math.floor((640 - 72) / Math.max(1, text.length * em)));
  const titleSize = fit(headText, 84, 0.56);
  const lineSize = line ? fit(line, 40, 0.54) : 40;

  return (
    <div
      style={{
        position: "absolute",
        left: 56,
        top: 64,
        width: 640,
        minHeight: 300,
        boxSizing: "border-box",
        padding: "56px 36px 40px",
        borderRadius: 28,
        backgroundColor: night ? T.cardNight : T.paper,
        border: `2px solid ${night ? "rgba(255,249,240,0.10)" : "rgba(43,36,51,0.10)"}`,
        boxShadow: "0 12px 28px rgba(43,36,51,0.18)",
        fontFamily: FONT,
        textAlign: "center",
        opacity: inP * outP,
        transform: `translateX(${(1 - inP) * -40}px)`,
      }}
    >
      <div style={{ position: "absolute", left: 32, top: 24, width: 120, height: 10, borderRadius: 5, backgroundColor: night ? T.brandWarm : T.brand }} />
      <div
        style={{
          fontSize: titleSize,
          fontWeight: 800,
          lineHeight: 1.1,
          color: night ? T.headlineNight : T.headline,
          opacity: lineIn(0),
          transform: `translateY(${(1 - lineIn(0)) * 12}px)`,
        }}
      >
        {from ? (
          <>
            <span style={{ opacity: 0.35 }}>{from}</span> ⇄ {title}
          </>
        ) : (
          title
        )}
      </div>
      {line ? (
        <div style={{ marginTop: 18, fontSize: lineSize, fontWeight: 700, color: night ? T.paper : T.ink, opacity: lineIn(1), transform: `translateY(${(1 - lineIn(1)) * 12}px)` }}>
          {line}
        </div>
      ) : null}
      {meaning ? (
        <div style={{ marginTop: 10, fontSize: 32, fontWeight: 500, color: T.muted, opacity: lineIn(2) }}>{meaning}</div>
      ) : null}
      {counter ? (
        <div style={{ position: "absolute", right: 28, bottom: 18, fontSize: 22, fontWeight: 500, color: T.muted, opacity: lineIn(2) }}>
          {String(counter[0]).padStart(2, "0")} / {String(counter[1]).padStart(2, "0")}
        </div>
      ) : null}
    </div>
  );
};
