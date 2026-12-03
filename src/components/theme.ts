// Palette tokens and type from reference/style-guide.md.
import { loadFont } from "@remotion/google-fonts/Inter";

const { fontFamily } = loadFont("normal", {
  weights: ["500", "700", "800"],
  subsets: ["latin", "latin-ext"],
});

export const FONT = fontFamily;

export const T = {
  ink: "#2B2433",
  paper: "#FFF9F0",
  mist: "#EDE7F2",
  stone: "#D9D2C7",
  asphalt: "#6E6A78",
  sun: "#FFD36E",
  glow: "#FFC94D",
  leaf: "#6FA86A",
  brand: "#2F6FDE",
  brandWarm: "#FF8A3D",
  headline: "#E0662B",
  headlineNight: "#FFC94D",
  muted: "#7C7486",
  cardNight: "#1E2240",
  pink: "#FF5FA2",
  cyan: "#4FE3E0",
} as const;

export type Mode = "day" | "night";
