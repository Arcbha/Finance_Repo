import React from 'react';
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from 'remotion';
import {
  Beat, Body, CaptionTrack, DuotoneImage, EndCard, Headline, HeroNumber, Label, LogoPlate, PriceLine, ReelCanvas,
  Safe, SafeZoneGuide, TickerTape, TimelineProvider, draw, enter, useVoice,
} from '../../src/ds';
import captions from './captions.json';
import prices from './prices.json';
import cfg from './reel.json';
import timings from './timings.json';

/* cxmt-memory-shock — CXMT dates server DRAM; Micron loses 3.9% on 12 Oct.
   Every beat length comes from timings.json (the VO); every entry is landed on a
   spoken word/clause via useVoice(). Nothing hand-timed. */

export const reel = { durationInFrames: Math.ceil(timings.duration * 30) };

const TICKER = [
  { symbol: 'MU', change: -3.9 },
  { symbol: 'NVDA', change: -1.3 },
  { symbol: 'NASDAQ', change: -0.4 },
];

function Hook() {
  const v = useVoice();
  const frame = useCurrentFrame();
  const hero = v.clause(0);
  const week = v.clause(1);
  const said = v.clause(2);
  const date = v.clause(3);
  return (
    <Safe justify="flex-start" gap={26} style={{ top: 330 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 22 }}>
        <LogoPlate src="assets/micron-logo.png" at={2} height={52} />
        <Label at={2} tier="secondary" size={26}>Micron · one session</Label>
      </div>
      <div style={{ position: 'relative', marginTop: 6 }}>
        <HeroNumber at={hero} to={-3.9} decimals={1} suffix="%" signed tier="neg" size={210} countFrames={36} bloom />
        <div
          style={{
            height: 6,
            backgroundColor: 'var(--canvas-neg)',
            width: 420 * draw(frame, hero + 26, 26),
            marginTop: 8,
          }}
        />
      </div>
      <Label at={week} tier="secondary" size={30} style={{ marginTop: 14 }}>The same week</Label>
      <div style={{ display: 'flex', alignItems: 'center', gap: 24, marginTop: 6 }}>
        <LogoPlate src="assets/cxmt-logo.png" at={said} height={60} />
        <Headline at={said} tier="hero" size={56} aberration={false}>Server DRAM, end of 2026.</Headline>
      </div>
      <div
        style={{
          height: 3,
          backgroundColor: 'var(--text-accent)',
          width: 320 * draw(frame, date, 28),
          marginTop: 2,
        }}
      />
    </Safe>
  );
}

function Context() {
  const v = useVoice();
  const frame = useCurrentFrame();
  const first = v.clause(0);
  const second = v.clause(2);
  const tenth = v.word('tenth');
  const credit = v.clause(3);
  return (
    <Safe justify="flex-start" gap={26} style={{ top: 360 }}>
      <div style={{ ...enter(frame, 0), flexShrink: 0 }}>
        <DuotoneImage src="assets/dram-chip.jpg" width={817} height={330} radius={18} focus="50% 50%" push={0.03} />
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        <Label at={first} tier="secondary" size={24}>Sep 2026</Label>
        <Body at={first + 2} tier="primary" size={36}>Fifth-generation line enters mass production</Body>
        <div
          style={{
            height: 2,
            backgroundColor: 'var(--canvas-line-strong)',
            width: 620 * draw(frame, first + 8, 24),
          }}
        />
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        <Label at={second} tier="secondary" size={24}>10 Oct 2026</Label>
        <Body at={second + 2} tier="primary" size={36}>Denser memory cell shown in Shanghai</Body>
        <div
          style={{
            height: 2,
            backgroundColor: 'var(--canvas-line-strong)',
            width: 620 * draw(frame, tenth, 24),
          }}
        />
      </div>
      <Label at={credit + 8} tier="tertiary" size={20}>Photo: John McMaster · CC BY 4.0</Label>
    </Safe>
  );
}

function Price() {
  const v = useVoice();
  const at = 3;
  return (
    <Safe justify="flex-start" gap={22} style={{ top: 350 }}>
      <Label at={0} tier="secondary" size={24}>{prices.ticker} · Nasdaq</Label>
      <PriceLine
        points={prices.points}
        splitDate={prices.splitDate}
        traded={prices.traded}
        events={prices.events}
        windowLabel={prices.windowLabel}
        reactionLabel={prices.reactionLabel}
        at={at}
        heroAt={v.clauseEnd(0) - 42}
        drawFrames={36}
        reactionFrames={14}
        height={600}
        demo={cfg.demo}
      />
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 22, marginTop: 4 }}>
        <HeroNumber at={v.clause(1)} to={-0.4} decimals={1} suffix="%" signed tier="neg" size={64} countFrames={18} />
        <Label at={v.clause(1) + 4} tier="secondary" size={22}>Nasdaq · 12 Oct</Label>
      </div>
      <Label at={v.clause(2)} tier="primary" size={30}>A stock move, not a market move</Label>
    </Safe>
  );
}

function SoWhat() {
  const v = useVoice();
  const frame = useCurrentFrame();
  const line = v.clause(0);
  const fourth = v.clause(1);
  const squeeze = v.word('squeezes');
  const margins = v.clause(3);
  const names = ['Samsung', 'SK Hynix', 'Micron', 'CXMT'];
  const squeezeP = draw(frame, squeeze, 22);
  return (
    <Safe justify="center" gap={30}>
      <Headline at={line} tier="hero" size={62} aberration={false}>Memory sets the cost of every AI server.</Headline>
      <Label at={line + 6} tier="secondary" size={24}>Four suppliers</Label>
      <div style={{ display: 'flex', gap: 12 }}>
        {names.map((n, i) => (
          <div
            key={n}
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 10,
              width: i === 3 ? 250 : 168,
              height: 96,
              borderRadius: 14,
              backgroundColor: 'var(--canvas-plate)',
              ...enter(frame, i < 3 ? line + 10 + i * 8 : fourth),
            }}
          >
            {i === 3 && <LogoPlate src="assets/cxmt-logo.png" at={fourth + 4} height={36} />}
            <Label at={i < 3 ? line + 10 + i * 8 : fourth} tier={i === 3 ? 'accent' : 'secondary'} size={22}>{n}</Label>
          </div>
        ))}
      </div>
      <div style={{ position: 'relative', width: 620, height: 14, marginTop: 16 }}>
        <div style={{ position: 'absolute', left: 0, top: 0, width: 620, height: 14, backgroundColor: 'var(--canvas-line-strong)', borderRadius: 7 }} />
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            width: 620 * (1 - 0.34 * squeezeP),
            height: 14,
            backgroundColor: 'var(--canvas-neg)',
            borderRadius: 7,
          }}
        />
      </div>
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 18 }}>
        <Label at={fourth + 6} tier="secondary" size={22}>A fourth supplier squeezes</Label>
        <Label at={margins} tier="accent" size={34}>margins</Label>
      </div>
    </Safe>
  );
}

export function Reel() {
  return (
    <TimelineProvider timings={timings}>
      <AbsoluteFill>
        <ReelCanvas
          canvas={cfg.canvas as 'ink'}
          pattern={cfg.pattern as 'grid'}
          cell={72}
          layers={[{ pattern: 'grid', cell: 360, strong: true, opacity: 0.5, cycleSec: 28 }]}
        >
          <TickerTape items={TICKER} y={cfg.tickerY} pxPerSec={60} />
          <Beat id="hook"><Hook /></Beat>
          <Beat id="context"><Context /></Beat>
          <Beat id="price"><Price /></Beat>
          <Beat id="sowhat"><SoWhat /></Beat>
          <Beat id="end"><EndCard at={4} /></Beat>
          <CaptionTrack cues={captions} accentColor={cfg.accent} plate="dark" />
          <SafeZoneGuide />
        </ReelCanvas>
        {cfg.master && <Audio src={staticFile(cfg.master)} />}
      </AbsoluteFill>
    </TimelineProvider>
  );
}
