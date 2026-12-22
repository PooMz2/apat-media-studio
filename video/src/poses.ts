// The v3 pose list. A new pose is added here (and in tools/build_action.py), so Speaker.tsx, which holds the locked
// motion timing, does not change when a pose is added.
export const POSES = ['explain', 'explainL', 'point', 'think', 'thumbs', 'surprise', 'cheer', 'hips', 'wave', 'realize'] as const;
export type Action = (typeof POSES)[number];
