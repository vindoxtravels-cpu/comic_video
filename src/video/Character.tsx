import React from "react";
import { Img, staticFile } from "remotion";
import kavi from "../../characters/kavi/rig.json";
import mira from "../../characters/mira/rig.json";
import otto from "../../characters/otto/rig.json";
import lena from "../../characters/lena/rig.json";
import sami from "../../characters/sami/rig.json";
import noor from "../../characters/noor/rig.json";
import tomas from "../../characters/tomas/rig.json";
import priya from "../../characters/priya/rig.json";
import type { Viseme } from "./data";

// One rigged character built from the approved layered SVGs in
// characters/<id>/. The artwork is never redrawn or recoloured here, so every
// character looks the same in every scene; only pose, face and position change.

type Rig = typeof kavi;
export const RIGS: Record<string, Rig> = { kavi, mira, otto, lena, sami, noor, tomas, priya } as Record<string, Rig>;
export type CharId = keyof typeof RIGS;

export type Expression = "neutral" | "happy" | "confused" | "thinking" | "shouting" | "disagreeing";

export type Pose = {
  expression: Expression;
  mouth: Viseme;
  /** Arm raise in degrees (0 = hanging; 90 = straight out sideways; 160 = up). */
  armLeft: number;
  armRight: number;
  headTilt: number;
  /** Vertical body offset in px (negative = up). */
  bob: number;
  /** 0 = eyes open, 1 = closed. */
  blink: number;
};

type Props = Pose & { id: string; x: number; feetY: number; scale: number };

const CANVAS_W = 600;
const CANVAS_H = 1000;
const GROUND = 960;

export const Character: React.FC<Props> = ({ id, x, feetY, scale, expression, mouth, armLeft, armRight, headTilt, bob, blink }) => {
  const rig = RIGS[id];
  const [hx, hy] = rig.pivots.head;
  const headT = { transform: `rotate(${headTilt}deg)`, transformOrigin: `${hx}px ${hy}px` };
  const arm = (name: "arm-left" | "arm-right", raise: number) => {
    const [px, py] = rig.pivots[name];
    const side = name === "arm-left" ? -1 : 1;
    return { transform: `rotate(${-side * raise}deg)`, transformOrigin: `${px}px ${py}px` };
  };

  const layerStyle: React.CSSProperties = { position: "absolute", left: 0, top: 0, width: CANVAS_W, height: CANVAS_H };
  const img = (file: string, key: string) => <Img key={key} src={staticFile(`characters/${id}/${file}`)} style={layerStyle} />;

  const layers: React.ReactNode[] = [];
  for (const layer of rig.layers) {
    const name = layer.name;
    if (name === "expression") {
      layers.push(
        <div key="expr" style={{ ...layerStyle, ...headT }}>
          {img(`expressions/${expression}.svg`, "e")}
          {blink > 0.05 ? <Lids rig={rig} amount={blink} /> : null}
        </div>,
      );
    } else if (name === "mouth") {
      layers.push(
        <div key="mouth" style={{ ...layerStyle, ...headT }}>
          {img(`mouths/${mouth}.svg`, "m")}
        </div>,
      );
    } else if (layer.file) {
      const style = layer.group === "head" ? headT : layer.group === "arm-left" ? arm("arm-left", armLeft) : layer.group === "arm-right" ? arm("arm-right", armRight) : {};
      layers.push(
        <div key={name} style={{ ...layerStyle, ...style }}>
          {img(layer.file, name)}
        </div>,
      );
    }
  }

  return (
    <div
      style={{
        position: "absolute",
        left: x - (CANVAS_W / 2) * scale,
        top: feetY - GROUND * scale + bob,
        width: CANVAS_W,
        height: CANVAS_H,
        transform: `scale(${scale})`,
        transformOrigin: "0 0",
      }}
    >
      {layers}
    </div>
  );
};

/** Skin-coloured eyelids that close over the eyes (blink). */
const Lids: React.FC<{ rig: Rig; amount: number }> = ({ rig, amount }) => {
  const { left, right, rx, ry } = rig.eyes;
  const lid = (cx: number, cy: number, key: string) => {
    const h = 2 * ry * amount + 2;
    const id = `lid-${rig.id}-${key}`;
    return (
      <g key={key}>
        <clipPath id={id}>
          <ellipse cx={cx} cy={cy} rx={rx + 1.5} ry={ry + 1.5} />
        </clipPath>
        <g clipPath={`url(#${id})`}>
          <rect x={cx - rx - 2} y={cy - ry - 2} width={2 * rx + 4} height={h} fill={rig.skin} />
        </g>
        <line x1={cx - rx} x2={cx + rx} y1={cy - ry + h - 2} y2={cy - ry + h - 2} stroke="#2B2433" strokeWidth={3.5} strokeLinecap="round" />
      </g>
    );
  };
  return (
    <svg style={{ position: "absolute", left: 0, top: 0 }} width={CANVAS_W} height={CANVAS_H} viewBox={`0 0 ${CANVAS_W} ${CANVAS_H}`}>
      {lid(left[0], left[1], "l")}
      {lid(right[0], right[1], "r")}
    </svg>
  );
};
