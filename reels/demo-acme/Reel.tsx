import React from 'react';
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from 'remotion';
import {
  AttributionStrip, Beat, Body, CaptionTrack, Card, DrawnArrow, DuotoneImage, EndCard, HeroNumber, Headline, Label,
  LogoPlate, PriceLine, ReelCanvas, Safe, SafeZoneGuide, TickerTape, TimelineProvider, breathe, draw, enter, useVoice,
} from '../../src/ds';
import captions from './captions.json';
import prices from './prices.json';
import cfg from './reel.json';
import timings from './timings.json';

/* DEMO reel — fictional company, invented prices. It exists to show the pattern:
   every Beat's length comes from timings.json (the VO), and every entry inside a
   beat is landed on a spoken word via useVoice(). Nothing is hand-timed. */

export const reel = { durationInFrames: Math.ceil(timings.duration * 30) };
void AttributionStrip; // (available: named-person strip — used when the story has a face)

const TICKER = [
  { symbol: 'ACME', change: 3.4 },
  { symbol: 'NIMBUS', change: 1.2 },
  { symbol: 'NIFTY AUTO', change: -0.4 },
  { symbol: 'NIFTY IT', change: 0.6 },
  { symbol: 'SENSEX', change: 0.2 },
];

function Hook() {
  const v = useVoice();
  const frame = useCurrentFrame();
  const buyer = v.clause(1);
  return (
    <Safe justify="flex-start" gap={34} style={{ top: 360 }}>
      <Label at={0} tier="secondary">Deal · Auto · Software</Label>
      <div style={{ position: 'relative', ...enter(frame, 2) }}>
        <DuotoneImage src="assets/car-unsplash-laurent-perren.jpg" width={817} height={500} radius={20} focus="30% 70%" />
        <div style={{ position: 'absolute', left: 28, bottom: -44 }}>
          <LogoPlate src="assets/acme-motors-logo.svg" at={8} height={62} />
        </div>
      </div>
      <Headline at={v.word('sold')} tier="hero" size={92} style={{ marginTop: 64 }}>
        Sells its software arm.
      </Headline>
      <div style={{ display: 'flex', alignItems: 'center', gap: 26, marginTop: 10 }}>
        <Label at={buyer} tier="secondary" size={24}>Buyer</Label>
        <DrawnArrow at={buyer + 2} length={150} />
        <LogoPlate src="assets/nimbus-tech-logo.svg" at={v.word('Nimbus')} height={58} />
      </div>
    </Safe>
  );
}

function Context() {
  const v = useVoice();
  const frame = useCurrentFrame();
  const back = v.clause(1);
  return (
    <Safe justify="flex-start" gap={30} style={{ top: 380 }}>
      <div style={{ display: 'flex', gap: 30, alignItems: 'flex-end' }}>
        <div style={{ ...enter(frame, 0), flexShrink: 0 }}>
          <DuotoneImage src="assets/rupee-note-fan.png" width={250} height={250} radius={125} focus="50% 50%" />
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          <Label at={4} tier="secondary" size={24}>Nimbus pays</Label>
          <HeroNumber at={v.word('₹3,600')} to={3600} prefix="₹" suffix=" Cr" size={150} />
        </div>
      </div>
      <div style={{ display: 'flex', gap: 18, alignItems: 'baseline' }}>
        <HeroNumber at={v.word('4,500')} to={4500} size={76} tier="primary" countFrames={30} />
        <Label at={v.word('engineers')} tier="secondary" size={26}>Engineers move</Label>
      </div>
      <Card at={back} style={{ marginTop: 26 }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          <Label at={back + 4} tier="secondary" size={22}>Then</Label>
          <Headline at={back + 6} tier="primary" size={60} aberration={false}>Acme buys the work back</Headline>
          <div style={{ display: 'flex', alignItems: 'center', gap: 22 }}>
            <Label at={v.word('five-year')} tier="accent" size={30}>5-year contract</Label>
            <div style={{ height: 3, backgroundColor: 'var(--text-accent)', width: 280 * draw(frame, v.word('five-year') + 6, 40) }} />
          </div>
        </div>
      </Card>
    </Safe>
  );
}

function Price() {
  const v = useVoice();
  const at = 4;
  const drawFrames = Math.max(36, v.clauseEnd(1) - at - 24);
  return (
    <Safe justify="flex-start" style={{ top: 380 }}>
      <Label at={0} tier="secondary" size={24} style={{ marginBottom: 26 }}>{prices.ticker} · NSE</Label>
      <PriceLine
        points={prices.points}
        splitDate={prices.splitDate}
        traded={prices.traded}
        events={prices.events}
        windowLabel={prices.windowLabel}
        reactionLabel={prices.reactionLabel}
        at={at}
        heroAt={v.word('27%')}
        drawFrames={drawFrames}
        reactionFrames={Math.max(20, v.clauseEnd(2) - v.clause(2) - 10)}
        height={640}
        demo={cfg.demo}
      />
    </Safe>
  );
}

function SoWhat() {
  const v = useVoice();
  const frame = useCurrentFrame();
  const ring = 1 + 0.03 * breathe(frame, 90);
  return (
    <Safe justify="center" gap={28}>
      <Headline at={v.clause(0)} tier="secondary" size={84} aberration={false}>
        Stops <span style={{ textDecorationLine: 'line-through', textDecorationThickness: 8 }}>building</span>.
      </Headline>
      <Headline at={v.clause(1)} tier="hero" size={112}>
        Starts <span style={{ color: 'var(--text-accent)' }}>renting</span>.
      </Headline>
      <div style={{ height: 2, backgroundColor: 'var(--canvas-line-strong)', width: `${100 * draw(frame, v.clause(2) - 6, 24)}%`, marginTop: 20 }} />
      <div style={{ display: 'flex', justifyContent: 'space-between', gap: 20 }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          <Label at={v.clause(2)} tier="pos" size={26}>Cheaper today</Label>
          <Body at={v.clause(2) + 4} size={30}>Lower cost base</Body>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10, alignItems: 'flex-end', textAlign: 'right' }}>
          <Label at={v.clause(3)} tier="neg" size={26}>Dependency tomorrow</Label>
          <Body at={v.clause(3) + 4} size={30}>Nimbus sets the price</Body>
        </div>
      </div>
      <div
        style={{
          position: 'absolute',
          right: -40,
          top: -60,
          width: 220,
          height: 220,
          borderRadius: 999,
          borderWidth: 2,
          borderStyle: 'solid',
          borderColor: 'var(--canvas-line-strong)',
          transform: `scale(${ring})`,
          ...enter(frame, 0),
        }}
      />
    </Safe>
  );
}

export function Reel() {
  return (
    <TimelineProvider timings={timings}>
      <AbsoluteFill>
        <ReelCanvas
          canvas={cfg.canvas as 'paper'}
          pattern="grid"
          cell={90}
          layers={[{ pattern: 'grid', cell: 450, strong: true, opacity: 0.55, cycleSec: 30 }]}
        >
          <TickerTape items={TICKER} y={cfg.tickerY} pxPerSec={70} />
          <Beat id="hook"><Hook /></Beat>
          <Beat id="context"><Context /></Beat>
          <Beat id="price"><Price /></Beat>
          <Beat id="sowhat"><SoWhat /></Beat>
          <Beat id="end"><EndCard at={4} /></Beat>
          <CaptionTrack cues={captions} accentColor={cfg.accent} plate="light" />
          <SafeZoneGuide />
        </ReelCanvas>
        {cfg.master && <Audio src={staticFile(cfg.master)} />}
      </AbsoluteFill>
    </TimelineProvider>
  );
}
