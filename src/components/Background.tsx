import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";

// Layered background from backgrounds/<location>/ (see backgrounds/manifest.json).
// Layers are 2400x1080; the frame shows the centre 1920 px. panX moves the
// camera right (px at ground level); far/mid/near move at 0.25/0.5/0.8 of it.

const LAYER_W = 2400;
const OFFSET = (LAYER_W - 1920) / 2;
const PARALLAX = { far: 0.25, mid: 0.5, near: 0.8 } as const;

type Props = {
  location: string;
  far?: string;
  mid?: string;
  near?: string;
  panX?: number;
  zoom?: number;
  /** Point to zoom toward, in frame coordinates (1920x1080). */
  focus?: [number, number];
  /** Extra shift of the far layer only (e.g. scenery streaming past a train). */
  farShift?: number;
  /** Actors standing behind the mid layer (e.g. behind a counter). */
  behindMid?: React.ReactNode;
  /** Actors between mid and near (e.g. seen through train windows). */
  behindNear?: React.ReactNode;
  /** Actors in front of everything (normal case). */
  children?: React.ReactNode;
};

const Layer: React.FC<{ src: string; factor: number; panX: number; shift?: number }> = ({ src, factor, panX, shift = 0 }) => (
  <Img
    src={staticFile(src)}
    style={{
      position: "absolute",
      top: 0,
      left: -OFFSET - panX * factor + shift,
      width: LAYER_W,
      height: 1080,
    }}
  />
);

export const Background: React.FC<Props> = ({
  location,
  far = "far",
  mid = "mid",
  near = "near",
  panX = 0,
  zoom = 1,
  focus = [960, 540],
  farShift = 0,
  behindMid,
  behindNear,
  children,
}) => {
  const base = `backgrounds/${location}`;
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#000" }}>
      <AbsoluteFill
        style={{
          transform: `scale(${zoom})`,
          transformOrigin: `${focus[0]}px ${focus[1]}px`,
        }}
      >
        <Layer src={`${base}/${far}.svg`} factor={PARALLAX.far} panX={panX} shift={farShift} />
        {behindMid ? <AbsoluteFill style={{ transform: `translateX(${-panX * PARALLAX.mid}px)` }}>{behindMid}</AbsoluteFill> : null}
        <Layer src={`${base}/${mid}.svg`} factor={PARALLAX.mid} panX={panX} />
        {behindNear ? <AbsoluteFill style={{ transform: `translateX(${-panX * PARALLAX.near}px)` }}>{behindNear}</AbsoluteFill> : null}
        <Layer src={`${base}/${near}.svg`} factor={PARALLAX.near} panX={panX} />
        <AbsoluteFill style={{ transform: `translateX(${-panX}px)` }}>{children}</AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
