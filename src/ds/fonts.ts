import { continueRender, delayRender, staticFile } from 'remotion';

/* Self-hosted Satoshi + Inter. The scripts (studio / render) sync the font files
   into reels/<slug>/_ds/fonts/ because each reel folder is Remotion's public dir.
   delayRender() makes the renderer wait until the fonts are really loaded, so no
   frame is ever captured in a fallback font (the old E-002 symptom). */

const FACES: { family: string; file: string; weight: string }[] = [
  { family: 'Satoshi', file: 'Satoshi-400.woff2', weight: '400' },
  { family: 'Satoshi', file: 'Satoshi-500.woff2', weight: '500' },
  { family: 'Satoshi', file: 'Satoshi-700.woff2', weight: '700' },
  { family: 'Satoshi', file: 'Satoshi-900.woff2', weight: '900' },
  { family: 'Inter', file: 'Inter-Variable.woff2', weight: '100 900' },
];

let started = false;

export function loadBrandFonts() {
  if (started || typeof document === 'undefined') return;
  started = true;
  const handle = delayRender('Loading Satoshi + Inter');
  Promise.all(
    FACES.map((f) => {
      const face = new FontFace(f.family, `url('${staticFile(`_ds/fonts/${f.file}`)}') format('woff2')`, {
        weight: f.weight,
        style: 'normal',
      });
      return face.load().then((loaded) => {
        document.fonts.add(loaded);
      });
    }),
  )
    .then(() => continueRender(handle))
    .catch((err) => {
      console.error('Font load failed — run the studio/render script so fonts are synced', err);
      continueRender(handle);
    });
}

/* Literal stacks — always end in a literal so nothing depends on a var resolving. */
export const DISPLAY = "'Satoshi', 'Inter', system-ui, sans-serif";
export const LABEL = "'Satoshi', 'Inter', system-ui, sans-serif";
export const BODY = "'Inter', system-ui, sans-serif";
