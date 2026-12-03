import React from 'react';
import { Composition } from 'remotion';
import { Film } from './Film';
import { DURATION, FPS } from './edit';

// One timeline, three frames: 16:9 (YouTube, X, sites), 9:16 (Reels, Shorts, TikTok), 1:1 (feeds).
// Every size in the film is in units of the short side, so each format lays itself out.
export const Root: React.FC = () => (
  <>
    <Composition id="Film16x9" component={Film} durationInFrames={DURATION} fps={FPS} width={1920} height={1080} defaultProps={{ music: true }} />
    <Composition id="Film9x16" component={Film} durationInFrames={DURATION} fps={FPS} width={1080} height={1920} defaultProps={{ music: true }} />
    <Composition id="Film1x1" component={Film} durationInFrames={DURATION} fps={FPS} width={1080} height={1080} defaultProps={{ music: true }} />
  </>
);
