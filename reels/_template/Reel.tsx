import React from 'react';
import { AbsoluteFill, Audio, staticFile } from 'remotion';
import { Beat, CaptionTrack, EndCard, ReelCanvas, SafeZoneGuide, TickerTape, TimelineProvider } from '../../src/ds';
import captions from './captions.json';
import cfg from './reel.json';
import timings from './timings.json';

/* Skeleton. After `npm run vo -- <slug>` the beats in timings.json exist; add one
   <Beat id="…"> per beat with its scene component. Pattern to copy:
   reels/demo-acme/Reel.tsx. Component list: src/ds/CATALOG.md. */

export const reel = { durationInFrames: Math.ceil(timings.duration * 30) };

const TICKER = [{ symbol: 'NIFTY 50', change: 0 }]; // story-relevant symbols only

export function Reel() {
  return (
    <TimelineProvider timings={timings}>
      <AbsoluteFill>
        <ReelCanvas canvas={cfg.canvas as 'ink'} pattern={cfg.pattern as 'grid'}>
          <TickerTape items={TICKER} y={cfg.tickerY} pxPerSec={70} />
          {/* <Beat id="hook"><Hook /></Beat> … */}
          <Beat id="end"><EndCard at={4} /></Beat>
          <CaptionTrack cues={captions} accentColor={cfg.accent} plate="none" />
          <SafeZoneGuide />
        </ReelCanvas>
        {cfg.master && <Audio src={staticFile(cfg.master)} />}
      </AbsoluteFill>
    </TimelineProvider>
  );
}
