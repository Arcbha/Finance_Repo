import { Config } from '@remotion/cli/config';

// Each reel folder is the public dir (passed by scripts/remotion.mjs), so
// staticFile('assets/x.png') resolves inside reels/<slug>/.
Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);
