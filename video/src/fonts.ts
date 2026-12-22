// Loads Kanit from public/fonts (downloaded once from Google Fonts) so renders never depend on the network.
import {continueRender, delayRender, staticFile} from 'remotion';
import {theme} from './theme';

const ranges = {
  thai: 'U+02D7, U+0303, U+0331, U+0E01-0E5B, U+200C-200D, U+25CC',
  latin:
    'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD',
};
const weights = ['400', '500', '600', '700', '800'];

let started = false;
export const loadFonts = () => {
  if (started || typeof document === 'undefined') return;
  started = true;
  const handle = delayRender('Loading Kanit');
  const faces = weights.flatMap((w) =>
    (Object.keys(ranges) as (keyof typeof ranges)[]).map(
      (subset) =>
        new FontFace(theme.font.family, `url(${staticFile(`fonts/kanit-${w}-${subset}.woff2`)}) format('woff2')`, {
          weight: w,
          unicodeRange: ranges[subset],
        }),
    ),
  );
  Promise.all(faces.map((f) => f.load()))
    .then((loaded) => {
      loaded.forEach((f) => document.fonts.add(f));
      continueRender(handle);
    })
    .catch((err) => {
      console.error('Kanit failed to load', err);
      continueRender(handle);
    });
};
