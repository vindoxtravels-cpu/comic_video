import { Composition } from "remotion";
import { Main } from "./Main";
import { DURATION_FRAMES } from "./video/data";
import { StudyVideo } from "./video/StudyVideo";
import { BG_VARIANTS, BackgroundsPreview, COMPONENT_PANELS, ComponentsPreview } from "./previews/Previews";

export const WIDTH = 1920;
export const HEIGHT = 1080;
export const FPS = 30;

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* The music video: 5421 frames = 180.700 s (audio is 180.689 s). Silent. */}
      <Composition
        id="StudyInGermany"
        component={StudyVideo}
        width={WIDTH}
        height={HEIGHT}
        fps={FPS}
        durationInFrames={DURATION_FRAMES}
      />
      <Composition
        id="Main"
        component={Main}
        width={WIDTH}
        height={HEIGHT}
        fps={FPS}
        durationInFrames={FPS * 10}
      />
      <Composition
        id="PreviewBackgrounds"
        component={BackgroundsPreview}
        width={WIDTH}
        height={HEIGHT}
        fps={FPS}
        durationInFrames={BG_VARIANTS.length}
      />
      <Composition
        id="PreviewComponents"
        component={ComponentsPreview}
        width={WIDTH}
        height={HEIGHT}
        fps={FPS}
        durationInFrames={COMPONENT_PANELS * 30}
      />
    </>
  );
};
