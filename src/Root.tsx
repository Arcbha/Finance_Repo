import React from 'react';
import { Composition } from 'remotion';
import { Reel, reel } from './active-reel';

// One composition: the active reel (set by `npm run studio|render -- <slug>`).
export const RemotionRoot: React.FC = () => (
  <Composition id="Reel" component={Reel} durationInFrames={reel.durationInFrames} fps={30} width={1080} height={1920} />
);
