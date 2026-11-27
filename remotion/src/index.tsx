import { Composition } from 'remotion';
import { MedVideo } from './MedVideo';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="MedVideo"
        component={MedVideo}
        durationInFrames={300}
        fps={30}
        width={1280}
        height={720}
        defaultProps={{
          scenes: [],
        }}
      />
    </>
  );
};
