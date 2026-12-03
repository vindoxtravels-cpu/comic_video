import React, { useMemo } from "react";
import { AbsoluteFill, Easing, interpolate, random, Sequence, useCurrentFrame } from "remotion";
import { Background } from "../components/Background";
import { LocationPin } from "../components/LocationPin";
import { Confetti, IdeaBurst, LightCone, QuestionMarks, TimeTint, Vignette } from "../components/Overlays";
import { SpeechBubble } from "../components/SpeechBubble";
import { TextCard } from "../components/TextCard";
import { Character, Expression } from "./Character";
import { FPS, SceneData, SCENES, SINCE_WORD_START, SINGER_MOUTH, Viseme } from "./data";
import {
  armsAt,
  bubblesFor,
  cameraAt,
  cardCue,
  confettiFor,
  expressionFor,
  gesturesFor,
  ideaFor,
  layout,
  pinsFor,
  Placement,
  questionMarksFor,
} from "./direction";

// "Study in Germany": one Sequence per scene from scenes/scenes.json. Each scene
// runs XFADE frames past its end while the next scene fades in on top of it.
// The video is silent: there is deliberately no <Audio> here.

const XFADE = 12;
const CHORUS = new Set([7, 8, 9, 17, 18, 19]);

/** Blink: 4 frames every 3–4 s, seeded per character. */
const blinkAt = (id: string, f: number) => {
  const period = 90 + Math.floor(random(`blink-period-${id}`) * 30);
  const t = (f + Math.floor(random(`blink-offset-${id}`) * period)) % period;
  return [0.5, 1, 1, 0.5][t] ?? 0;
};

const Actor: React.FC<{ p: Placement; scene: SceneData; f: number; local: number; gestures: ReturnType<typeof gesturesFor> }> = ({ p, scene, f, local, gestures }) => {
  const sec = f / FPS;
  const phase = random(`idle-${p.id}`) * Math.PI * 2;
  const expression: Expression = expressionFor(p.id, scene, f);
  // only the singer (Kavi) opens his mouth, and only while a word is sung
  const sung = p.id === "kavi" ? SINGER_MOUTH[f] : null;
  const mouth: Viseme = sung ?? (expression === "happy" ? "smile" : "rest");

  let bob = Math.sin(sec * Math.PI * 2 + phase) * 2;
  if (CHORUS.has(scene.id) && !["kavi", "mira", "otto"].includes(p.id)) bob = -Math.abs(Math.sin(sec * Math.PI * 2 + phase)) * 12;
  let x = p.x;
  if (p.enterFromX !== undefined) {
    const walk = interpolate(local, [0, 40], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.quad) });
    x = p.enterFromX + (p.x - p.enterFromX) * walk;
    if (walk < 1) bob -= Math.abs(Math.sin(local / 3.5)) * 10;
  }
  const since = p.id === "kavi" ? SINCE_WORD_START[f] : Infinity;
  const nod = since < 10 ? Math.sin((since / 10) * Math.PI) * 2.5 : 0;
  const headTilt = Math.sin(sec * 1.1 + phase) * 1.5 + nod;
  const [armLeft, armRight] = armsAt(p.id, gestures, f);

  return (
    <Character
      id={p.id}
      x={x}
      feetY={p.feetY}
      scale={p.scale}
      expression={expression}
      mouth={mouth}
      armLeft={armLeft}
      armRight={armRight}
      headTilt={headTilt}
      bob={bob}
      blink={blinkAt(p.id, f)}
    />
  );
};

const Scene: React.FC<{ scene: SceneData; first: boolean }> = ({ scene, first }) => {
  const local = useCurrentFrame();
  const f = scene.startF + local;
  const placements = useMemo(() => layout(scene), [scene]);
  const gestures = useMemo(() => gesturesFor(scene), [scene]);
  const bubbles = useMemo(() => bubblesFor(scene), [scene]);
  const pins = useMemo(() => pinsFor(scene), [scene]);
  const card = useMemo(() => cardCue(scene), [scene]);
  const L = (abs: number) => abs - scene.startF; // absolute frame -> Sequence frame

  const cam = cameraAt(scene, f);
  const opacity = first ? 1 : interpolate(local, [0, XFADE], [0, 1], { extrapolateRight: "clamp" });
  const actors = (slot: Placement["slot"]) =>
    placements.filter((p) => p.slot === slot).map((p) => <Actor key={p.id} p={p} scene={scene} f={f} local={local} gestures={gestures} />);
  const kavi = placements.find((p) => p.id === "kavi");
  const mira = placements.find((p) => p.id === "mira");
  const night = scene.mode === "night";

  return (
    <AbsoluteFill style={{ opacity }}>
      {/* camera: everything inside zooms and pans together */}
      <AbsoluteFill style={{ transform: `scale(${cam.zoom})`, transformOrigin: `${cam.focus[0]}px ${cam.focus[1]}px` }}>
        <Background
          location={scene.location}
          far={scene.far}
          near={scene.near}
          panX={cam.panX}
          farShift={cam.farScroll}
          behindMid={actors("behindMid")}
          behindNear={actors("behindNear")}
        >
          {scene.location === "night-market" ? (
            <>
              <LightCone x={198} y={420} />
              <LightCone x={1778} y={420} />
            </>
          ) : null}
          {actors("front")}
        </Background>
        <AbsoluteFill style={{ transform: `translateX(${-cam.panX}px)` }}>
          {mira
            ? questionMarksFor(scene).map((at) => <QuestionMarks key={at} x={mira.x - 20} y={360} at={L(at)} />)
            : null}
          {mira ? ideaFor(scene).map((at) => <IdeaBurst key={at} x={mira.x - 30} y={230} at={L(at)} />) : null}
          {kavi
            ? bubbles.map((b) => <SpeechBubble key={b.from} text={b.text} x={kavi.x + 250} y={210} tailTo={[kavi.x + 60, 420]} enterAt={L(b.from)} exitAt={L(b.to)} />)
            : null}
          {pins.map((p) => (
            <LocationPin key={p.label} x={p.x} y={p.y} label={p.label} enterAt={L(p.from)} exitAt={scene.endF - scene.startF} />
          ))}
        </AbsoluteFill>
      </AbsoluteFill>

      {scene.tint ? <TimeTint tint={scene.tint} /> : null}
      {night ? <Vignette /> : null}
      {confettiFor(scene).map((at) => (
        <Confetti key={at} at={L(at)} duration={75} seed={`confetti-${scene.id}`} />
      ))}
      {scene.card && card ? (
        <TextCard
          title={scene.card.title}
          line={scene.card.line ?? undefined}
          from={(scene.card as { from?: string }).from}
          counter={[scene.id, SCENES.length]}
          mode={scene.mode}
          enterAt={L(card.from)}
          exitAt={L(card.to)}
        />
      ) : null}
    </AbsoluteFill>
  );
};

export const StudyVideo: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    {SCENES.map((s, i) => {
      const last = i === SCENES.length - 1;
      return (
        <Sequence key={s.id} from={s.startF} durationInFrames={s.endF - s.startF + (last ? 0 : XFADE)} name={`Scene ${s.id}`}>
          <Scene scene={s} first={i === 0} />
        </Sequence>
      );
    })}
  </AbsoluteFill>
);
