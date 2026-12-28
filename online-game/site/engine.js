// The rules of It's coming. No drawing happens here: the game asks io.ask(question) and waits for an option's id,
// and tells io.fx(name, data) when a die, a coin or a cube should be shown moving.
if (typeof module !== 'undefined') Object.assign(globalThis, require('./data.js'));

class GameOver extends Error {}
const plural = (n, one, many) => `${n} ${n === 1 ? one : (many || one + 's')}`;

function createGame(seed, team, io, mode = 'normal') {
  // ---------- luck
  let r = seed >>> 0;
  const rnd = () => { r = (r + 0x6D2B79F5) >>> 0; let t = r; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const d = n => Math.floor(rnd() * n);
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = d(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };

  const G = {
    month: 1, stage: '', people: team.map((c, i) => ({ id: 'p' + i, cls: c, hp: CLASSES[c].hp, mx: CLASSES[c].hp, low: false, orig: true, alive: true, out: false, weapon: 1, train: null, skip: false, skipNext: false, acted: false, usedSkill: false })),
    S: 0, So: 0, cube: { ...RULES.start }, bag: { ...RULES.bag }, used: { green: 0, red: 0, brown: 0 },
    build: {}, everBuilt: {}, stash: [...RULES.startGuns], grenades: 0,
    noSkill: false, noSkillNext: false, card: null, log: [], it: null, phase: 0, foe: null, result: null, deaths: [], survivorsLost: 0, built: 0, joined: 0,
  };
  let events = shuffle(Object.keys(EVENTS)), eventsUsed = [], supplies = shuffle(SUPPLY.map((_, i) => i)), suppliesUsed = [];

  // ---------- small helpers
  const season = () => SEASONS[Math.floor((G.month - 1) / 3)];
  const nameOf = p => p.train !== null ? 'the trainee' : CLASSES[p.cls].name;
  const Name = p => p.train !== null ? 'The trainee ' + CLASSES[p.cls].name : 'The ' + CLASSES[p.cls].name;
  const alive = () => G.people.filter(p => p.alive);
  const inGroup = (p, g) => p.alive && (g === 'all' || (g === 'out') === p.out);
  const chars = g => G.people.filter(p => inGroup(p, g));
  const surv = g => g === 'all' ? G.S + G.So : g === 'out' ? G.So : G.S;
  const loseSurvivor = g => { if (g === 'out' || (g === 'all' && !G.S)) G.So--; else G.S--; };
  const anyone = g => chars(g).length + surv(g) > 0;
  const has = c => alive().some(p => p.train === null && p.cls === c);
  const done = b => !!(G.build[b] && G.build[b].hits > 0);
  const standing = () => Object.keys(BUILDINGS).filter(done);
  const note = (t, tone) => { G.log.push({ m: G.month, t, tone }); if (G.card) G.card.lines.push({ t, tone }); };
  const fx = (name, data) => io.fx(name, data, G);
  const ask = async (q, opts, extra = {}) => {
    const id = await io.ask({ q, opts, ...extra }, G);
    if (!opts.some(o => o.id === id && !o.off)) throw new Error('bad answer ' + id + ' to ' + q);
    return id;
  };
  const tell = (label = 'Carry on', q = '') => ask(q, [{ id: 'ok', label }]);
  const face = p => ({ cls: p.cls, hp: p.hp, mx: p.mx, train: p.train !== null, low: p.low });

  const spend = (k, n) => { n = Math.min(n, G.cube[k]); G.cube[k] -= n; G.used[k] += n; return n; };
  const take = async (k, n, why) => {
    const got = Math.min(n, G.bag[k]); G.bag[k] -= got; G.cube[k] += got;
    if (got) await fx('cubes', { [k]: got });
    if (why) note(`${why} ${plural(got, CUBE[k].one, CUBE[k].many)}${got < n ? ' (that’s all the bag has left)' : ''}.`, 'good');
    return got;
  };
  const pullBlind = async n => {
    const got = { green: 0, red: 0, brown: 0 };
    while (n--) {
      const total = G.bag.green + G.bag.red + G.bag.brown; if (!total) break;
      let x = d(total); const k = x < G.bag.green ? 'green' : x < G.bag.green + G.bag.red ? 'red' : 'brown';
      G.bag[k]--; got[k]++;
    }
    for (const k in got) G.cube[k] += got[k];
    await fx('cubes', got);
    return got;
  };
  const list = got => { const a = Object.keys(got).filter(k => got[k]).map(k => plural(got[k], CUBE[k].one, CUBE[k].many)); return a.length ? a.join(', ').replace(/, ([^,]*)$/, ' and $1') : 'nothing'; };
  const roll = async (label = 'Roll the die') => { await tell(label); const n = d(6) + 1; if (G.card) G.card.die = n; await fx('die', n); return n; };
  const flip = async n => { await tell(`Flip ${n} coins`); const c = Array.from({ length: n }, () => d(2)); if (G.card) G.card.coins = c; await fx('coins', c); return c; };
  const same = c => c.every(x => x === c[0]);

  // ---------- weapons
  const canUse = (p, w) => p.alive && p.train === null && (w < 5 || p.cls === 'hunter');
  function arm(g) { // hand the best weapons in the stash to whoever in the group gains most
    G.stash.sort((a, b) => b - a);
    for (let again = true; again;) {
      again = false;
      for (let i = 0; i < G.stash.length && !again; i++) {
        const w = G.stash[i], p = chars(g).filter(p => canUse(p, w) && p.weapon < w).sort((a, b) => a.weapon - b.weapon)[0];
        if (p) { G.stash.splice(i, 1); if (p.weapon > 1) G.stash.push(p.weapon); p.weapon = w; G.stash.sort((a, b) => b - a); again = true; }
      }
    }
  }
  function gainWeapon(w, g) { if (w === 6) G.grenades++; else { G.stash.push(w); arm(g); } note(`You have a new ${WEAPON[w].toLowerCase()} (${w} damage)${w >= 5 && !has('hunter') ? '. Only a Hunter can use it' : ''}.`, 'good'); }
  const power = (g, o = {}) => chars(g).filter(p => !(o.noLow && p.low)).reduce((s, p) => s + (o.knives || p.train !== null ? 1 : p.weapon), 0) + surv(g);
  const thrower = (g, o) => !o.knives && G.grenades > 0 && chars(g).find(p => p.train === null && p.cls === 'hunter' && !(o.noLow && p.low));

  // ---------- people getting hurt
  function checkLost() {
    if (!alive().some(p => p.orig)) { G.result = { win: false }; throw new GameOver(); }
  }
  function die(p) {
    p.alive = false; if (p.weapon > 1) G.stash.push(p.weapon); p.weapon = 1;
    G.deaths.push({ cls: p.cls, month: G.month, orig: p.orig, by: G.card ? G.card.title : 'hunger' });
    note(`${Name(p)} is dead.`, 'bad');
  }
  function hurt(id, g) { // returns true if a character died
    if (id === 's') { loseSurvivor(g); G.survivorsLost++; note('A Survivor is killed.', 'bad'); return false; }
    const p = G.people.find(p => p.id === id); p.hp--;
    if (p.hp <= 0) { die(p); return p.train === null; }
    note(`${Name(p)} takes 1 damage.`, 'bad'); return false;
  }
  const targets = (g, filter) => {
    const lastOrig = alive().filter(p => p.orig).length === 1;
    const o = chars(g).filter(p => !filter || filter(p)).map(p => ({ id: p.id, label: CLASSES[p.cls].name, who: face(p), sub: p.hp === 1 ? (p.orig && lastOrig ? 'Would die, and you’d lose' : 'Would die') : plural(p.hp, 'heart') + ' left' }));
    if (surv(g) && !filter) o.push({ id: 's', label: 'A Survivor', who: { cls: 's0', hp: 1, mx: 1 }, sub: `Would die. You have ${surv(g)}` });
    return o;
  };
  async function afterDeaths(n) { checkLost(); while (n-- > 0) await moodsLow(2, 'all', 'A death is hard on everyone.'); }
  async function damage(n, g, o = {}) {
    let deaths = 0;
    for (let i = 0; i < n; i++) {
      const isHurt = p => p.train === null && p.hp < p.mx;
      const opts = targets(g, o.dogs && chars(g).some(isHurt) ? isHurt : null);
      if (!opts.length) break;
      const total = opts.reduce((s, x) => s + (x.id === 's' ? surv(g) : x.who.hp), 0);
      if (n - i >= total && !o.dogs) { note('There is more damage than people can take.', 'bad'); for (const x of opts) for (let k = x.id === 's' ? surv(g) : x.who.hp; k > 0; k--) if (hurt(x.id, g)) deaths++; break; }
      const id = opts.length === 1 ? opts[0].id : await ask(n > 1 ? `${n - i} damage to take. Who takes the next 1?` : 'Who takes the 1 damage?', opts, { kind: 'people' });
      if (hurt(id, g)) deaths++;
      await fx('hurt', id);
    }
    await afterDeaths(deaths);
  }
  const moodable = g => chars(g).filter(p => p.train === null && p.cls !== 'joker' && !p.low);
  async function moodsLow(n, g, why) {
    for (let i = 0; i < n; i++) {
      const el = moodable(g); if (!el.length) return;
      const id = el.length <= n - i ? el[0].id : await ask(`${why ? why + ' ' : ''}Whose mood goes low?`, el.map(p => ({ id: p.id, label: CLASSES[p.cls].name, who: face(p), sub: 'Won’t be able to scavenge' })), { kind: 'people' });
      const p = el.find(p => p.id === id); p.low = true; note(`${Name(p)}’s mood goes low.`, 'bad');
    }
  }

  // ---------- buildings
  function loseBuilding(b, whole) {
    const x = G.build[b];
    if (b === 'defences' && x.hits > 1 && !whole) { x.hits--; note('The Defences hold, but they can only take one more attack.', 'bad'); return; }
    delete G.build[b]; G.used.brown++; note(`The ${BUILDINGS[b].name} ${b === 'lodgings' || b === 'defences' ? 'are' : 'is'} destroyed.`, 'bad');
  }
  const buildingOpts = () => standing().map(b => ({ id: 'b:' + b, label: BUILDINGS[b].name, building: b, sub: b === 'defences' && G.build[b].hits > 1 ? 'Can take 2 attacks' : 'Would be lost' }));
  async function chooseBuilding(q, whole) {
    const o = buildingOpts(); if (!o.length) return false;
    const id = o.length === 1 ? o[0].id : await ask(q, o, { kind: 'buildings' });
    loseBuilding(id.slice(2), whole); await fx('smash', id.slice(2)); return true;
  }
  async function campHit(n, g, o = {}) { // an attack that reaches the camp: people take it, or a building soaks it all up
    if (n <= 0) return;
    if (standing().length) {
      const id = await ask(`${plural(n, 'damage', 'damage')} coming in. Who or what takes it?`, [{ id: 'people', label: 'People take it', sub: `${n} damage, and you choose who` }, ...buildingOpts()], { kind: 'buildings' });
      if (id !== 'people') { loseBuilding(id.slice(2)); await fx('smash', id.slice(2)); return; }
    }
    await damage(n, g, o);
  }
  async function build(p, free) {
    const inProg = Object.keys(G.build).filter(b => !G.build[b].hits), fresh = G.cube.brown ? Object.keys(BUILDINGS).filter(b => !G.build[b]) : [];
    const o = [...inProg.map(b => ({ id: b, label: 'Finish the ' + BUILDINGS[b].name, building: b, sub: BUILDINGS[b].does })), ...fresh.map(b => ({ id: b, label: BUILDINGS[b].name, building: b, sub: BUILDINGS[b].does }))];
    if (!o.length) return false;
    const id = await ask(`What will ${nameOf(p) === 'the trainee' ? 'the trainee' : 'the ' + nameOf(p)} build?${fresh.length ? ' Starting something new costs 1 brick.' : ''}`, [...o, { id: 'cancel', label: 'Never mind', quiet: true }], { kind: 'buildings' });
    if (id === 'cancel') return false;
    if (!G.build[id]) { G.cube.brown--; G.build[id] = { hits: 0, work: 0 }; }
    const x = G.build[id];
    if (++x.work >= RULES.buildActions) { finish(id); note(`${Name(p)} finishes the ${BUILDINGS[id].name}.`, 'good'); await fx('built', id); }
    else note(`${Name(p)} starts the ${BUILDINGS[id].name}. It needs 1 more build action.`);
    return true;
  }
  const finish = b => { G.build[b] = { hits: b === 'defences' ? RULES.defenceHits : 1, work: 0 }; G.everBuilt[b] = true; G.built++; };
  const repairable = () => G.cube.brown ? Object.keys(BUILDINGS).filter(b => !done(b) && G.everBuilt[b]) : [];
  async function repair(p) {
    const o = repairable().map(b => ({ id: b, label: BUILDINGS[b].name, building: b, sub: BUILDINGS[b].does })); if (!o.length) return false;
    const id = await ask('Repair which building, for 1 brick?', [...o, { id: 'cancel', label: 'Never mind', quiet: true }], { kind: 'buildings' });
    if (id === 'cancel') return false;
    if (!G.build[id]) G.cube.brown--; finish(id); note(`${Name(p)} repairs the ${BUILDINGS[id].name}.`, 'good'); await fx('built', id); return true;
  }

  // ---------- fights
  // o.once: one attack only (IT). o.first: they hit first for this much. o.away: scavenging, so no buildings and you may retreat.
  async function fight(n, g, who, o = {}) {
    if (!anyone(g)) return emptyCamp();
    G.foe = { n, max: n, who };
    try {
      if (o.first) { note(`They hit first for ${o.first} damage.`, 'bad'); await campHit(o.first, g, o); if (!anyone(g)) return false; }
      while (n > 0) {
        const p = power(g, o), t = thrower(g, o), gp = t ? p - t.weapon + 6 : 0;
        const pick = await ask(`${plural(n, 'heart')} to take off. You have ${p} attack${o.knives ? ' with knives' : ''}.`, [
          { id: 'attack', label: `Attack for ${p}`, sub: p >= n ? 'You win cleanly' : `${plural(n - p, 'heart')} would be left` },
          ...(t ? [{ id: 'grenade', label: `Throw a grenade: ${gp}`, sub: 'Used up. ' + (gp >= n ? 'You win cleanly' : `${plural(n - gp, 'heart')} would be left`) }] : [])], { kind: 'fight' });
        if (pick === 'grenade') G.grenades--;
        const a = pick === 'grenade' ? gp : p;
        n = Math.max(0, n - a); G.foe.n = n; await fx('attack', a);
        if (!n) { note(`You attack for ${a} and win.`, 'good'); return true; }
        const dmg = o.hit || n;
        note(`You attack for ${a}. ${plural(n, 'heart')} left, so you take ${dmg} damage.`, 'bad');
        if (o.away) await damage(dmg, g, o); else if (o.phaseC) await damage(dmg, g, o); else await campHit(dmg, g, o);
        if (o.once) return false;
        if (!anyone(g)) return false;
        if (o.away && await ask('Attack again, or run for home?', [{ id: 'again', label: 'Attack again' }, { id: 'retreat', label: 'Retreat', sub: 'The trip ends here' }]) === 'retreat') { note('You run for home.'); return false; }
      }
    } finally { G.foe = null; }
  }
  async function emptyCamp() {
    note('Nobody is at camp to stop them.', 'bad');
    if (!await chooseBuilding('Nobody is home, so they wreck a building. Which one?')) note('There is nothing here for them to break.');
    return false;
  }
  async function airStrike(g) {
    const n = await roll('Roll for the Air strike');
    if (n >= 5) {
      const o = Object.keys(CUBE).filter(k => G.cube[k]).map(k => ({ id: k, label: `${Math.min(RULES.airCubes, G.cube[k])} ${CUBE[k].name}`, cube: k, sub: `You have ${G.cube[k]}` }));
      if (!o.length) return note('It hits the empty cube trays.');
      const k = o.length === 1 ? o[0].id : await ask('It hits a cube tray. Which one?', o, { kind: 'cubes' });
      const c = Math.min(RULES.airCubes, G.cube[k]); G.cube[k] -= c; note(`${plural(c, CUBE[k].one, CUBE[k].many)} gone for good.`, 'bad');
    } else if (n >= 3 && standing().length) await chooseBuilding('It hits a building. Which one?');
    else { note(`It hits the camp for ${RULES.airDamage} damage.`, 'bad'); await damage(RULES.airDamage, g); }
  }

  function join(n, out) {
    const room = Math.max(0, RULES.maxSurvivors - G.S - G.So), j = Math.min(n, room);
    if (out) G.So += j; else G.S += j; G.joined += j;
    note(j ? `${plural(j, 'Survivor')} ${j === 1 ? 'joins' : 'join'} you.${j < n ? ' The camp is full, so the rest move on.' : ''}` : 'The camp is full, so they move on.', j ? 'good' : '');
  }

  // ---------- supply cards. Returns false when the trip is over.
  async function supply(g, o = {}) {
    if (!supplies.length) { supplies = shuffle(suppliesUsed); suppliesUsed = []; }
    const i = supplies.pop(); suppliesUsed.push(i); const c = SUPPLY[i], T = SUPPLY_TYPES[c.type];
    const before = G.card;
    G.card = { kind: 'supply', id: c.type, title: c.place, text: T.die, good: T.good, bad: c.text, lines: [], count: o.count };
    try {
      const n = await roll('Roll the die'), w = Math.max(2, n);
      G.card.found = c.type === 'people' ? plural(n, 'person', 'people') : c.type === 'weapon' ? `${WEAPON[w]}, ${w} damage` : c.type === 'brown' ? '1 brick' : plural(n, CUBE[c.type].one, CUBE[c.type].many);
      let ok = true;
      if (o.lucky) G.card.why = 'A lucky break: no flip needed.'; else if (n <= 2) G.card.why = 'A 1 or 2 is yours without a flip.';
      else ok = same(await flip(n === 6 ? 3 : 2));
      G.card.ok = ok;
      if (ok) {
        if (c.type === 'people') join(n, g === 'out');
        else if (c.type === 'weapon') gainWeapon(w, g);
        else await take(c.type, c.type === 'brown' ? 1 : n, 'You take');
        await tell(); return true;
      }
      const b = c.bad; let go = true;
      if (b.steal) note(`They take ${plural(spend('green', b.steal), 'food cube')} and run.`, 'bad');
      if (b.damage) await damage(b.damage, g);
      if (b.mood) await moodsLow(b.mood, g);
      if (b.skip) {
        const el = chars(g).filter(p => p.train === null);
        if (el.length) { const id = el.length === 1 ? el[0].id : await ask('Who misses their next action?', el.map(p => ({ id: p.id, label: CLASSES[p.cls].name, who: face(p) })), { kind: 'people' }); const p = el.find(p => p.id === id); missAction(p); note(`${Name(p)} will miss their next action.`, 'bad'); }
      }
      if (b.fight) go = await fight(b.fight === 'roll' ? n : b.fight, g, b.who, { away: true });
      if (b.alarm && await ask(`Keep the ${WEAPON[w].toLowerCase()}?`, [{ id: 'leave', label: 'Leave it' }, { id: 'keep', label: 'Keep it', sub: `Fight ${b.alarm} machines. You have ${power(g)} attack` }]) === 'keep') { gainWeapon(w, g); go = await fight(b.alarm, g, 'machines', { away: true }); }
      await tell(); return go !== false && anyone(g);
    } finally { G.card = before; }
  }
  const missAction = p => { if (G.stage === 'start') p.skip = true; else p.skipNext = true; };

  // ---------- event cards
  const pickPeople = async (n, g, q, sub) => { // n different people; survivors count one by one
    const picked = [];
    for (let i = 0; i < n; i++) {
      const left = surv(g) - picked.filter(x => x === 's').length;
      const o = targets(g).filter(x => x.id === 's' ? left > 0 : !picked.includes(x.id)).map(x => sub ? { ...x, sub } : x);
      if (!o.length) break;
      picked.push(o.length === 1 ? o[0].id : await ask(`${q} (${i + 1} of ${n})`, o, { kind: 'people' }));
    }
    return picked;
  };
  const hitEach = async (ids, g) => { let k = 0; for (const id of ids) { if (hurt(id, g)) k++; await fx('hurt', id); } await afterDeaths(k); };
  const patrol = g => anyone(g) ? fight(RULES.patrol, g, 'machines', { first: RULES.patrol }) : emptyCamp();
  const DO = {
    patrol, airstrike: airStrike,
    async hunterkiller(g) { if (!await fight(RULES.killerHearts, g, 'machine', { once: true, hit: RULES.killerDamage }) && anyone(g)) note('It leaves.'); },
    async signal(g) { if (same(await flip(2))) note('The machines walk right past.', 'good'); else { note('They find you.', 'bad'); await patrol(g); } },
    dogs: g => fight(RULES.dogs, g, 'dogs', { dogs: true }),
    async voices(g) {
      await moodsLow(2, g);
      if (!surv(g)) return;
      const el = chars(g).filter(p => p.train === null && !(G.stage === 'start' ? p.skip : p.skipNext));
      const id = await ask('A Survivor walks out towards the voice.', [{ id: 'go', label: 'Let them go', sub: 'You lose 1 Survivor' }, ...el.map(p => ({ id: p.id, label: `Send the ${CLASSES[p.cls].name} after them`, who: face(p), sub: 'Misses their next action' }))], { kind: 'people' });
      if (id === 'go') { loseSurvivor(g); G.survivorsLost++; note('The Survivor is gone.', 'bad'); } else { const p = el.find(p => p.id === id); missAction(p); note(`${Name(p)} brings them back.`, 'good'); }
    },
    async sickness(g) {
      if (same(await flip(2))) return note('It passes.', 'good');
      const ids = await pickPeople(2, g, 'Who gets sick?'), sick = [];
      for (const id of ids) {
        const nm = id === 's' ? 'the Survivor' : 'the ' + CLASSES[G.people.find(p => p.id === id).cls].name;
        if (G.cube.red && await ask(`Pay 1 healing cube to protect ${nm}? You have ${G.cube.red}.`, [{ id: 'pay', label: 'Pay 1 healing cube' }, { id: 'no', label: 'Take the damage' }]) === 'pay') { spend('red', 1); note(`1 healing cube keeps ${nm} well.`); } else sick.push(id);
      }
      await hitEach(sick, g);
    },
    async hunger() { const n = G.cube.green - RULES.hungerLeaves; if (n > 0) { spend('green', n); note(`${plural(n, 'food cube')} spoiled.`, 'bad'); } else note('You had almost nothing anyway.'); },
    async scorched() {
      const got = { green: 0, red: 0 };
      for (let i = 0; i < 4; i++) { const t = G.bag.green + G.bag.red + G.bag.brown; if (!t) break; const x = d(t); if (x < G.bag.green) { G.bag.green--; got.green++; } else if (x < G.bag.green + G.bag.red) { G.bag.red--; got.red++; } }
      note(`Gone from the bag for good: ${list(got)}.`, 'bad');
    },
    async poisoned(g) {
      const n = Math.min(4, G.bag.green);
      if (anyone(g) && await ask('What will you do?', [{ id: 'burn', label: `Lose ${n} food from the bag`, sub: `The bag has ${G.bag.green} food left` }, { id: 'save', label: 'Save the crop', sub: 'One person takes 1 damage' }]) === 'save') await damage(1, g);
      else { G.bag.green -= n; note(`${plural(n, 'food cube')} gone from the bag for good.`, 'bad'); }
    },
    async traitor(g) {
      const c = await flip(3), s = c.reduce((a, b) => a + b, 0); // 1 is heads
      if (s === 3) return note('Only a rumour. Nobody is hurt.', 'good');
      if (s) return hitEach(await pickPeople(2, g, 'Who takes 1 damage?'), g);
      const el = chars(g).filter(p => p.train === null), last = alive().filter(p => p.orig).length === 1;
      const o = [...(surv(g) >= 3 ? [{ id: 's', label: 'Lose 3 Survivors', who: { cls: 's0' } }] : []), ...el.map(p => ({ id: p.id, label: CLASSES[p.cls].name, who: face(p), sub: p.orig && last ? 'You’d lose the game' : 'Dies' }))];
      if (!o.length) return note('Nobody is here to betray.');
      const id = o.length === 1 ? o[0].id : await ask('The traitor strikes. Who do you lose?', o, { kind: 'people' });
      if (id === 's') { for (let i = 0; i < 3; i++) loseSurvivor(g); G.survivorsLost += 3; note('3 Survivors are lost.', 'bad'); }
      else { die(el.find(p => p.id === id)); await afterDeaths(1); }
    },
    async thief() { const got = {}; for (const k in CUBE) got[k] = spend(k, 1); note(`Stolen: ${list(got)}.`, 'bad'); },
    async blows(g) {
      await hitEach(chars(g).filter(p => p.low).map(p => p.id), g);
      const i = G.stash.indexOf(2), p = chars(g).find(p => p.weapon === 2);
      if (i >= 0) G.stash.splice(i, 1); else if (p) p.weapon = 1; else return note('There is no handgun here to take.');
      arm(g); note('1 handgun leaves the camp.', 'bad');
    },
    async usthem(g) {
      const n = surv(g); if (!n) return note('You have no Survivors here, so nobody complains.');
      for (let i = 0; i < n; i++) {
        const o = Object.keys(CUBE).filter(k => G.cube[k]).map(k => ({ id: k, label: `Pay 1 ${CUBE[k].name}`, cube: k, sub: `You have ${G.cube[k]}` }));
        const id = o.length ? await ask(`Survivor ${i + 1} of ${n} wants a cube.`, [...o, { id: 'go', label: 'Let them leave' }], { kind: 'cubes' }) : 'go';
        if (id === 'go') { loseSurvivor(g); G.survivorsLost++; note('A Survivor leaves.', 'bad'); } else { spend(id, 1); note(`You pay 1 ${CUBE[id].name}.`); }
      }
    },
    async believer() { if (G.stage === 'start') G.noSkill = true; else G.noSkillNext = true; note(G.stage === 'start' ? 'No free skills this month.' : 'No free skills next month.', 'bad'); },
    async whispers(g) { if (same(await flip(2))) return note('You laugh it off.', 'good'); await moodsLow(1, g); await tell('Draw another event'); await event(g); return 'done'; },
    async clear(g) { for (const p of chars(g)) p.low = false; note('Everyone’s mood is high.', 'good'); },
    async bunker() { note(`You pull ${list(await pullBlind(await roll('Roll the boon die')))}.`, 'good'); },
    async friend() { join(1); },
    async lucky(g) { await tell('Draw a supply card'); if (anyone(g)) await supply(g, { lucky: true }); await event(g); return 'done'; },
    async trader() {
      const T = [['gr', 'Give 1 food, get 1 healing', { green: 1 }, 'red'], ['rg', 'Give 1 healing, get 1 food', { red: 1 }, 'green'], ['gb', 'Give 1 food and 1 healing, get 1 brick', { green: 1, red: 1 }, 'brown']];
      const id = await ask('One trade only.', [...T.map(([id, label, pay, get]) => ({ id, label, off: !G.bag[get] || Object.keys(pay).some(k => G.cube[k] < pay[k]), sub: !G.bag[get] ? 'None left in the bag' : '' })), { id: 'no', label: 'No thanks', quiet: true }]);
      const t = T.find(t => t[0] === id); if (!t) return note('The trader moves on.');
      for (const k in t[2]) spend(k, t[2][k]); await take(t[3], 1, 'You trade for');
    },
    async campask(g) {
      const id = await ask('Will you help them?', [{ id: 'give', label: 'Give 2 food', off: G.cube.green < 2, sub: `You have ${G.cube.green}` }, { id: 'no', label: 'Refuse', sub: 'One mood goes low' }]);
      if (id === 'no') return moodsLow(1, g);
      spend('green', 2);
      if (same(await flip(2))) { join(1); note(`They share what they have: ${list(await pullBlind(await roll('Roll the boon die')))}.`, 'good'); } else note('You never see them again.', 'bad');
    },
    async radio() {
      const n = Math.min(3, events.length), next = events.splice(events.length - n, n).reverse(), order = [];
      if (!n) return note('Only static.');
      while (next.length > 1) { const id = await ask(['Which comes first?', 'Which comes second?'][order.length], next.map(e => ({ id: e, label: EVENTS[e].name, event: e, sub: EVENTS[e].text })), { kind: 'events' }); order.push(id); next.splice(next.indexOf(id), 1); }
      order.push(...next); events.push(...order.slice().reverse()); note(`Coming up: ${order.map(e => EVENTS[e].name).join(', then ')}.`);
    },
    async armoury(g) { gainWeapon(3, g); },
    async strangers(g) {
      const n = await roll();
      if (await ask(`${plural(n, 'person is', 'people are')} at the gate. You have ${power(g)} attack.`, [{ id: 'open', label: 'Open the gate', sub: n <= 2 ? 'They will join you' : `Flip ${n === 6 ? 3 : 2} coins` }, { id: 'shut', label: 'Keep it shut', sub: 'They leave' }]) === 'shut') return note('They leave.');
      if (n <= 2 || same(await flip(n === 6 ? 3 : 2))) join(n); else { note('They all fight you.', 'bad'); await fight(n, g, 'strangers'); }
    },
    async fallen(g) {
      if (!anyone(g)) return note('Nobody is here to go and look.');
      await tell('Draw 2 supply cards'); if (await supply(g, { count: 'Card 1 of 2' })) await supply(g, { count: 'Card 2 of 2' });
      await moodsLow(1, g);
    },
  };
  async function event(g) {
    if (!events.length) { events = shuffle(eventsUsed); eventsUsed = []; }
    const e = events.pop(); eventsUsed.push(e); const c = EVENTS[e];
    G.card = { kind: 'event', id: e, title: c.name, text: c.text, flavour: c.flavour, colour: KIND_COLOUR[c.kind], hearts: c.hearts, each: c.each, lines: [] };
    G.log.push({ m: G.month, t: 'Event: ' + c.name, tone: 'head' });
    await fx('card', e);
    const mine = G.card;
    if (await DO[e](g) !== 'done') { G.card = mine; await tell(); G.card = null; }
  }

  // ---------- what people do at camp
  function skillOff(p) {
    if (p.train !== null) return 'Still training';
    if (G.noSkill) return 'The believer: no free skills this month';
    if (p.usedSkill) return 'Used';
    if (p.cls === 'joker') return alive().some(q => q.low) ? '' : 'Every mood is high';
    if (p.cls === 'farmer') return G.bag.green ? '' : 'No food left in the bag';
    if (p.cls === 'healer') return !G.cube.red ? 'Needs a healing cube' : alive().some(q => q.train === null && q.hp < q.mx) ? '' : 'Nobody is hurt';
    if (p.cls === 'teacher') return G.used[RULES.teacherTakes] ? '' : 'No used food yet';
    if (p.cls === 'builder') return G.stage === 'breather' ? (repairable().length ? '' : G.cube.brown ? 'Nothing to repair' : 'Needs a brick') : canBuild() ? '' : G.cube.brown ? 'Everything is built' : 'Needs a brick';
    return 'none';
  }
  const canBuild = () => Object.keys(G.build).some(b => !G.build[b].hits) || (G.cube.brown > 0 && Object.keys(BUILDINGS).some(b => !G.build[b]));
  const cancel = { id: 'cancel', label: 'Never mind', quiet: true };
  async function skill(p) {
    if (p.cls === 'joker') {
      const el = alive().filter(q => q.low), id = el.length === 1 ? el[0].id : await ask('Who does the Joker cheer up?', [...el.map(q => ({ id: q.id, label: CLASSES[q.cls].name, who: face(q) })), cancel], { kind: 'people' });
      if (id === 'cancel') return; const q = el.find(q => q.id === id); q.low = false; note(`The Joker cheers up the ${CLASSES[q.cls].name}.`, 'good');
    }
    if (p.cls === 'farmer') await take('green', RULES.farmFood, 'The Farmer brings in');
    if (p.cls === 'healer') {
      const el = alive().filter(q => q.train === null && q.hp < q.mx), id = el.length === 1 ? el[0].id : await ask('Who does the Healer heal?', [...el.map(q => ({ id: q.id, label: CLASSES[q.cls].name, who: face(q) })), cancel], { kind: 'people' });
      if (id === 'cancel') return; const q = el.find(q => q.id === id); spend('red', 1); q.hp++; note(`The Healer heals ${q === p ? 'themselves' : 'the ' + CLASSES[q.cls].name}.`, 'good'); await fx('heal', q.id);
    }
    if (p.cls === 'teacher') { const k = RULES.teacherTakes; G.used[k]--; G.cube[k]++; await fx('cubes', { [k]: 1 }); note(`The Teacher takes back 1 ${CUBE[k].one}.`, 'good'); }
    if (p.cls === 'builder' && !(G.stage === 'breather' ? await repair(p) : await build(p, true))) return;
    p.usedSkill = true;
  }
  const restOff = p => !p.low && p.hp >= p.mx ? 'Already rested and healthy' : !p.low && !done('lodgings') && !G.cube.red ? 'Healing needs Lodgings or a healing cube' : '';
  async function rest(p) {
    const wasLow = p.low; let heal = p.hp < p.mx && (done('lodgings') || G.cube.red > 0);
    if (heal && !done('lodgings') && wasLow) { const id = await ask(`Also heal the ${CLASSES[p.cls].name} for 1 healing cube?`, [{ id: 'yes', label: 'Yes, heal 1' }, { id: 'no', label: 'No, just rest' }]); heal = id === 'yes'; }
    p.low = false; if (heal) { if (!done('lodgings')) spend('red', 1); p.hp++; await fx('heal', p.id); }
    note(`${Name(p)} rests${wasLow ? ', and their mood is high' : ''}${heal ? (wasLow ? ' and they heal 1' : ' and heals 1') : ''}.`, 'good'); return true;
  }
  async function weapon(p) {
    const o = [...new Set(G.stash)].filter(w => canUse(p, w) && w !== p.weapon).map(w => ({ id: 'st:' + w, label: `Take the ${WEAPON[w].toLowerCase()}`, sub: `${w} damage, from the camp` }))
      .concat(alive().filter(q => q !== p && q.train === null && q.weapon !== p.weapon && canUse(p, q.weapon) && canUse(q, p.weapon)).map(q => ({ id: q.id, label: `Swap with the ${CLASSES[q.cls].name}`, who: face(q), sub: `Their ${WEAPON[q.weapon].toLowerCase()} does ${q.weapon} damage` })));
    const id = await ask(`Change the ${CLASSES[p.cls].name}’s weapon?`, [...o, cancel], { kind: 'people' });
    if (id.startsWith('st:')) { const w = +id.slice(3); G.stash.splice(G.stash.indexOf(w), 1); if (p.weapon > 1) G.stash.push(p.weapon); p.weapon = w; }
    else if (id !== 'cancel') { const q = G.people.find(q => q.id === id); [p.weapon, q.weapon] = [q.weapon, p.weapon]; }
  }
  const canSwap = p => p.train === null && (G.stash.some(w => canUse(p, w) && w !== p.weapon) || alive().some(q => q !== p && q.train === null && q.weapon !== p.weapon && canUse(p, q.weapon) && canUse(q, p.weapon)));
  const partySize = () => G.So + chars('out').length;
  const outOff = p => p.low ? 'Low mood: can’t scavenge' : p.skip ? 'Misses this action' : '';

  async function perks() { // buildings that work by themselves
    if (done('infirmary')) await take('red', 1, 'The Infirmary gives you');
    const low = alive().filter(p => p.low);
    if (done('common') && low.length) {
      const id = low.length === 1 ? low[0].id : await ask('The Common room lifts one mood. Whose?', low.map(p => ({ id: p.id, label: CLASSES[p.cls].name, who: face(p) })), { kind: 'people' });
      const p = low.find(p => p.id === id); p.low = false; note(`The Common room lifts the ${CLASSES[p.cls].name}’s mood.`, 'good');
    }
  }
  function planOptions() {
    const o = [], st = G.stage;
    for (const p of alive()) {
      if (st === 'choose') { const why = outOff(p) || (!p.out && partySize() >= RULES.maxParty ? `Only ${RULES.maxParty} can go` : ''); o.push({ id: 'out:' + p.id, off: !p.out && !!why, why }); if (p.train === null) o.push({ id: 'weapon:' + p.id, off: !canSwap(p) }); }
      if ((st === 'camp' || st === 'breather') && p.train === null && !p.out && !p.acted) {
        const skip = p.skip ? 'Misses this action' : '';
        o.push({ id: `act:${p.id}:rest`, label: 'Rest', off: !!(skip || restOff(p)), why: skip || restOff(p) });
        if (st === 'camp') { const b = skip || (canBuild() ? '' : G.cube.brown ? 'Everything is built' : 'Needs a brick'), f = skip || (G.bag.green ? '' : 'No food left in the bag'); o.push({ id: `act:${p.id}:build`, label: 'Build', off: !!b, why: b }); if (RULES.farmAction || (io.replaying && io.replaying())) o.push({ id: `act:${p.id}:farm`, label: 'Farm', off: !!f, why: f }); } // games saved before Farm was removed still play back
        else { const b = repairable().length ? '' : G.cube.brown ? 'Nothing to repair' : 'Needs a brick'; o.push({ id: `act:${p.id}:repair`, label: 'Repair', off: !!b, why: b }); }
      }
      if (p.train !== null || p.cls !== 'hunter') { const w = skillOff(p); o.push({ id: 'skill:' + p.id, off: !!w, why: w }); }
    }
    if (st === 'choose') {
      o.push({ id: 's+', off: !G.S || partySize() >= RULES.maxParty }, { id: 's-', off: !G.So });
      const could = G.S + G.So > 0 || alive().some(p => !outOff(p));
      o.push({ id: 'go', off: could && !partySize(), why: could && !partySize() ? 'Someone has to scavenge' : '' });
    } else o.push({ id: 'end' });
    return o;
  }
  async function plan(stage, until) {
    G.stage = stage;
    for (;;) {
      const id = await ask('', planOptions(), { kind: 'plan' });
      if (id === until) return;
      const [what, pid, act] = id.split(':'), p = G.people.find(p => p.id === pid);
      if (what === 'out') p.out = !p.out;
      if (id === 's+') { G.S--; G.So++; } if (id === 's-') { G.S++; G.So--; }
      if (what === 'weapon') await weapon(p);
      if (what === 'skill') await skill(p);
      if (what === 'act') {
        const ok = act === 'rest' ? await rest(p) : act === 'build' ? await build(p) : act === 'repair' ? await repair(p) : await take('green', RULES.farmFood, `${Name(p)} farms`);
        if (ok) p.acted = true;
      }
    }
  }
  const trainNeed = () => Math.max(1, RULES.trainMonths - (has('teacher') ? 1 : 0) - (done('classroom') ? 1 : 0));

  // ---------- one month
  async function month() {
    const se = season(); G.stage = 'start'; G.noSkill = G.noSkillNext; G.noSkillNext = false;
    for (const p of G.people) { p.acted = p.usedSkill = p.out = false; }
    G.log.push({ m: G.month, t: `Month ${G.month}, ${se.name.toLowerCase()}`, tone: 'month' });
    G.card = { kind: 'month', id: se.name.toLowerCase(), title: `Month ${G.month}`, text: '', lines: [], colour: se.colour };
    if (G.month > 1 && G.month === se.from) { for (const k in G.used) { G.bag[k] += G.used[k]; G.used[k] = 0; } note(`${se.name} is here. All the used cubes go back in the bag.`); }
    const mouths = alive().length + G.S + G.So, need = Math.max(0, mouths - (done('food') ? 1 : 0));
    if (G.cube.green >= need) { spend('green', need); note(`${plural(mouths, 'person eats', 'people eat')}: ${plural(need, 'food cube')}${done('food') ? ' (1 saved by the Food store)' : ''}.`); }
    else { note(`You need ${need} food and only have ${G.cube.green}. Everyone goes hungry and loses 1 health, but nobody dies of it.`, 'bad'); spend('green', G.cube.green); for (const p of alive()) if (p.hp > 1) p.hp--; }
    const free = MODES[mode].freeCubes;
    if (free === 'die') note(`The boon die gives you ${list(await pullBlind(await roll('Roll the boon die')))}.`, 'good');
    else note(`Your free cube${free === 1 ? '' : 's'} this month: ${list(await pullBlind(free))}.`, 'good');
    await tell(se.startEvent ? 'Draw an event card' : 'Plan the month');
    if (se.startEvent) await event('all');
    arm('all'); G.card = null; await perks();
    await plan('choose', 'go');
    G.stage = 'out';
    const cards = partySize();
    for (let i = 0; i < cards; i++) { G.card = null; if (!await supply('out', { count: `Card ${i + 1} of ${cards}` })) break; }
    G.card = null;
    await plan('camp', 'end');
    G.stage = 'end';
    if (se.endEvent) await event('camp');
    G.card = null;
    // home again
    G.S += G.So; G.So = 0; for (const p of G.people) { p.out = false; p.skip = p.skipNext; p.skipNext = false; }
    for (const p of alive()) if (p.train !== null && ++p.train >= trainNeed()) { p.train = null; p.mx = p.hp = CLASSES[p.cls].hp; note(`The new ${CLASSES[p.cls].name} finishes training.`, 'good'); }
    for (let i = 0; i < G.people.length; i++) if (!G.people[i].alive && G.S > 0) {
      const c = await ask('A Survivor steps up to fill the empty place. What will they learn?', Object.keys(CLASSES).map(k => ({ id: k, label: CLASSES[k].name, who: { cls: k }, sub: CLASSES[k].skill })), { kind: 'people', title: 'An empty place', note: `Training takes ${plural(trainNeed(), 'month')}. Until then they have 1 health and a knife.` });
      G.S--; G.people[i] = { id: 'p' + i + 'm' + G.month, cls: c, hp: 1, mx: 1, low: false, orig: false, alive: true, out: false, weapon: 1, train: 0, skip: false, skipNext: false, acted: false, usedSkill: false };
      note(`A Survivor starts training as a ${CLASSES[c].name}.`);
    }
    arm('all');
  }

  // ---------- month 12
  async function breather() {
    G.card = null; for (const p of G.people) { p.acted = p.usedSkill = p.skip = false; }
    note('A breather: rest, repair and use your skills.');
    G.noSkill = false; arm('all'); await perks(); await plan('breather', 'end'); G.stage = 'it';
  }
  const lossAnd = async (first, n = 2) => { // phase A: one named building, or two others
    if (done(first)) { loseBuilding(first, true); await fx('smash', first); return; }
    note(`You have no ${BUILDINGS[first].name} for it to take, so it takes ${n} others.`, 'bad');
    let missing = 0; for (let i = 0; i < n; i++) if (!await chooseBuilding(`Which building do you lose? (${i + 1} of ${n})`, true)) missing++;
    if (missing) { note(`You can’t give up ${missing === n ? 'any' : 'enough'} buildings, so take ${missing * RULES.missingBuildingDamage} damage.`, 'bad'); await damage(missing * RULES.missingBuildingDamage, 'all'); }
  };
  const PHASES = {
    titan: [
      async T => fight(T.a.fight, 'all', 'machines', { once: true }),
      async T => { for (let i = 0; i < T.b.strikes; i++) await airStrike('all'); },
      async T => {
        let h = T.c.hearts;
        for (let i = 0; h > 0; i++) {
          const k = Math.min(i, 2), hit = T.c.hits[k], give = T.c.give[k]; G.foe = { n: h, max: T.c.hearts, who: 'Titan' };
          if (standing().length >= give && await ask(`The Titan swings for ${hit}.`, [{ id: 'take', label: `Take ${hit} damage` }, { id: 'give', label: `Give up ${plural(give, 'building')}`, sub: `You have ${standing().length}` }]) === 'give') { for (let j = 0; j < give; j++) await chooseBuilding(`Which building? (${j + 1} of ${give})`, true); }
          else { note(`The Titan hits for ${hit}.`, 'bad'); await damage(hit, 'all'); }
          const p = power('all'), t = thrower('all', {}), gp = t ? p - t.weapon + 6 : 0;
          const a = t && await ask(`${h} hearts left. Hit back.`, [{ id: 'attack', label: `Attack for ${p}` }, { id: 'grenade', label: `Throw a grenade: ${gp}`, sub: 'Used up' }], { kind: 'fight' }) === 'grenade' ? (G.grenades--, gp) : (t || await tell(`Attack for ${p}`, `${h} hearts left. Hit back.`), p);
          h = Math.max(0, h - a); G.foe.n = h; await fx('attack', a); note(`You hit back for ${a}. ${h ? h + ' hearts left.' : 'The Titan falls.'}`, h ? '' : 'good');
        }
        G.foe = null;
      }],
    grey: [
      async () => { const got = {}; for (const k in CUBE) got[k] = spend(k, Math.ceil(G.cube[k] / 2)); note(`It eats ${list(got)}.`, 'bad'); },
      async T => campHit(T.b.damage, 'all'),
      async T => { const have = G.cube.green + G.cube.red + G.cube.brown, k = Math.min(T.c.damage, have); await tell(`Throw in ${plural(k, 'cube')}`, `26 damage is coming, and you have ${plural(have, 'cube')}.`); let n = k; for (const c of ['green', 'brown', 'red']) n -= spend(c, n); note(`${plural(k, 'cube')} thrown in. ${T.c.damage - k} damage gets through.`, 'bad'); await damage(T.c.damage - k, 'all'); }],
    plague: [
      async T => note(`It takes ${plural(spend('red', T.a.red), 'healing cube')}.`, 'bad'),
      async T => { const mx = Math.min(T.b.damage, G.cube.red); const k = mx ? +await ask(`${T.b.damage} damage. How many healing cubes will you pay? You have ${G.cube.red}.`, Array.from({ length: mx + 1 }, (_, i) => ({ id: '' + i, label: i ? `Pay ${i}` : 'Pay none', sub: `${plural(T.b.damage - i, 'damage', 'damage')} left` }))) : 0; spend('red', k); await damage(T.b.damage - k, 'all'); },
      async T => {
        const safe = [];
        while (G.cube.red) {
          const o = targets('all').filter(x => x.id === 's' ? safe.filter(y => y === 's').length < surv('all') : !safe.includes(x.id)); if (!o.length) break;
          const id = await ask(`Everyone takes ${T.c.each} damage. Who will you protect? ${plural(G.cube.red, 'healing cube')} left.`, [...o.map(x => ({ ...x, sub: x.who.hp > T.c.each ? 'Would survive' : 'Dies without a cube' })), { id: 'stop', label: 'Protect nobody else', quiet: true }], { kind: 'people' });
          if (id === 'stop') break; spend('red', 1); safe.push(id);
        }
        const lost = surv('all') - safe.filter(x => x === 's').length; for (let i = 0; i < lost; i++) hurt('s', 'all');
        for (const p of alive()) if (!safe.includes(p.id)) for (let k = 0; k < T.c.each && p.alive; k++) hurt(p.id, 'all');
        checkLost();
      }],
    voice: [
      async T => { const n = Math.min(T.a.survivors, G.S); G.S -= n; G.survivorsLost += n; note(n ? `${plural(n, 'Survivor')} ${n === 1 ? 'walks' : 'walk'} out.` : 'You have no Survivors for it to call.', n ? 'bad' : ''); },
      async T => { if (await ask('The signal gets inside everyone’s heads.', [{ id: 'mood', label: 'Every mood goes low', sub: 'Low moods can’t fight the tower' }, { id: 'damage', label: `Take ${T.b.damage} damage` }]) === 'mood') { for (const p of alive()) if (p.train === null && p.cls !== 'joker') p.low = true; note('Every mood goes low.', 'bad'); } else await damage(T.b.damage, 'all'); },
      async T => fight(T.c.hearts, 'all', 'tower', { once: true, noLow: true, phaseC: true })],
    copies: [
      async () => {},
      async T => fight(T.b.fight, 'all', 'copies', { once: true, first: T.b.fight }),
      async () => { const n = power('all'); await tell('Face yourselves', `Your copies carry the same weapons as you: ${n} damage in all.`); note(`The copies hit for ${n}.`, 'bad'); await damage(n, 'all'); note('Whoever is left beats the copies.', 'good'); }],
    dark: [
      async () => {},
      async T => fight(T.b.fight, 'all', 'machines', { once: true, knives: true }),
      async T => { await airStrike('all'); await fight(T.c.fight, 'all', 'machines', { once: true, phaseC: true }); }],
  };
  async function finale() {
    G.month = 12; G.stage = 'it';
    G.log.push({ m: 12, t: 'Month 12. It’s here.', tone: 'month' });
    G.card = { kind: 'month', id: 'twelve', title: 'Month 12', text: 'It’s here.', lines: [] }; await tell('Turn over the IT card');
    const key = Object.keys(ITS)[d(6)], T = ITS[key]; G.it = key; await fx('it', key);
    for (let i = 0; i < 3; i++) {
      G.phase = i; G.card = { kind: 'it', id: key, title: T.name, phases: T.text, phase: i, colour: T.colour, lines: [] };
      const card = G.card; G.log.push({ m: 12, t: `${T.name}, phase ${'ABC'[i]}`, tone: 'head' });
      await tell(`Face phase ${'ABC'[i]}`);
      if (!i) await lossAnd(T.takes);
      await PHASES[key][i](T); checkLost(); G.card = card;
      note(i < 2 ? `You’re through phase ${'ABC'[i]}.` : 'It’s over. You survived.', 'good'); await tell(i < 2 ? 'Take a breather' : 'See how it ends');
      if (i < 2) await breather();
    }
    G.result = { win: true };
  }
  async function run() {
    try { arm('all'); for (G.month = 1; G.month <= 11; G.month++) await month(); await finale(); }
    catch (e) { if (!(e instanceof GameOver)) throw e; }
    G.stage = 'over'; G.result.month = Math.min(G.month, 12); G.result.by = G.card && G.card.title; G.card = null; return G.result;
  }
  return { G, run, season, power, done, standing, trainNeed, mouths: () => Math.max(0, alive().length + G.S + G.So - (done('food') ? 1 : 0)) };
}
if (typeof module !== 'undefined') module.exports = { createGame };
