// Scene direction: blocking, gestures, cues and camera, derived from
// scenes/scenes.json plus the word timings. Times are absolute frames.
import { random } from "remotion";
import { FPS, SceneData, SCENES, Word, findWord, keyWord, lineStarts, toFrame } from "./data";
import type { Expression } from "./Character";

export type Slot = "front" | "behindMid" | "behindNear";
export type Placement = { id: string; x: number; feetY: number; scale: number; slot: Slot; enterFromX?: number };

// Each character keeps one scale everywhere (crowd extras stand a step back).
const FRONT = 1;
const CROWD = 0.82;

/** Crowd members per scene, from characters/BIBLE.md. */
const CROWD_IN: Record<number, string[]> = {
  7: ["lena", "noor", "priya", "tomas", "sami"],
  8: ["lena", "noor", "priya", "tomas", "sami"],
  9: ["lena", "noor", "priya"],
  17: ["lena", "noor", "priya", "tomas", "sami"],
  18: ["lena", "noor", "priya", "tomas", "sami"],
  19: ["lena", "noor", "priya", "tomas", "sami"],
  22: ["lena", "priya", "tomas", "sami"],
};
const CROWD_X = [770, 1170, 1560, 1730, 1880];

export const layout = (s: SceneData): Placement[] => {
  const has = (c: string) => s.characters.includes(c);
  const out: Placement[] = [];
  const crowd = has("Crowd") ? CROWD_IN[s.id] ?? [] : [];
  crowd.forEach((id, i) => out.push({ id, x: CROWD_X[i], feetY: 975, scale: CROWD, slot: "front" }));
  if (s.location === "countryside-train") {
    out.push({ id: "mira", x: 840, feetY: 1080, scale: 0.8, slot: "behindNear" });
    return out;
  }
  if (s.location === "office-counter") {
    out.push({ id: "otto", x: 1560, feetY: 1000, scale: FRONT, slot: "behindMid" });
    out.push({ id: "kavi", x: 830, feetY: 1010, scale: FRONT, slot: "front" });
    out.push({ id: "mira", x: 1160, feetY: 1010, scale: FRONT, slot: "front" });
    return out;
  }
  if (s.id === 16) {
    out.push({ id: "mira", x: 1020, feetY: 1010, scale: FRONT, slot: "front", enterFromX: 1500 });
    out.push({ id: "kavi", x: 1420, feetY: 1010, scale: FRONT, slot: "front" });
    return out;
  }
  if (s.id === 11) {
    // close-up: keep both faces right of the card once the camera zooms in
    out.push({ id: "kavi", x: 1280, feetY: 1010, scale: FRONT, slot: "front" });
    out.push({ id: "mira", x: 1620, feetY: 1010, scale: FRONT, slot: "front" });
    return out;
  }
  if (has("Lead") && has("Friend")) {
    out.push({ id: "kavi", x: 1000, feetY: 1010, scale: FRONT, slot: "front" });
    out.push({ id: "mira", x: 1360, feetY: 1010, scale: FRONT, slot: "front", enterFromX: s.id === 2 ? 2100 : undefined });
  } else if (has("Lead")) {
    out.push({ id: "kavi", x: 1100, feetY: 1010, scale: FRONT, slot: "front" });
  }
  return out;
};

// ---------------------------------------------------------------- expressions
const MIRA_ARC: Record<number, Expression> = { 2: "confused", 3: "thinking", 4: "confused", 5: "thinking", 11: "thinking", 12: "neutral" };

export const expressionFor = (id: string, s: SceneData, f: number): Expression => {
  if (id === "kavi") return s.expression as Expression;
  if (id === "mira") return MIRA_ARC[s.id] ?? "happy";
  if (id === "otto") {
    const free = findWord(s, "free");
    return s.id === 13 && free && f >= free.startF ? "happy" : "neutral";
  }
  return "happy";
};

// ---------------------------------------------------------------- gestures
export type GestureKind = "point" | "wave" | "armsUp" | "present" | "shrug" | "stamp" | "cheer";
export type Gesture = { id: string; kind: GestureKind; side: "left" | "right" | "both"; from: number; dur: number };

const g = (id: string, kind: GestureKind, side: Gesture["side"], from: number, seconds: number): Gesture => ({ id, kind, side, from, dur: Math.round(seconds * FPS) });

const CHORUS = new Set([7, 8, 9, 17, 18, 19]);

export const gesturesFor = (s: SceneData): Gesture[] => {
  const out: Gesture[] = [];
  const card = s.card ? keyWord(s, `${s.card.title} ${s.card.line}`) : undefined;
  const lines = lineStarts(s);
  const ids = layout(s).map((p) => p.id);

  // Kavi: a beat gesture on every sung line, a point at the card on its key word
  if (ids.includes("kavi")) {
    lines.forEach((w, i) => {
      if (CHORUS.has(s.id)) out.push(g("kavi", "armsUp", "both", w.startF, 1.6));
      else out.push(g("kavi", "present", i % 2 ? "left" : "right", w.startF, 1.1));
    });
    if (card && !CHORUS.has(s.id)) out.push(g("kavi", "point", "left", card.startF, 1.5));
    const guten = findWord(s, "guten");
    if (guten) out.push(g("kavi", "wave", "right", guten.startF - 4, 1.8));
    const good = findWord(s, "good");
    if (s.id === 21 && good) out.push(g("kavi", "wave", "right", good.startF - 4, 2));
    if (s.id === 22 || s.id === 16) out.push(g("kavi", "wave", "right", s.startF + 15, (s.endF - s.startF - 30) / FPS));
  }
  // Mira: reacts; arms up on chorus key words; waves on arrival
  if (ids.includes("mira")) {
    if (s.id === 2 || s.id === 4) {
      const l = lines[1] ?? lines[0];
      if (l) out.push(g("mira", "shrug", "both", l.startF, 1.4));
    }
    if (CHORUS.has(s.id)) {
      s.words.filter((w) => /^(germany|free|light)/i.test(w.text)).forEach((w) => out.push(g("mira", "cheer", "both", w.startF - 3, 1.2)));
    }
    if (s.id === 13) {
      const free = findWord(s, "free");
      if (free) out.push(g("mira", "cheer", "both", free.startF, 1.6));
    }
    if (s.id === 16) out.push(g("mira", "wave", "left", s.startF + 50, 2.5));
    if (s.id === 22 || s.id === 21) out.push(g("mira", "wave", "left", s.startF + 30, (s.endF - s.startF - 50) / FPS));
    if (s.id === 6 || s.id === 14) lines.forEach((w) => out.push(g("mira", "present", "right", w.startF + 10, 1)));
  }
  // Otto stamps the forms
  if (ids.includes("otto")) {
    const w = findWord(s, s.id === 12 ? "proof" : "key");
    if (w) out.push(g("otto", "stamp", "right", w.startF, 1.2));
    if (s.id === 13) {
      const free = findWord(s, "free");
      if (free) out.push(g("otto", "stamp", "right", free.startF, 1.2));
    }
  }
  // Crowd dances through the chorus and waves goodbye
  for (const id of ids.filter((x) => !["kavi", "mira", "otto"].includes(x))) {
    if (CHORUS.has(s.id)) lines.forEach((w, i) => out.push(g(id, i % 2 ? "cheer" : "armsUp", "both", w.startF + Math.floor(random(`${id}-${s.id}-${i}`) * 8), 2.2)));
    if (s.id === 22) out.push(g(id, "wave", random(id) > 0.5 ? "left" : "right", s.startF + 20 + Math.floor(random(`${id}w`) * 20), 6));
  }
  return out;
};

/** Target arm raise (degrees) for a gesture at local time t (frames since start). */
const gestureAngle = (kind: GestureKind, t: number, phase: number): [number, number] => {
  const sec = t / FPS;
  switch (kind) {
    case "point":
      return [118 + Math.sin(sec * 6) * 3, 0];
    case "wave":
      return [150 + Math.sin(sec * 12 + phase) * 16, 0];
    case "armsUp":
      return [150 + Math.sin(sec * 8 + phase) * 10, 150 + Math.sin(sec * 8 + phase + Math.PI) * 10];
    case "cheer":
      return [165 + Math.sin(sec * 14) * 6, 165 + Math.sin(sec * 14 + 1) * 6];
    case "present":
      return [48, 0];
    case "shrug":
      return [38, 38];
    case "stamp":
      return [Math.max(0, Math.sin(Math.min(1, sec / 0.6) * Math.PI)) * 75, 0];
  }
};

/** Arm angles for one character at absolute frame f. */
export const armsAt = (id: string, gestures: Gesture[], f: number): [number, number] => {
  const phase = random(`phase-${id}`) * Math.PI * 2;
  const sec = f / FPS;
  // idle sway
  let left = 3 + Math.sin(sec * 1.6 + phase) * 2.5;
  let right = 3 + Math.sin(sec * 1.6 + phase + 1.3) * 2.5;
  for (const ge of gestures) {
    if (ge.id !== id) continue;
    const t = f - ge.from;
    if (t < 0 || t > ge.dur) continue;
    const attack = Math.min(1, t / 6);
    const release = Math.min(1, (ge.dur - t) / 8);
    const w = Math.max(0, Math.min(attack, release));
    const ease = w * w * (3 - 2 * w);
    const [a, b] = gestureAngle(ge.kind, t, phase);
    if (ge.side === "left" || ge.side === "both") left = left * (1 - ease) + (ge.side === "both" ? a : a) * ease;
    if (ge.side === "right" || ge.side === "both") right = right * (1 - ease) + (ge.side === "both" ? b : a) * ease;
  }
  return [left, right];
};

// ---------------------------------------------------------------- cues
export type BubbleCue = { id: string; text: string; from: number; to: number };
export type PinCue = { label: string; x: number; y: number; from: number };

const BUBBLES: [number, string, string][] = [
  [1, "guten", "Guten Tag!"],
  [6, "step", "Step by step!"],
  [13, "golden", "Golden key!"],
  [21, "good", "Good luck!"],
  [22, "see", "See you!"],
];

export const bubblesFor = (s: SceneData): BubbleCue[] =>
  BUBBLES.filter(([id]) => id === s.id).flatMap(([, word, text]) => {
    const w = findWord(s, word);
    return w ? [{ id: "kavi", text, from: w.startF, to: Math.min(s.endF - 4, w.startF + toFrame(1.8)) }] : [];
  });

export const pinsFor = (s: SceneData): PinCue[] => {
  if (s.id === 1) {
    const w = findWord(s, "germany");
    return w ? [{ label: "Germany", x: 1640, y: 930, from: w.startF }] : [];
  }
  if (s.id === 14) {
    const w = findWord(s, "historic");
    return w ? [{ label: "Old town", x: 1700, y: 930, from: w.startF }] : [];
  }
  if (s.id === 16) return [{ label: "Arrivals", x: 1700, y: 930, from: s.startF + 20 }];
  return [];
};

export const cardCue = (s: SceneData): { from: number; to: number } | undefined => {
  if (!s.card) return undefined;
  const w = keyWord(s, `${s.card.title} ${s.card.line}`);
  const from = w ? w.startF : s.startF + 9;
  return { from, to: s.endF };
};

export const confettiFor = (s: SceneData): number[] =>
  [7, 17, 19, 22].includes(s.id) ? s.words.filter((w) => /^germany/i.test(w.text)).slice(0, 1).map((w) => w.startF) : [];

export const questionMarksFor = (s: SceneData): number[] => {
  if (s.id !== 2 && s.id !== 4) return [];
  const l = lineStarts(s);
  return [(l[1] ?? l[0])?.startF ?? s.startF + 30];
};

export const ideaFor = (s: SceneData): number[] => {
  if (![3, 5, 11].includes(s.id)) return [];
  const c = cardCue(s);
  return c ? [c.from + 12] : [];
};

// ---------------------------------------------------------------- camera
export type Camera = { zoom: number; focus: [number, number]; panX: number; farScroll: number };

const smooth = (x: number) => {
  const c = Math.max(0, Math.min(1, x));
  return c * c * (3 - 2 * c);
};

export const cameraAt = (s: SceneData, f: number): Camera => {
  const lead = layout(s).find((p) => p.id === "kavi");
  const focus: [number, number] = s.baseFocus ?? [lead?.x ?? 960, 400];
  const len = s.endF - s.startF;
  const t = (f - s.startF) / len;
  let zoom = 1;
  let panX = 0;
  const card = cardCue(s);
  const key = card?.from ?? s.startF + 15;
  switch (s.camera) {
    case "breathing":
      zoom = 1 + 0.02 * smooth(t);
      break;
    case "push-in":
      zoom = 1 + 0.22 * smooth((f - key) / 20);
      break;
    case "pan":
      panX = -160 + 320 * smooth(t);
      break;
    case "punch": {
      const hits = [key, ...lineStarts(s).map((w) => w.startF)];
      for (const h of hits) {
        const d = f - h;
        if (d >= 0 && d < 6) zoom = Math.max(zoom, 1 + 0.06 * Math.sin((d / 6) * Math.PI));
      }
      break;
    }
  }
  // the train stays put while the countryside streams past
  const farScroll = s.location === "countryside-train" ? -220 + 440 * t : 0;
  if (s.location === "countryside-train") panX = 0;
  return { zoom: zoom * s.baseZoom, focus, panX, farScroll };
};

export { SCENES };
export type { Word };
