// Timing data for the video: scenes, sung words and lip-sync, all in frames.
import scenesJson from "../../scenes/scenes.json";
import transcript from "../../scenes/transcript.corrected.json";
import manifest from "../../backgrounds/manifest.json";

export const FPS = 30;
export const AUDIO_SECONDS = scenesJson.duration; // 180.689
// A video holds whole frames: 180.689 s x 30 = 5420.67, so the nearest whole
// frame count is 5421 (180.700 s), 11 ms longer than the audio.
export const DURATION_FRAMES = Math.round(AUDIO_SECONDS * FPS);

export const toFrame = (s: number) => Math.round(s * FPS);

export type Viseme = "rest" | "smile" | "ee" | "aa" | "oo" | "ff";

export type Word = { text: string; start: number; end: number; startF: number; endF: number; segment: number };

export const WORDS: Word[] = transcript.segments.flatMap((seg) =>
  seg.words.map((w) => ({
    text: w.word,
    start: w.start,
    end: w.end,
    startF: toFrame(w.start),
    endF: Math.max(toFrame(w.end), toFrame(w.start) + 2),
    segment: seg.id,
  })),
);

export type SceneData = (typeof scenesJson.scenes)[number] & {
  startF: number;
  endF: number;
  words: Word[];
  location: string;
  far?: string;
  near?: string;
  tint?: "golden" | "dusk" | "night";
  mode: "day" | "night";
  baseZoom: number;
  baseFocus?: [number, number];
};

type SceneOverride = { location: string; far?: string; near?: string; tint?: string; cameraZoom?: number; cameraFocus?: number[] };

export const SCENES: SceneData[] = scenesJson.scenes.map((s, i, all) => {
  const o = (manifest.scenes as Record<string, SceneOverride>)[String(s.id)];
  const startF = toFrame(s.start);
  const endF = i === all.length - 1 ? DURATION_FRAMES : toFrame(all[i + 1].start);
  const loc = (manifest.locations as Record<string, { mode: string }>)[o.location];
  return {
    ...s,
    startF,
    endF,
    words: WORDS.filter((w) => w.start >= s.start - 1e-6 && w.end <= s.end + 1e-6),
    location: o.location,
    far: o.far,
    near: o.near,
    tint: o.tint as SceneData["tint"],
    mode: loc.mode as "day" | "night",
    baseZoom: o.cameraZoom ?? 1,
    // manifest focus is in 2400-wide layer coordinates; the frame starts 240 px in
    baseFocus: o.cameraFocus ? [o.cameraFocus[0] - 240, o.cameraFocus[1]] : undefined,
  };
});

// ---------------------------------------------------------------- lip-sync
const clean = (w: string) => w.toLowerCase().replace(/[^a-z]/g, "");

/** Mouth shapes for one word, from its letters (no phoneme data in a song). */
export const visemesForWord = (word: string): Viseme[] => {
  const seq: Viseme[] = [];
  for (const ch of clean(word)) {
    const v: Viseme | null =
      ch === "a" ? "aa" : "eiy".includes(ch) ? "ee" : "ouw".includes(ch) ? "oo" : "fv".includes(ch) ? "ff" : "mbp".includes(ch) ? "rest" : null;
    if (v && seq[seq.length - 1] !== v) seq.push(v);
  }
  while (seq.length > 1 && seq[seq.length - 1] === "rest") seq.pop();
  if (!seq.some((v) => v !== "rest")) return ["ee"];
  return seq;
};

/** Per-frame mouth shape for the singer, or null when not singing. */
export const SINGER_MOUTH: (Viseme | null)[] = (() => {
  const out: (Viseme | null)[] = new Array(DURATION_FRAMES + 30).fill(null);
  for (const w of WORDS) {
    const len = w.endF - w.startF;
    let seq = visemesForWord(w.text);
    const maxShapes = Math.max(1, Math.floor(len / 3)); // hold each shape 3+ frames
    if (seq.length > maxShapes) seq = Array.from({ length: maxShapes }, (_, i) => seq[Math.floor((i * seq.length) / maxShapes)]);
    if (seq[0] === "rest" && seq.length === 1) seq = ["ee"];
    for (let f = w.startF; f < w.endF; f++) {
      const idx = Math.min(seq.length - 1, Math.floor(((f - w.startF) / len) * seq.length));
      out[f] = seq[idx];
    }
  }
  return out;
})();

/** Frames since the most recent word started (for head nods), or Infinity. */
export const SINCE_WORD_START: number[] = (() => {
  const out = new Array(DURATION_FRAMES + 30).fill(Infinity);
  let last = -Infinity;
  const starts = new Set(WORDS.map((w) => w.startF));
  for (let f = 0; f < out.length; f++) {
    if (starts.has(f)) last = f;
    out[f] = f - last;
  }
  return out;
})();

// ---------------------------------------------------------------- key words
const STOP = new Set(["the", "a", "an", "in", "is", "to", "and", "of", "for", "on", "your", "you", "with", "it", "or", "my", "where", "this", "that"]);

/** First sung word in the scene that matches a word of `text` (prefix match, 4+ letters). */
export const keyWord = (scene: SceneData, text: string): Word | undefined => {
  const keys = text
    .split(/[^A-Za-z0-9-]+/)
    .map(clean)
    .filter((k) => k.length >= 3 && !STOP.has(k));
  return scene.words.find((w) => {
    const c = clean(w.text);
    if (STOP.has(c) || c.length < 3) return false;
    return keys.some((k) => c === k || (k.length >= 4 && c.startsWith(k)) || (c.length >= 4 && k.startsWith(c)));
  });
};

/** First word in the scene whose text starts with `prefix` (case-insensitive). */
export const findWord = (scene: SceneData, prefix: string): Word | undefined =>
  scene.words.find((w) => clean(w.text).startsWith(clean(prefix)));

/** Words in the scene that start a sung line. */
export const lineStarts = (scene: SceneData): Word[] =>
  scene.words.filter((w, i, arr) => i === 0 || arr[i - 1].segment !== w.segment);
