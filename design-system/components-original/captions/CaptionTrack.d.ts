/**
 * MANDATORY on every reel. Burned-in caption layer: takes the cue list and
 * renders the caption for the current time. Mount it as the last child of the
 * reel root — like `ReelCanvas`, this is a component you *mount*, not a rule
 * you remember, so its absence is visible rather than silent.
 *
 * With no cues (or `missing`) it renders a loud NO CAPTION TRACK marker
 * instead of nothing, so a reel can never quietly ship uncaptioned.
 *
 * **All styling is inlined as literals** — Inter 800 / 58px / 1.12, centred,
 * 820px max width, 470px baseline. No classes, no `var()`, no token
 * indirection, because the export path strips external stylesheet rules and
 * unresolved custom properties (E-011). Pass this reel's accent as
 * `accentColor`; wrap an emphasised word in *asterisks* in the cue text.
 */
export interface CaptionTrackProps {
  /** Cue list. `in`/`out` in seconds; `text` may mark one emphasis with *asterisks*. */
  cues: Array<{ in: number; out: number; text: string }>;
  /** Current playhead in seconds. */
  t?: number;
  /** Plate behind the text. 'none' (text-shadow only) unless contrast fails. */
  plate?: 'none' | 'dark' | 'light';
  /** Override the 470px baseline. Only when the platform chrome demands it. */
  baseline?: string;
  /** This reel's accent, as a literal hex — never a var(). Default '#2f5cff'. */
  accentColor?: string;
  /** Force the absence marker — for wiring a reel before cues are written. */
  missing?: boolean;
  style?: React.CSSProperties;
  className?: string;
}
