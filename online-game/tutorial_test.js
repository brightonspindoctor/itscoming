// Checks that the tutorial still plays the way its words say. Add "find" to look for seeds that do.
const { createGame } = require('./site/engine.js'), { TUTORIAL: T } = require('./site/tutorial.js');
const steps = T.steps.filter(s => !s.next), low = g => g.people.filter(p => p.low).map(p => p.id).join();
const at = say => { const i = steps.findIndex(s => s.say.startsWith(say)); if (i < 0) throw Error('no step starts with: ' + say); return i; };
const CHECK = { // what has to be true when a step comes up
  [at('This one hurts')]: g => g.card?.id === 'voices',
  [at('Now flip')]: g => g.card?.id === 'green' && g.card.die > 2 && g.card.die < 6,
  [at('Both coins')]: g => g.card?.ok && g.card.coins?.length === 2,
  [at('Then flip')]: g => g.card?.die > 2 && g.card.die < 6,
  [at('The coins are different')]: g => g.foe?.who === 'machines' && g.foe.n > 1 && g.foe.n <= 4,
  [at('We beat them all')]: g => g.people.every(p => p.hp === p.mx),
  [at('Everyone at camp')]: g => g.cube.brown === 1 && low(g) === 'p2,p3',
  [at('The Farmer hasn')]: (g, game) => game.done('lodgings') && low(g) === 'p2,p3',
  [at('That’s all nine')]: g => low(g) === 'p3' && g.people.every(p => p.alive),
};
async function play(seed) {
  let i = 0, why = '';
  const stop = m => { why = m; throw stop; };
  const game = createGame(seed, T.team, { fx: async () => {}, ask: async (r, g) => {
    if (g.month > 1) stop(i === steps.length ? '' : `step ${i + 1}: the month ended early`);
    const s = steps[i]; if (!s) stop('the month has more steps than the tutorial');
    for (const id of s.allow) if (!r.opts.some(o => o.id === id && !o.off)) stop(`step ${i + 1}: can’t choose ${id}`);
    if (CHECK[i] && !CHECK[i](g, game)) stop(`step ${i + 1}: the game doesn’t match “${s.say.slice(0, 40)}…”`);
    i++; return s.allow[0];
  } });
  try { await game.run(); } catch (e) { if (e !== stop) throw e; }
  return { why, game };
}
(async () => {
  if (process.argv[2] === 'find') { for (let s = 1, n = 0; s < 6e5 && n < 8; s++) { const { why, game } = await play(s); if (!why) { n++; console.log(s, game.G.log.filter(l => l.m === 1).map(l => l.t).slice(1).join(' ')); } } return; }
  const { why } = await play(T.seed);
  console.log(why ? 'Tutorial is broken at ' + why : `Tutorial is fine: ${steps.length} taps and ${T.steps.length - steps.length} pauses`); process.exitCode = why ? 1 : 0;
})();
