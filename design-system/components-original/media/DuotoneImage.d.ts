/**
 * Editorial-register duotone photograph — the only sanctioned way to place a
 * user-supplied image in a reel. Maps the image onto the brand's ink/paper
 * two-colour ramp (grayscale → screen over ink, paper multiply on top) with
 * optional print grain. Fills its container; give the wrapper a size.
 */
export interface DuotoneImageProps {
  /** Image URL — usually a file the user supplied for this reel. */
  src: string;
  alt?: string;
  /** Dark end of the ramp. Default `var(--ink)`. */
  shadow?: string;
  /** Light end of the ramp. Default `var(--paper-mid)`. */
  highlight?: string;
  /** Grayscale contrast boost before the ramp. Default 1.9. */
  contrast?: number;
  /** Brightness lift before the ramp. Default 1.06. */
  brightness?: number;
  /** Overlay the print-grain texture. Default true. */
  grain?: boolean;
  /** Corner radius. Default '0px' — full-bleed editorial crops are square. */
  radius?: string;
  style?: React.CSSProperties;
  className?: string;
}
