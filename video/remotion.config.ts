import {Config} from '@remotion/cli/config';

// The card hero icons are three.js; headless Chrome needs software GL on this machine (no GPU).
Config.setChromiumOpenGlRenderer('swangle');
