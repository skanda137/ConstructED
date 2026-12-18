import { Composition } from "remotion";
import { RadarScene } from "./RadarScene";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="ConceptRadar"
        component={RadarScene}
        durationInFrames={240}
        fps={30}
        width={680}
        height={320}
      />
    </>
  );
};
