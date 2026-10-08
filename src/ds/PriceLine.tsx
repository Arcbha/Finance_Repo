import React from 'react';
import { useCurrentFrame } from 'remotion';
import { draw, enter } from './motion';
import { HeroNumber, Label } from './Type';

/* The mandatory price-action beat (guidelines/price-action-beat.md).
   ONE line: the useful long window first, then the reaction continuing on the
   SAME line. Percentages are COMPUTED here from the dated closes you pass in —
   never typed by hand — so the number on screen always equals the data in
   notes.md. If the market hasn't traded on the news, pass traded={false}: the
   continuation is dashed blue and ends in "?".

   Pass only closes that you read off BOTH NSE and Yahoo Finance and recorded
   in notes.md. `demo` stamps a DEMO DATA tag (for templates only). */

export type Close = { date: string; close: number };
export type EventMark = { date: string; label: string };

const pct = (a: number, b: number) => ((b - a) / a) * 100;

export function PriceLine({
  points,
  splitDate,
  traded = true,
  nextSession,
  events = [],
  windowLabel,
  reactionLabel,
  at = 0,
  heroAt,
  drawFrames = 60,
  reactionFrames = 30,
  width = 817,
  height = 520,
  demo = false,
}: {
  points: Close[];
  /** Date of the last close BEFORE the news — the long window ends here. */
  splitDate: string;
  traded?: boolean;
  /** When !traded: e.g. "MON 1 SEP" */
  nextSession?: string;
  events?: EventMark[];
  /** e.g. "YEAR TO DATE" */
  windowLabel: string;
  /** e.g. "SINCE 29 AUG" or "LAST 2 SESSIONS" */
  reactionLabel?: string;
  at?: number;
  /** Frame the hero % lands — put it on the spoken number: v.word('27%'). Defaults to `at`. */
  heroAt?: number;
  drawFrames?: number;
  reactionFrames?: number;
  width?: number;
  height?: number;
  demo?: boolean;
}) {
  const frame = useCurrentFrame();
  const splitIdx = points.findIndex((p) => p.date === splitDate);
  if (splitIdx < 1) throw new Error(`PriceLine: splitDate ${splitDate} not found (or first point)`);
  const first = points[0].close;
  const split = points[splitIdx].close;
  const last = points[points.length - 1].close;
  const windowMove = pct(first, split);
  const reactMove = pct(split, last);
  const hasReaction = traded && splitIdx < points.length - 1;

  // Geometry. When not traded, reserve 12% width for the dashed "?" stub.
  const chartTop = 270;
  const chartH = height - chartTop - 120; // room below for event labels
  const xs = (i: number) => {
    const n = traded ? points.length - 1 : splitIdx + 1; // +1 slot for the stub
    return 10 + (i / n) * (width - 90);
  };
  const lo = Math.min(...points.map((p) => p.close));
  const hi = Math.max(...points.map((p) => p.close));
  const pad = (hi - lo) * 0.12 || 1;
  const ys = (c: number) => chartTop + chartH - ((c - (lo - pad)) / (hi - lo + 2 * pad)) * chartH;
  const path = (from: number, to: number) =>
    points
      .slice(from, to + 1)
      .map((p, i) => `${i === 0 ? 'M' : 'L'}${xs(from + i).toFixed(1)},${ys(p.close).toFixed(1)}`)
      .join(' ');

  const dirColor = (m: number) => (m >= 0 ? 'var(--canvas-pos)' : 'var(--canvas-neg)');
  const pLong = draw(frame, at + 18, drawFrames);
  const reactStart = at + 18 + drawFrames + 6;
  const pReact = draw(frame, reactStart, reactionFrames);

  const longClipW = xs(0) + (xs(splitIdx) - xs(0)) * pLong;
  const reactClipW = xs(splitIdx) + ((traded ? xs(points.length - 1) : xs(splitIdx + 1)) - xs(splitIdx)) * pReact;

  const tipIdxFloat = pLong * splitIdx;
  const tipI = Math.min(splitIdx, Math.floor(tipIdxFloat));
  const tipY =
    tipI >= splitIdx
      ? ys(split)
      : ys(points[tipI].close) + (ys(points[tipI + 1].close) - ys(points[tipI].close)) * (tipIdxFloat - tipI);

  return (
    <div style={{ position: 'relative', width, height }}>
      {/* Hero move + named window */}
      <div style={{ position: 'absolute', left: 0, top: 0, display: 'flex', alignItems: 'flex-end', gap: 28 }}>
        <HeroNumber at={heroAt ?? at} to={windowMove} decimals={Math.abs(windowMove) < 10 ? 1 : 0} suffix="%" signed tier={windowMove >= 0 ? 'pos' : 'neg'} bloom size={190} />
        <Label at={(heroAt ?? at) + 8} tier="secondary" size={30} style={{ paddingBottom: 22 }}>
          {windowLabel}
        </Label>
      </div>
      {demo && (
        <div style={{ position: 'absolute', left: 0, top: height + 10, ...enter(frame, at) }}>
          <Label tier="neg" size={22}>DEMO DATA · NOT FOR PUBLISHING</Label>
        </div>
      )}

      <svg width={width} height={height} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
        <defs>
          <clipPath id="rm-pl-long"><rect x={0} y={0} width={longClipW} height={height} /></clipPath>
          <clipPath id="rm-pl-react"><rect x={0} y={0} width={reactClipW} height={height} /></clipPath>
        </defs>
        {/* baseline rule */}
        <line x1={0} x2={width} y1={chartTop + chartH + 20} y2={chartTop + chartH + 20} stroke="var(--canvas-line-strong)" strokeWidth={1} />
        {/* long window */}
        <path d={path(0, splitIdx)} fill="none" stroke={dirColor(windowMove)} strokeWidth={6} strokeLinejoin="round" strokeLinecap="round" clipPath="url(#rm-pl-long)" />
        {/* reaction on the same line */}
        {hasReaction && (
          <path d={path(splitIdx, points.length - 1)} fill="none" stroke={dirColor(reactMove)} strokeWidth={6} strokeLinejoin="round" strokeLinecap="round" clipPath="url(#rm-pl-react)" />
        )}
        {!traded && (
          <line x1={xs(splitIdx)} y1={ys(split)} x2={xs(splitIdx + 1)} y2={ys(split)} stroke="var(--blue-300)" strokeWidth={5} strokeDasharray="12 12" clipPath="url(#rm-pl-react)" />
        )}
        {/* travelling tip */}
        {pLong > 0 && pLong < 1 && <circle cx={longClipW} cy={tipY} r={10} fill={dirColor(windowMove)} />}
        {/* event markers — enter as the line reaches them */}
        {events.map((ev, k) => {
          const i = points.findIndex((p) => p.date === ev.date);
          if (i < 0) return null;
          const reachF = at + 18 + (i / splitIdx) * drawFrames;
          const e = enter(frame, reachF);
          const above = k % 2 === 0;
          return (
            <g key={ev.date} style={{ opacity: e.opacity as number }}>
              <line x1={xs(i)} x2={xs(i)} y1={ys(points[i].close)} y2={chartTop + chartH + 20 + (above ? 0 : 44)} stroke="var(--canvas-line-strong)" strokeWidth={1.5} strokeDasharray="4 6" />
              <circle cx={xs(i)} cy={ys(points[i].close)} r={11} fill="var(--canvas-text)" />
              <circle cx={xs(i)} cy={ys(points[i].close)} r={5} fill={dirColor(windowMove)} />
            </g>
          );
        })}
      </svg>

      {/* marker labels as HTML (crisper type) */}
      {events.map((ev, k) => {
        const i = points.findIndex((p) => p.date === ev.date);
        if (i < 0) return null;
        const reachF = at + 18 + (i / splitIdx) * drawFrames;
        const above = k % 2 === 0;
        return (
          <div key={`l-${ev.date}`} style={{ position: 'absolute', left: Math.min(xs(i) - 10, width - 260), top: chartTop + chartH + 30 + (above ? 0 : 44), width: 260 }}>
            <Label at={reachF} tier="primary" size={20}>{ev.label}</Label>
          </div>
        );
      })}

      {/* reaction readout / honest unknown */}
      <div style={{ position: 'absolute', right: 0, top: chartTop - 40, textAlign: 'right' }}>
        {hasReaction ? (
          <>
            <HeroNumber at={reactStart + reactionFrames - 6} to={reactMove} decimals={1} suffix="%" signed tier={reactMove >= 0 ? 'pos' : 'neg'} size={64} countFrames={20} />
            {reactionLabel && <Label at={reactStart + reactionFrames} tier="secondary" size={20}>{reactionLabel}</Label>}
          </>
        ) : !traded ? (
          <>
            <div style={{ fontFamily: "'Satoshi', 'Inter', system-ui, sans-serif", fontWeight: 900, fontSize: 96, color: 'var(--blue-300)', ...enter(frame, reactStart + reactionFrames - 4) }}>?</div>
            <Label at={reactStart + reactionFrames} tier="secondary" size={20}>{nextSession ? `FIRST TRADE ${nextSession}` : 'NOT YET TRADED'}</Label>
          </>
        ) : null}
      </div>
    </div>
  );
}
