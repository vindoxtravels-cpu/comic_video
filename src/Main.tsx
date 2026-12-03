import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

// Placeholder scene. Replace with the real video once the script is ready.
export const Main: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 30], [0, 1], {
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#111",
        color: "white",
        justifyContent: "center",
        alignItems: "center",
        fontFamily: "system-ui, sans-serif",
        fontSize: 96,
        opacity,
      }}
    >
      1920 × 1080 · 30 fps
    </AbsoluteFill>
  );
};
