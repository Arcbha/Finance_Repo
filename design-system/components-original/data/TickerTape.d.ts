/**
 * Continuously scrolling ticker tape — the reel's ambient motion floor. Carries
 * only tickers relevant to the story being told (the subject, its group
 * companies, its index, its named peers), never a generic market list.
 *
 * Travel is **right to left** by default (items enter at the right edge and
 * exit left), the direction every financial tape reads in. Speed is set in
 * pixels per second, not a duration, so a 6-symbol tape and a 12-symbol tape
 * move at the same visible pace.
 *
 * Placement is deliberately free: pass `y` to put it wherever the frame wants
 * it. Do not standardise one position across reels — see the prompt notes.
 * Text colour comes from the contrast tiers, so it stays legible on all six
 * canvases without per-reel fixing.
 */
export interface TickerTapeProps {
  /** Tickers relevant to THIS story. `change` is a percentage; sign drives colour. */
  items: Array<{ symbol: string; change: number }>;
  /** Distance from the top of the 1920px frame. Vary it per reel. Default '1180px'. */
  y?: string;
  /** Travel speed in px/sec. 45 slow · 60 default · 90 urgent. Never above 110. */
  pxPerSec?: number;
  /** Contrast tier for the symbol text. Default 'tertiary' (ambient furniture). */
  tier?: 'hero' | 'primary' | 'secondary' | 'tertiary';
  /** 'left' = right-to-left travel (default, standard tape). 'right' reverses it. */
  direction?: 'left' | 'right';
  /** Hairline rule above the tape. Default true. */
  rule?: boolean;
  /** Scrim fade at both edges so items don't pop in. Default true. */
  fade?: boolean;
  /** Gap between items in px. Default 68. */
  gap?: number;
  /**
   * Freeze the tape at a fixed phase (0–1) instead of animating. REQUIRED for
   * still exports and per-frame video capture — CSS animations do not survive
   * a DOM serializer, so an animated tape exports at phase 0 or blank. Drive it
   * from the render clock: `offset={t / loopSeconds}`.
   */
  offset?: number | null;
  style?: React.CSSProperties;
  className?: string;
}
