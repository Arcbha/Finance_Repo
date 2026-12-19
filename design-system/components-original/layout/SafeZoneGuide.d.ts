/**
 * Dashed safe-area overlay for a 1080x1920 Reels/Stories canvas — marks the
 * margins that clear Instagram's own chrome (top account bar, bottom
 * caption + username + audio credit, right-side like/comment/share/audio
 * rail) so headlines, stats and CTAs never sit underneath it. Drop it inside
 * a `.reel-frame` (or any 1080x1920 `position:relative` container) while
 * composing, then remove it or set both props false before export.
 */
export interface SafeZoneGuideProps {
  /** Show the TOP/BOTTOM/LEFT/RIGHT pixel-margin labels. Default true. */
  annotate?: boolean;
  /** Show faint ghost bands for the Reels chrome the margins protect against. Default true. */
  chrome?: boolean;
  /**
   * The CSS transform scale the 1080x1920 canvas is displayed at (e.g. 0.15625
   * for a scaled-to-fit preview). Line weights, label sizes and label offsets
   * are divided by it so they stay legible at any preview size. Default 1.
   */
  scale?: number;
}
