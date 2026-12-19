/**
 * The background layer every reel scene sits on. Composes a professional
 * canvas colour, a subtle geometric structure, a centre vignette and print
 * grain — the three layers the brand requires instead of a flat fill. Sets
 * `data-canvas` on its root, so descendants can read `--canvas-text`,
 * `--canvas-accent`, `--canvas-pos` / `--canvas-neg` and stay legible on any
 * theme. Fills its parent; give the parent the 1080×1920 frame size.
 */
export interface ReelCanvasProps {
  /** Colour theme. Default 'ink'. */
  canvas?: 'white' | 'paper' | 'grey' | 'black' | 'ink' | 'navy';
  /** Background geometry. 'none' only for a full-bleed photo scene. Default 'grid'. */
  pattern?: 'grid' | 'grid-fine' | 'dot' | 'iso' | 'rings' | 'column' | 'hatch' | 'none';
  /** Fade the structure layer (0–1). Drop to ~0.5 behind dense charts. Default 1. */
  patternOpacity?: number;
  /** Override the pattern's repeat size, e.g. '96px'. Ignored by iso/rings/hatch. */
  cell?: string;
  /** Centre vignette. Default true; false when a scene is edge-anchored. */
  vignette?: boolean;
  /** Print grain overlay. Default true. */
  grain?: boolean;
  children?: React.ReactNode;
  style?: React.CSSProperties;
  className?: string;
}
