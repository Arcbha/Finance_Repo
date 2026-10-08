import React, { createContext, useContext } from 'react';
import { Sequence, useVideoConfig } from 'remotion';

/* The VO is the clock. scripts/vo.mjs writes reels/<slug>/timings.json from the
   ElevenLabs word timestamps; every Beat and every in-beat cue reads from it.
   Never hand-type a beat duration — if the script changes, re-run `npm run vo`
   and the animation re-times itself (kills E-005 by construction). */

export type Word = { text: string; start: number; end: number; clause: number };
export type Clause = { index: number; beat: string; text: string; start: number; end: number };
export type BeatT = { id: string; start: number; end: number };
export type Timings = {
  source: string; // 'elevenlabs' | 'estimate'
  scriptHash: string;
  voiceOffset: number;
  voiceEnd: number;
  duration: number;
  beats: BeatT[];
  clauses: Clause[];
  words: Word[];
};

const TimingsCtx = createContext<Timings | null>(null);
const BeatCtx = createContext<{ id: string; fromFrame: number } | null>(null);

export function TimelineProvider({ timings, children }: { timings: Timings; children: React.ReactNode }) {
  return <TimingsCtx.Provider value={timings}>{children}</TimingsCtx.Provider>;
}

export function useTimings(): Timings {
  const t = useContext(TimingsCtx);
  if (!t) throw new Error('Wrap the reel in <TimelineProvider timings={timings}>');
  return t;
}

/** Frame range of a beat on the reel timeline. */
export function useBeatRange(id: string) {
  const t = useTimings();
  const { fps } = useVideoConfig();
  const b = t.beats.find((x) => x.id === id);
  if (!b) throw new Error(`Beat "${id}" not in timings.json — beats: ${t.beats.map((x) => x.id).join(', ')}`);
  const from = Math.round(b.start * fps);
  const to = Math.round(b.end * fps);
  return { from, durationInFrames: Math.max(1, to - from), start: b.start, end: b.end };
}

/** A beat = a Sequence whose length is exactly the measured VO span of that beat. */
export function Beat({ id, children }: { id: string; children: React.ReactNode }) {
  const r = useBeatRange(id);
  return (
    <Sequence from={r.from} durationInFrames={r.durationInFrames} name={`beat:${id}`} layout="none">
      <BeatCtx.Provider value={{ id, fromFrame: r.from }}>{children}</BeatCtx.Provider>
    </Sequence>
  );
}

/**
 * Voice cues inside the current Beat, as LOCAL frames (what useCurrentFrame()
 * returns inside the beat). Use these to land motion on the spoken word.
 *   const v = useVoice();
 *   const f = v.word('₹3,600');     // frame the word starts
 *   const c = v.clause(1);          // 2nd clause of this beat starts
 *   const end = v.clauseEnd(1);     // …and ends
 */
export function useVoice() {
  const t = useTimings();
  const beat = useContext(BeatCtx);
  const { fps } = useVideoConfig();
  if (!beat) throw new Error('useVoice() must be used inside <Beat>');
  const clauses = t.clauses.filter((c) => c.beat === beat.id);
  const toLocal = (s: number) => Math.round(s * fps) - beat.fromFrame;
  const norm = (s: string) => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
  return {
    clauses,
    clause: (i: number) => toLocal((clauses[i] ?? clauses[clauses.length - 1]).start),
    clauseEnd: (i: number) => toLocal((clauses[i] ?? clauses[clauses.length - 1]).end),
    word: (needle: string, occurrence = 0) => {
      const words = t.words.filter((w) => clauses.some((c) => c.index === w.clause));
      const hits = words.filter((w) => norm(w.text).includes(norm(needle)));
      const w = hits[occurrence] ?? hits[0];
      if (!w) {
        console.warn(`useVoice().word("${needle}") not found in beat ${beat.id}`);
        return 0;
      }
      return toLocal(w.start);
    },
    /** Local frame where the voice for this beat finishes. */
    voiceEnd: () => toLocal(clauses.length ? clauses[clauses.length - 1].end : 0),
  };
}
