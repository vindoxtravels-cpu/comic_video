// Remotion settings for the CLI (studio and render).
// Asset folders (input, reference, characters, backgrounds, scenes) are linked
// read-only into public/, so use staticFile("input/clip.mp4") etc. in code.
import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.setCodec("h264");
