import React from "react";
import { AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Background } from "../components/Background";
import { LocationPin } from "../components/LocationPin";
import { Confetti, IdeaBurst, IrisWipe, LightCone, QuestionMarks, TimeTint, Vignette } from "../components/Overlays";
import { SpeechBubble } from "../components/SpeechBubble";
import { TextCard } from "../components/TextCard";
import { FONT, T } from "../components/theme";

// Preview-only compositions: one frame per background variant, and one panel
// per component group. Not part of the final video.

/** A character from characters/<id>/character.svg, feet at (x, feetY). */
export const Actor: React.FC<{ id: string; x: number; feetY?: number; scale?: number; flip?: boolean }> = ({ id, x, feetY = 1010, scale = 1, flip }) => (
  <Img
    src={staticFile(`characters/${id}/character.svg`)}
    style={{
      position: "absolute",
      width: 600 * scale,
      height: 1000 * scale,
      left: x - 300 * scale,
      top: feetY - 960 * scale,
      transform: flip ? "scaleX(-1)" : undefined,
    }}
  />
);

const Label: React.FC<{ text: string }> = ({ text }) => (
  <div
    style={{
      position: "absolute",
      right: 32,
      bottom: 28,
      padding: "10px 22px",
      borderRadius: 999,
      backgroundColor: "rgba(43,36,51,0.82)",
      color: "#FFFFFF",
      fontFamily: FONT,
      fontWeight: 700,
      fontSize: 28,
    }}
  >
    {text}
  </div>
);

type Bg = { label: string; location: string; far?: string; near?: string; tint?: "golden" | "dusk" | "night"; zoom?: number; focus?: [number, number] };

export const BG_VARIANTS: Bg[] = [
  { label: "canal-street · scenes 1–2", location: "canal-street" },
  { label: "study-room (laptop) · scene 3", location: "study-room" },
  { label: "classroom · scene 4", location: "classroom" },
  { label: "study-room (documents) · scenes 5–6", location: "study-room", near: "near-documents" },
  { label: "courtyard (sunny) · scenes 7–8", location: "courtyard" },
  { label: "courtyard (golden) · scenes 9–10", location: "courtyard", far: "far-golden", tint: "golden" },
  { label: "study-room close-up · scene 11", location: "study-room", zoom: 1.6, focus: [1465, 580] },
  { label: "office-counter (bank) · scene 12", location: "office-counter" },
  { label: "office-counter (visa) · scene 13", location: "office-counter", far: "far-visa" },
  { label: "old-town · scene 14", location: "old-town" },
  { label: "countryside-train · scene 15", location: "countryside-train" },
  { label: "airport · scenes 16, 22", location: "airport" },
  { label: "night-market · scenes 17–19", location: "night-market" },
  { label: "rooftop (checklist) · scene 20", location: "rooftop", near: "near-checklist" },
  { label: "rooftop · scene 21", location: "rooftop" },
];

export const BackgroundsPreview: React.FC = () => {
  const frame = useCurrentFrame();
  const v = BG_VARIANTS[Math.min(frame, BG_VARIANTS.length - 1)];
  return (
    <AbsoluteFill>
      <Background location={v.location} far={v.far} near={v.near} zoom={v.zoom} focus={v.focus} />
      {v.tint ? <TimeTint tint={v.tint} /> : null}
      <Label text={v.label} />
    </AbsoluteFill>
  );
};

/** Panels are 30 frames each; render frame 24 of each to see them settled. */
export const COMPONENT_PANELS = 6;

export const ComponentsPreview: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    {/* 1. Day: text card, speech bubble, location pin */}
    <Sequence from={0} durationInFrames={30}>
      <Background location="canal-street">
        <Actor id="kavi" x={1080} />
        <Actor id="mira" x={1460} />
      </Background>
      <TextCard title="Your grand design" line="Study in Germany: the plan" counter={[1, 22]} />
      <SpeechBubble text="Guten Tag!" x={1300} y={230} tailTo={[1140, 420]} enterAt={4} />
      <LocationPin x={1700} y={840} label="Hamburg" enterAt={2} />
      <Label text="TextCard (day) · SpeechBubble · LocationPin" />
    </Sequence>
    {/* 2. Night: night card, contrast pair, light cones, confetti, vignette */}
    <Sequence from={30} durationInFrames={30}>
      <Background location="night-market">
        <LightCone x={198} y={420} />
        <LightCone x={1778} y={420} />
        <Actor id="lena" x={760} scale={0.85} />
        <Actor id="kavi" x={1110} />
        <Actor id="tomas" x={1400} scale={0.85} />
        <Actor id="sami" x={1680} scale={0.85} />
      </Background>
      <Vignette />
      <Confetti at={0} duration={60} />
      <TextCard title="Free" from="Low fee" line="A chance to shine" mode="night" counter={[18, 22]} />
      <Label text="TextCard (night, contrast pair) · LightCone · Confetti · Vignette" />
    </Sequence>
    {/* 3. Reactions: question marks and idea burst */}
    <Sequence from={60} durationInFrames={30}>
      <Background location="study-room">
        <Actor id="kavi" x={760} />
        <Actor id="mira" x={1130} />
      </Background>
      <QuestionMarks x={1110} y={430} at={8} />
      <IdeaBurst x={890} y={250} at={14} />
      <TextCard title="Step 1: Find a course" line="Search the DAAD database" counter={[3, 22]} />
      <Label text="QuestionMarks · IdeaBurst" />
    </Sequence>
    {/* 4. Actor behind the counter (behindMid slot) */}
    <Sequence from={90} durationInFrames={30}>
      <Background location="office-counter" behindMid={<Actor id="otto" x={1560} feetY={1000} />}>
        <Actor id="kavi" x={560} />
        <Actor id="mira" x={860} />
      </Background>
      <TextCard title="Step 5: Blocked account" line="Proof of finances" counter={[12, 22]} />
      <Label text="Background slot: Otto behind the counter" />
    </Sequence>
    {/* 5. Actor seen through train windows (behindNear slot) */}
    <Sequence from={120} durationInFrames={30}>
      <Background location="countryside-train" behindNear={<Actor id="mira" x={840} feetY={1080} scale={0.8} />} />
      <Label text="Background slot: Mira inside the train" />
    </Sequence>
    {/* 6. Iris wipe mid-close, golden tint */}
    <Sequence from={150} durationInFrames={30}>
      <Background location="courtyard" far="far-golden">
        <Actor id="kavi" x={960} />
      </Background>
      <TimeTint tint="golden" />
      <Sequence from={16}>
        <IrisWipe x={960} y={400} />
      </Sequence>
      <Label text="IrisWipe (closing) · TimeTint golden" />
    </Sequence>
  </AbsoluteFill>
);
