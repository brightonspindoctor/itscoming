// Checks that the tutorial still plays the way its words say. Add "find" to look for seeds that do.
const { createGame } = require('./site/engine.js'), { TUTORIAL: T } = require('./site/tutorial.js');
async function play(seed) {
  let i = 0, why = '', G;
  const stop = m => { why = m; throw stop; };
  const need = (ok, m) => ok || stop(`step ${i + 1}: ${m}`);
  const game = createGame(seed, T.team, { fx: async () => {}, ask: async (r, g) => {
    G = g; const c = g.card;
    if (g.month > 1) { need(i === T.steps.length, 'the month ended early'); stop(''); }
    const s = T.steps[i]; need(s, 'the month has more steps than the tutorial');
    for (const id of s.allow) need(r.opts.some(o => o.id === id && !o.off), `can’t choose ${id}`);
    if (i === 2) need(c?.id === 'dogs' && game.power('all') === 6, 'should be the wild dogs, with 6 attack');
    if (i === 9) need(c?.id === 'green' && c.die === 5 && c.coins?.length === 2 && c.ok, 'first card should be food, won on 2 coins');
    if (i === 11) need(c?.id === 'red' && c.die === 5, 'second card should be 5 healing');
    if (i === 12) need(c?.ok === false && r.kind === 'people', 'second card should end in 1 damage');
    if (i === 14) need(g.cube.brown === 1 && g.cube.red, 'should have 1 brick and some healing');
    if (i === 20) need(game.done('lodgings') && !g.cube.brown, 'Lodgings should be built, with no bricks left');
    i++; return s.allow[0];
  } });
  try { await game.run(); } catch (e) { if (e !== stop) throw e; }
  return { why, G };
}
(async () => {
  if (process.argv[2] === 'find') { for (let s = 1, n = 0; s < 4e5 && n < 8; s++) if (!(await play(s)).why) { n++; console.log(s); } return; }
  const { why } = await play(T.seed);
  console.log(why ? 'Tutorial is broken at ' + why : `Tutorial is fine: ${T.steps.length} steps`); process.exitCode = why ? 1 : 0;
})();
