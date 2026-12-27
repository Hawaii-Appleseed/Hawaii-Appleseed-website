// The row of houses and what stands in their yards, for the painting (main.js) and the model to turn by hand (turn.js)
import * as P from '../c/parts.js';
const TRIM = '#efe9db';
// wall, roof, door of each house, left to right: colors real plantation houses are painted (the ʻEwa villages paint study, colormatters.com, Historical Colors of Ewa, and photos of ʻEwa and Lānaʻi City), no pastels
const PAINT = [['#e6e2d6', '#776e62', '#5b4335'], ['#b5b5af', '#6f675c', '#4e3a2d'], ['#e8d9ac', '#857e73', '#ffffff'], ['#4d7090', '#c9c6bc', '#ffffff'], ['#e6e2d6', '#8c3b2b', '#4e3a2d']];
const FORM = [[-28.8, 8.2, 'gable', 1], [-14.4, 9.4, 'hip', -1], [0, 8.2, 'gable', 1], [14.4, 9.4, 'hip', 1], [28.6, 8.2, 'gable', 1]];
const FADED = { wall: '#dccfa8', trim: '#e3dccb', skirt: '#dccfa8', dc: '#e6e3da' };
export const house = (k, i, worn = 0) => { const [x, w, form, side] = FORM[i], [wall, roof, dc] = PAINT[i]; k.at(x, 0, 0, k => P.house(k, { w, form, side, wall, roof, dc, trim: TRIM, skirt: wall, ...(worn && { ...FADED, gone: worn > 1 ? [[6, 7, 15], [9]] : undefined }) })); };
export const houses = (k, worn) => { for (const i of [1, 2, 3, 4, 0]) house(k, i, i === 2 ? worn : 0); };
export const yard = (k, q) => { if (q.solo) P.hedge(k, -12, -9.2, 9.6, .95, 0, '#e79c90'); else P.yardHedge(k, -20.6, -8.75, -10, 9.6, -16.6, -12.2, .95, 0, '#e79c90'); if (!q.solo) P.yardWall(k, 8.75, 20.6, -10, 9.9, 12.6, 15.9); if (q.fence) P.yardFence(k.fine ? k : k.ghost, ...q.fence, q.worn > 1 ? [[-4.56, -4.24], [5.12, 5.7]] : []); /* painted afterwards (yard.py); here only its shadow */ for (const x of q.solo ? [-10.2] : [-18.8, -10.2, 10.2, 18.6]) P.ti(k, x, 6.6, 1.7, x > 0 ? '#b8456a' : '#4d9a63'); P.hedge(k, -4.6, -.6, 6.6, .7, 0, '#fff6e4'); P.hedge(k, 1.6, 4.5, 6.6, .7, 0, '#fff6e4'); };
