// Everything you see and tap. The rules are in engine.js, the numbers and words in data.js.
{
const $ = s => document.querySelector(s), KEY = 'itscoming.save', CALM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const wait = ms => new Promise(r => setTimeout(r, CALM ? 0 : ms));
const face = c => `background-image:url(img/${/^s\d/.test(c) ? 'c_survivor' : 'c_' + c}.jpg)`;
const HEART = f => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 7c-5-8-15-1-8 7l8 8 8-8c7-8-3-15-8-7Z" fill="${f ? '#d0342a' : '#dcc7b0'}"/></svg>`;
const hearts = (hp, mx) => `<span class="hearts" role="img" aria-label="${hp} of ${mx} health">${Array.from({ length: mx }, (_, i) => HEART(i < hp)).join('')}</span>`;
const cubeImg = (k, c = '') => `<img class="${c}" src="img/${k}.png" alt="${CUBE[k].name}">`;

let game = null, save = null, pending = null, replay = 0, lastCard = null, rollingNow = null, bump = {}, built = '', tut = null, mode = 'normal', party = ['hunter', 'teacher', 'farmer', 'builder'];

// ---------- saving. A game is its seed, its team and every choice made, played back on load.
const read = () => { try { const s = window.claude?.hot?.data?.save || JSON.parse(localStorage.getItem(KEY)); return s && s.v === VERSION && Array.isArray(s.log) ? s : null; } catch { return null; } };
const store = () => { if (tut) return; try { save ? localStorage.setItem(KEY, JSON.stringify(save)) : localStorage.removeItem(KEY); } catch {} };
window.claude?.hot?.snapshot?.(() => ({ save: tut ? null : save }));

const io = {
  replaying: () => replay < save.log.length,
  ask(req) {
    if (replay < save.log.length) return Promise.resolve(save.log[replay++]);
    if (tut) {
      if (game.G.month > 1) { extra('taught'); return new Promise(() => {}); }
    }
    return new Promise(res => { pending = { req, res, all: req.opts }; if (tut) teach(); else draw(); });
  },
  async fx(name, data) {
    if (replay < save.log.length) return;
    if (name === 'die' || name === 'coins') {
      rollingNow = name; draw();
      if (!CALM) await (name === 'die' ? rollDie() : flipCoins(data));
      rollingNow = null; draw(); await wait(name === 'die' ? 350 : 500);
    } else if (name === 'cubes') { bump = data; draw(); await wait(450); bump = {}; }
    else if (name === 'smash' || name === 'hurt') { draw(); const s = $('#sheet'); s.classList.remove('shake'); void s.offsetWidth; s.classList.add('shake'); await wait(350); }
    else if (name === 'attack' || name === 'built' || name === 'heal') { draw(); await wait(300); }
    else draw();
  },
};

// ---------- the die and the coins. Each is a strip of clay frames made by gen_luck.py, moved along as it plays.
const DIE_FRAMES = 15, COIN_FRAMES = 16; // a die strip ends on its number. The coin strip is one full turn: smile first, plug halfway
const frame = (i, n) => `background-position-x:${i / (n - 1) * 100}%`;
const token = (kind, pic, i, n, label, hide) => `<span class="token ${kind}" role="img" aria-label="${label}" ${hide ? 'style="opacity:0"' : ''}><i></i><b style="background-image:url(img/${pic}.webp);background-size:${n * 100}% 100%;${frame(i, n)}"></b></span>`;
const dieToken = (n, moving) => token('die', 'roll' + n, moving ? 0 : DIE_FRAMES - 1, DIE_FRAMES, moving ? 'Rolling' : 'You rolled ' + n, moving);
const coinToken = (heads, moving) => token('coin', 'coin', moving || heads ? 0 : COIN_FRAMES / 2, COIN_FRAMES, moving ? 'Flipping' : heads ? 'Smile' : 'Plug', moving);
const strips = {};
const ready = pic => Promise.race([(strips[pic] ||= Object.assign(new Image(), { src: `img/${pic}.webp` })).decode().catch(() => {}), wait(1500)]);
function animate(el, ms, delay, at) { // at(t) gives the frame, how far from its place, and how high above the table (px)
  const [shadow, pic] = el.children;
  return new Promise(done => {
    let from;
    const tick = now => {
      from ??= now + delay; const t = Math.min(1, (now - from) / ms);
      if (!el.isConnected) return done();
      if (t >= 0) {
        const { i, n, x = 0, up } = at(t); el.style.opacity = 1;
        pic.style.backgroundPositionX = i / (n - 1) * 100 + '%'; pic.style.transform = `translate(${x}px,${-up}px) scale(${1 + up / 420})`;
        shadow.style.transform = `translateX(${x + up * .12}px) scale(${1 - Math.min(.5, up / 220)})`; shadow.style.opacity = 1 - Math.min(.75, up / 150);
      }
      t < 1 ? requestAnimationFrame(tick) : done();
    };
    requestAnimationFrame(tick);
  });
}
const showLuck = () => { const l = $('.luck'), r = l && l.getBoundingClientRect(); if (r && (r.top < 170 || r.bottom > innerHeight - 10)) l.scrollIntoView({ block: 'center' }); return l; };
const hop = (t, a, b, h) => { const u = (t - a) / (b - a); return u > 0 && u < 1 ? 4 * h * u * (1 - u) : 0; };
async function rollDie() { // in from the left edge of the card, two bounces, then it settles
  const el = showLuck()?.querySelector('.die'); if (!el) return;
  await ready('roll' + game.G.card.die);
  const far = el.getBoundingClientRect().right - $('#sheet').getBoundingClientRect().left;
  await animate(el, 1150, 0, t => ({ i: Math.min(DIE_FRAMES - 1, Math.round(t * (DIE_FRAMES - 1))), n: DIE_FRAMES, x: -far * (1 - t) ** 1.8, up: hop(t, -.3, .3, 58) + hop(t, .3, .62, 26) + hop(t, .62, .82, 7) }));
}
async function flipCoins(faces) { // tossed one after another, so the last one keeps you waiting
  const els = [...(showLuck()?.querySelectorAll('.coin') || [])];
  await ready('coin');
  await Promise.all(els.map((el, k) => animate(el, 950, k * 260, t => {
    const air = Math.min(1, t / .84), turns = COIN_FRAMES * 3 + (faces[k] ? 0 : COIN_FRAMES / 2);
    return { i: Math.round(air * turns) % COIN_FRAMES, n: COIN_FRAMES, up: hop(t, 0, .84, 120) + hop(t, .84, 1, 9) };
  })));
}

function answer(id) { if (!pending || pending.req.opts.some(o => o.id === id && o.off)) return; const p = pending; pending = null; if (tut && tut.step) tut.at++; save.log.push(id); replay = save.log.length; store(); p.res(id); }

// ---------- the tutorial. Its words are in tutorial.js. It never touches your saved game.
// tut is where you are in TUTORIAL.steps, and the step showing now, if it fits what the game is asking.
function teach(on = 0) {
  tut.at += on; const s = TUTORIAL.steps[tut.at], all = pending.all, fits = s && (s.next || s.allow.every(id => all.some(o => o.id === id && !o.off)));
  tut.step = fits ? s : null; // a step that doesn't fit is left open, so you're never stuck
  pending.req = { ...pending.req, opts: fits ? all.map(o => !s.next && s.allow.includes(o.id) ? o : { ...o, off: true }) : all };
  draw(); if (fits) point(s);
}
const tip = () => {
  const s = tut && pending && tut.step; if (!s) return '';
  return `<div class="tip"><span class="face" style="${face('teacher')}"></span><div><b>Step ${s.turn} of ${TURN.length}: ${TURN[s.turn - 1].name}</b><span class="where" aria-hidden="true">${TURN.map((_, i) => `<i class="${i < s.turn ? 'on' : ''}"></i>`).join('')}</span><p>${s.say}</p>${s.next ? '<button id="next" class="hint">Next</button>' : ''}</div></div>`;
};
const modeNow = () => game ? save?.mode || 'normal' : mode; // saves from before there were modes are normal games
const turnList = () => `<ol class="turn">${TURN.map((t, i) => i === 1 && MODES[modeNow()].step || t).map((t, i) => `<li><span class="face ${/^roll/.test(t.pic) ? 'die' : ''}" style="background-image:url(img/${t.pic})"></span><div><h3>${i + 1}. ${t.name}</h3><p>${t.text}</p></div></li>`).join('')}</ol>`;
function point(s) { // mark what to tap, and bring it into view
  const b = s.next ? [$('#next')] : s.allow.map(id => [...document.querySelectorAll(`[data-a="${id}"]`)].find(e => e.offsetParent)).filter(Boolean); if (!b.length) return;
  b.forEach(x => x.classList.add('hint'));
  if ($('#veil').hidden) { b[0].scrollIntoView({ block: 'center', behavior: CALM ? 'auto' : 'smooth' }); b[0].focus({ preventScroll: true }); $('#live').textContent = s.say; }
  else { const e = b[b.length - 1]; if (e.getBoundingClientRect().bottom > innerHeight - 10) e.scrollIntoView({ block: 'end' }); }
}

async function start(s, teach) {
  tut = teach ? { at: 0 } : null; document.body.classList.toggle('teaching', !!tut); save = s; replay = 0; game = createGame(s.seed, s.team, io, s.mode); built = ''; lastCard = null; pending = null;
  if (tut) extra('turn');
  store(); ['coin', 1, 2, 3, 4, 5, 6].forEach(k => ready(k === 'coin' ? k : 'roll' + k));
  $('#start').hidden = true; $('#over').hidden = true; $('#top').hidden = $('#play').hidden = false; scrollTo(0, 0);
  const mine = game;
  try { const r = await game.run(); if (mine === game) theEnd(r); }
  catch (e) { console.error(e); if (mine !== game) return; const old = replay < save.log.length; if (old) { save = null; store(); } home(old ? 'Your saved game was from older rules, so it can’t be opened. Start a new one.' : 'Something went wrong in that game. Your place is saved, so you can try carrying on.'); }
}

// ---------- the board. Positions are on a 2000 x 1294 picture.
const at = (x, y) => `left:${x / 20}%;top:${y / 12.94}%`;
const MONTHS = [317, 418, 514, 735, 833, 930, 1152, 1250, 1345, 1568, 1665, 1763];
const HOME = [[762, 512], [892, 742], [1206, 642], [1002, 388]], OUT = [[950, 1100], [1085, 1092], [1015, 1205], [880, 1215], [1150, 1200], [820, 1130], [1240, 1130]], SEAT = [[880, 408], [1120, 408], [873, 574], [1126, 574]];
const TRAY = { green: [[684, 712], [715, 703], [748, 694], [779, 686], [692, 744], [724, 736], [757, 728], [789, 719]], brown: [[1094, 742], [1127, 744], [1160, 742], [1110, 722], [1144, 722]], red: [[1254, 686], [1288, 692], [1322, 703], [1242, 716], [1276, 727], [1311, 737], [1345, 744]] };
const LABEL = { lodgings: [735, 330], classroom: [1000, 262], common: [1265, 335], food: [586, 545], infirmary: [1392, 540], defences: [1000, 160] };
const HUT = /*HUT*/{"lodgings": [27.794, 13.485, 16.176], "classroom": [43.333, 9.318, 14.02], "common": [56.716, 12.197, 15.637], "food": [22.108, 30.833, 16.52], "infirmary": [61.127, 29.924, 17.255], "defences": [20.147, 7.273, 60.245]}/*END*/;
function drawBoard(G) {
  if (!$('#world')) $('#board').innerHTML = '<div id="world"></div>';
  let h = '<img class="bg" src="img/board.jpg" alt="A forest clearing with a camp fire, plots for buildings, cube trays, and a ruined car park where people scavenge">';
  for (const b of ['defences', 'classroom', 'lodgings', 'common', 'food', 'infirmary']) if (game.done(b)) { const [x, y, w] = HUT[b]; h += `<img class="${built.includes(b) ? '' : 'pop'}" src="img/b_${b}.webp" alt="${BUILDINGS[b].name}" style="left:${x}%;top:${y}%;width:${w}%">`; }
  built = game.standing().join();
  h += `<img class="ring" src="img/ring.png" alt="" style="${at(MONTHS[G.month - 1] - 55, 83 - 55 * .97)}">`;
  for (const k in TRAY) h += TRAY[k].slice(0, G.cube[k]).map(([x, y]) => `<img class="cube" src="img/${k}.png" alt="" style="${at(x - 16, y - 17)}">`).join('');
  const men = []; let o = 0;
  G.people.forEach((p, i) => { if (p.alive) men.push([p.out ? OUT[o++] : HOME[i], p.train !== null ? 's' + i : p.cls, p.low, p.id]); });
  for (let i = 0; i < G.S; i++) men.push([SEAT[i], 's' + i, 0, 's' + i]);
  for (let i = 0; i < G.So; i++) men.push([OUT[o++] || OUT[6], 's' + (3 - i), 0, 'o' + i]);
  h += men.sort((a, b) => a[0][1] - b[0][1]).map(([[x, y], c, low]) => `<div class="man ${low ? 'low' : ''}" style="${at(x - 60.8, y - 104)}"><img src="img/m_${c}.png" alt="${/^s/.test(c) ? 'Survivor' : CLASSES[c].name}"></div>`).join('');
  for (const b in BUILDINGS) if (!game.done(b)) { const w = G.build[b]; if (w || b !== 'defences') h += `<div class="tag ${w ? 'dash' : 'dim'}" style="${at(...LABEL[b])};margin-top:${w || b === 'classroom' ? 0 : 5}%">${BUILDINGS[b].name}${w ? ': half built' : ''}</div>`; }
  if (game.done('defences') && G.build.defences.hits < 2) h += `<div class="tag dash" style="${at(1000, 905)}">Defences: 1 attack left</div>`;
  const guns = {}; for (const w of [...G.stash, ...G.people.filter(p => p.alive).map(p => p.weapon)]) if (w > 1) guns[w] = (guns[w] || 0) + 1; if (G.grenades) guns[6] = G.grenades;
  const Y = { 2: 195, 3: 295, 4: 398, 5: 512, 6: 636 }; for (const w in guns) h += `<div class="tag gunc" style="${at(1600 + (w - 2) * 22, Y[w])}">${guns[w]}</div>`;
  h += `<div class="tag dim" style="${at(182, 820)}">Used cubes: ${G.used.green + G.used.red + G.used.brown}</div>`;
  $('#world').innerHTML = h;
}

// ---------- top bar and crew
function drawTop(G) {
  const se = game.season(), bag = G.bag.green + G.bag.red + G.bag.brown;
  $('#top').innerHTML = `<div class="when"><h1>${G.month === 12 ? 'Month 12' : `Month ${G.month} of 12`}</h1><span>${se.name}${modeNow() === 'hard' ? ', hard mode' : ''}</span></div>
  <div class="stock">${['green', 'red', 'brown'].map(k => `<span class="${bump[k] ? 'bump' : ''}" title="${CUBE[k].name}">${cubeImg(k)}${G.cube[k]}<small>${k === 'brown' ? 'bricks' : CUBE[k].name}</small></span>`).join('')}</div>
  <div>${G.month < 12 ? `Eats ${game.mouths()} a month` : ''}</div>
  <nav>${tut ? '<button id="leave">Leave tutorial</button>' : '<button data-x="rules">Rules</button><button data-x="log">Diary</button><button data-x="quit">New game</button>'}</nav>`;
}
function drawCrew(G) {
  const req = pending && pending.req.kind === 'plan' ? pending.req : null, O = {}; if (req) for (const o of req.opts) O[o.id] = o;
  const btn = (o, label, cls = '', style = '', sub = '') => `<button class="act ${cls}" id="a-${o.id.replace(/\W/g, '-')}" data-a="${o.id}" style="${style}" ${o.off ? 'disabled' : ''}>${label}${o.why || sub ? `<small>${o.why || sub}</small>` : ''}</button>`;
  $('#crew').innerHTML = G.people.map((p, i) => {
    const c = CLASSES[p.cls], tr = p.train !== null;
    if (!p.alive) return `<article class="char dead"><div class="pic" style="${face(p.cls)}"></div><div class="in"><h3>${c.name}</h3><p>Dead. ${G.month < 12 ? (G.S + G.So ? 'A Survivor takes this place at the end of the month.' : 'If a Survivor joins, they can take this place.') : ''}</p></div></article>`;
    let a = '';
    const out = O['out:' + p.id], sk = O['skill:' + p.id];
    if (out) a += btn(out, p.out ? 'Going scavenging' : 'Send scavenging', p.out ? 'on' : '');
    for (const k of ['rest', 'build', 'farm', 'repair']) { const o = O[`act:${p.id}:${k}`]; if (o) a += btn(o, o.label, '', '', { rest: game.done('lodgings') ? 'Mood up, heal 1 for free' : 'Mood up, heal 1 for a cube', build: '1 of the 2 build actions', farm: 'Take 2 food', repair: 'Costs 1 brick' }[k]); }
    if (sk && !tr) a += btn(sk, '★ ' + c.does, 'skill', `background:${c.colour};--c:${c.colour}`, 'Free skill');
    const doing = !req || G.stage === 'choose' ? '' : p.out ? 'Out scavenging' : p.acted ? 'Done for this ' + (G.stage === 'breather' ? 'breather' : 'month') : tr ? 'Guarding the camp' : p.skip ? 'Misses this action' : '';
    const w = O['weapon:' + p.id];
    return `<article class="char"><div class="pic" style="${face(tr ? 's0' : p.cls)}">${!p.orig && !tr ? '<b>Took over</b>' : tr ? `<b>Training: ${p.train} of ${game.trainNeed()}</b>` : ''}</div><div class="in">
      <div class="row"><h3 style="color:${c.colour}">${c.name}</h3>${hearts(p.hp, p.mx)}</div>
      ${tr ? '' : `<div class="row"><span class="mood ${p.low ? 'low' : ''}">${p.cls === 'joker' ? 'Never low' : p.low ? 'Low mood' : 'High mood'}</span></div>`}
      <button class="gun" id="g-${p.id}" data-a="weapon:${p.id}" ${w && !w.off ? '' : 'disabled'} aria-label="${WEAPON[p.weapon]}, ${p.weapon} damage. Change weapon">${WEAPON[p.weapon]}<u>${p.weapon}</u></button>
      ${p.cls === 'hunter' && !tr ? `<span class="state">Only one who can use snipers and grenades${G.grenades ? `. Grenades: ${G.grenades}` : ''}</span>` : ''}
      ${doing ? `<span class="state">${doing}</span>` : ''}${a ? `<div class="acts">${a}</div>` : ''}</div></article>`;
  }).join('');
  const S = G.S + G.So;
  let bar = '';
  if (req) {
    const idle = G.people.filter(p => ['rest', 'build', 'farm', 'repair'].some(k => O[`act:${p.id}:${k}`] && !O[`act:${p.id}:${k}`].off)).map(p => CLASSES[p.cls].name);
    const n = G.So + G.people.filter(p => p.alive && p.out).length, se = game.season();
    const last = G.log.filter(l => l.m === G.month).slice(-1)[0];
    const T = { choose: ['Who goes scavenging?', `Send 1 to 3 people. You draw one card for each. ${se.endEvent ? 'An event hits at the end of the month, while they’re still out.' : ''}`], camp: ['Now, at camp', 'One action for everyone who stayed, plus free skills.'], breather: ['Take a breather', `One action each before phase ${'ABC'[G.phase + 1]}. You have ${game.power('all')} attack.`] }[G.stage];
    bar = `<div class="txt"><h2>${T[0]}</h2><p>${T[1]}</p>${tip()}${G.stage !== 'choose' && last ? `<p class="state">${last.t}</p>` : ''}</div>`;
    if (G.stage === 'choose' && S) bar += `<div class="step"><button data-a="s-" id="sminus" aria-label="One less Survivor" ${O['s-'].off ? 'disabled' : ''}>−</button>${G.So} of ${S} Survivors<button data-a="s+" id="splus" aria-label="One more Survivor" ${O['s+'].off ? 'disabled' : ''}>+</button></div>`;
    else if (S) bar += `<span class="state">${S} Survivor${S > 1 ? 's' : ''}</span>`;
    bar += G.stage === 'choose' ? `<button class="main" id="go" data-a="go" ${O.go.off ? 'disabled' : ''}>${O.go.why || (n ? `Go scavenging (${n})` : 'Nobody can go')}</button>`
      : `<button class="main" id="go" data-a="end" ${O.end.off ? 'disabled' : ''}>${G.stage === 'breather' ? 'Face phase ' + 'ABC'[G.phase + 1] : 'End the month'}${idle.length ? `<small style="display:block;font-size:13.5px">Still to act: ${idle.join(', ')}</small>` : ''}</button>`;
  } else bar = `<div class="txt"><p class="state">${S ? S + ' Survivor' + (S > 1 ? 's' : '') + ' in camp.' : ''}</p></div>`;
  $('#bar').innerHTML = bar;
}

// ---------- the card on top of the board
const ART = { month: c => c.id === 'twelve' ? 'screens_it' : 'screens_eat', supply: c => 'sup_' + c.id, event: c => 'ev_' + c.id, it: c => 'it_' + c.id };
function drawCard(G) {
  const c = G.card, req = pending && pending.req.kind !== 'plan' ? pending.req : null, show = !!(req || (c && !(pending && pending.req.kind === 'plan')));
  $('#veil').hidden = !show; document.body.style.overflow = show ? 'hidden' : ''; if (!show) { lastCard = null; return; }
  const s = $('#sheet'); s.style.setProperty('--c', c && c.colour || '#3a2a30');
  let h = '';
  if (c) {
    const foe = G.foe, hp = foe ? foe.n : c.hearts;
    h += `<div class="art" style="background-image:url(img/${ART[c.kind](c)}.jpg)${c.kind === 'it' ? ';background-position:50% 12%' : ''}">${c.count ? `<span class="count">${c.count}</span>` : ''}${hp !== undefined && hp !== null && (foe || c.hearts) ? `<div class="hp" role="img" aria-label="${hp} hearts">${hp > 0 && hp < 9 ? `<span class="hearts">${HEART(1).repeat(hp)}</span>` : `<span class="hearts">${HEART(1)}</span>${hp}`}${foe ? ' ' + (foe.who === 'machine' ? '' : foe.who) : c.each ? ' each' : ''}</div>` : ''}</div>`;
    h += `<div class="body"><h2>${c.title}</h2>${c.flavour ? `<p class="flav">${c.flavour}</p>` : ''}${c.text && c.text !== 'Make one trade.' ? `<p>${c.text}</p>` : ''}`;
    if (c.phases) h += `<div class="ph">${c.phases.map((t, i) => `<div class="${i === c.phase ? 'now' : i < c.phase ? 'past' : ''}"><b>${'ABC'[i]}</b><span>${t}</span></div>`).join('')}</div>`;
    const rd = rollingNow === 'die', rc = rollingNow === 'coins';
    const die = c.die ? dieToken(c.die, rd) : '', coins = c.coins && !rd ? c.coins.map(x => coinToken(x, rc)).join('') : '';
    if (c.kind === 'supply') { // the two steps stay on the card: roll first, then flip
      const slots = c.die === 6 && !rd ? 3 : 2, free = c.ok && !c.coins;
      h += `<div class="luck steps"><div class="${c.die && !rd ? '' : 'now'}"><h3>1. Roll<br>${{ weapon: 'Which one?', brown: 'How many coins?' }[c.id] || 'How many?'}</h3><p>${die || '<span class="slot die"></span>'}</p></div>
        <div class="${c.die && !rd && c.ok === undefined ? 'now' : ''}"><h3>2. Flip<br>Help or hurt?</h3><p>${coins || (free ? 'No flip needed' : '<span class="slot coin"></span>'.repeat(slots))}</p></div></div>`;
    } else if (die || coins) h += `<div class="luck">${die}${coins}</div>`;
    if (c.kind === 'supply') {
      if (c.found && !rd) h += `<p class="q">You found: ${c.found}. ${c.why || (c.ok === undefined ? 'Now see if it helps or hurts you.' : '')}</p>`;
      h += `<div class="res"><div class="${c.ok === true ? 'yes' : c.ok === false ? 'off' : ''}"><b>Same:</b> ${c.good}</div><div class="${c.ok === false ? 'no' : c.ok ? 'off' : ''}"><b>Different:</b> ${c.bad}</div></div>`;
    }
    if (c.lines.length && !rollingNow) h += `<ul class="lines">${c.lines.slice(-6).map(l => `<li class="${l.tone || ''}">${l.t}</li>`).join('')}</ul>`;
  } else h += `<div class="body">${req.title ? `<h2>${req.title}</h2>` : ''}`;
  if (req) {
    if (req.note) h += `<p>${req.note}</p>`;
    if (req.q) h += `<p class="q">${req.q}</p>`;
    h += tip();
    const n = req.opts.length, grid = n > 2 && ['people', 'cubes', 'buildings'].includes(req.kind);
    h += `<div class="opts ${grid ? 'grid' : ''}">${req.opts.map((o, i) => `<button class="opt ${n === 1 ? 'main' : o.quiet ? 'quiet' : ''}" id="o-${i}" data-a="${o.id}" ${o.off ? 'disabled' : ''}>${o.who ? `<span class="face" style="${face(o.who.cls)}"></span>` : ''}${o.cube ? cubeImg(o.cube, 'cb') : ''}<span>${o.label}${o.who && o.who.mx ? ' ' + hearts(o.who.hp, o.who.mx) : ''}${o.sub ? `<small>${o.sub}</small>` : ''}</span></button>`).join('')}</div>`;
  }
  s.style.minHeight = rollingNow ? s.offsetHeight + 'px' : ''; // hold still while the die or coins are moving
  s.className = req && req.opts.length > 4 ? 'wide' : ''; s.innerHTML = h + '</div>';
  if (c !== lastCard) { lastCard = c; $('#veil').scrollTop = 0; if (c) s.classList.add('pop'); }
  if (req) { const b = s.querySelector('.opt.main'); (b || s).focus({ preventScroll: true }); if (b) { const r = b.getBoundingClientRect(); if (r.bottom > innerHeight || s.offsetHeight + 84 > innerHeight) $('#veil').scrollTop = 1e5; } $('#live').textContent = [c && c.title, c && c.lines.length && c.lines[c.lines.length - 1].t, req.q, tut && tut.step && tut.step.say].filter(Boolean).join('. '); }
}
function draw() {
  if (!game) return; const G = game.G, f = document.activeElement?.id;
  drawTop(G); drawBoard(G); drawCrew(G); drawCard(G);
  if (f && $('#veil').hidden) document.getElementById(f)?.focus({ preventScroll: true });
}

// ---------- start, end and help
function home(msg = '') {
  if (tut) tut = save = null;
  game = null; $('#top').hidden = $('#play').hidden = $('#over').hidden = $('#veil').hidden = true; document.body.style.overflow = ''; $('#start').hidden = false;
  const s = read();
  $('#start').innerHTML = `<div class="cover" role="img" aria-label="It’s coming. A huge ball of cables with staring eyes leans over a tiny clay camp"></div><div class="pad"><h1>It’s coming</h1>
    ${msg ? `<p class="q">${msg}</p>` : ''}<h2>Pick your four</h2><p>An AI has taken over, and yours is one of the last camps left. Keep it going for 11 months. In month 12, IT comes. You win if at least one of these four is still alive at the end.</p>
    <button class="teach" id="teach"><span class="face" style="${face('teacher')}"></span><span>New here? Play the tutorial<small>One guided month, about 3 minutes</small></span></button>
    <div class="pick">${Object.entries(CLASSES).map(([k, c]) => `<button id="pick-${k}" data-pick="${k}" aria-pressed="${party.includes(k)}"><div class="pic" style="${face(k)}"></div><div><h3 style="color:${c.colour}">${c.name}${hearts(c.hp, c.hp)}</h3><p>${c.skill}</p></div></button>`).join('')}</div>
    <div class="modes" role="group" aria-label="Normal or hard">${Object.entries(MODES).map(([k, m]) => `<button id="mode-${k}" data-mode="${k}" aria-pressed="${mode === k}"><h3>${m.name}</h3><p>${m.does}</p></button>`).join('')}</div>
    <div class="go"><button class="main" id="begin" ${party.length === 4 ? '' : 'disabled'}>${party.length === 4 ? 'Start the game' : `Pick ${4 - party.length} more`}</button>${s ? `<button id="resume">Carry on with your last game</button>` : ''}<button class="quiet" data-x="rules">How to play</button></div></div>`;
}
function theEnd(r) {
  const G = game.G, orig = G.people.filter(p => p.alive && p.orig).length, T = G.it && ITS[G.it], hard = modeNow() === 'hard';
  save = null; store(); draw();
  $('#top').hidden = $('#play').hidden = $('#veil').hidden = true; document.body.style.overflow = ''; $('#over').hidden = false; scrollTo(0, 0);
  const [img, col, h, t] = r.win ? orig === 4 ? ['win1', '#23733f', 'You did it!', `${T.name} is finished, and all four of you are still here. Nobody expected that.`] : ['win2', '#9a4a12', 'You made it', `${T.name} is gone. So are some of the people who got you here.`]
    : T ? ['it_' + G.it, '#b52d25', T.name + ' got you', T.lose] : ['lose1', '#34508f', 'The fire went out', 'All four of you are gone. IT never even had to come.'];
  $('#over').innerHTML = `<div class="cover" style="background-image:url(img/${img}.jpg)${img[0] === 'i' ? ';background-position:50% 12%' : ''}"></div><div class="pad"><h1 style="color:${col}">${h}</h1><p class="q">${t}</p>
    <ul>${hard ? '<li>You played on hard mode.</li>' : ''}${r.win ? '' : `<li>You reached ${T ? `phase ${'ABC'[G.phase]} of the last fight` : 'month ' + r.month}.</li>`}
    ${G.deaths.map(d => `<li>The ${CLASSES[d.cls].name} died in month ${d.month} (${d.by}).</li>`).join('') || '<li>No main character died.</li>'}
    <li>${G.joined} Survivor${G.joined === 1 ? '' : 's'} joined and ${G.survivorsLost} ${G.survivorsLost === 1 ? 'was' : 'were'} lost.</li><li>You finished ${G.built} building${G.built === 1 ? '' : 's'}.</li></ul>
    <div class="go"><button class="main" id="again">Play again</button><button data-x="log">Read the diary</button></div></div>`;
}
let shown = '';
function extra(what) {
  if (!what && tut && shown === 'taught') { home(); scrollTo(0, 0); }
  shown = what;
  const G = game && game.G, x = $('#extra'); let h = '';
  if (what === 'quit') h = `<h2>Start again?</h2><p>This game will be lost.</p><div class="go"><button class="main" id="reallyquit">Start a new game</button><button data-x="">Keep playing</button></div>`;
  if (what === 'log') h = `<h2>Diary</h2><ul class="log">${G.log.map(l => `<li class="${l.tone || ''}">${l.t}</li>`).join('')}</ul>`;
  if (what === 'turn') h = `<h2>How a month goes</h2><p>Every month has nine steps. Play through one now, and the Teacher will explain each step as you get to it.</p>${turnList()}`;
  if (what === 'taught') h = `<h2>${TUTORIAL.end.title}</h2><p>${TUTORIAL.end.text}</p><ul>${TUTORIAL.end.list.map(t => `<li>${t.replace(/^[^:]+:/, '<b>$&</b>')}</li>`).join('')}</ul>`;
  if (what === 'rules') h = `<h2>How to play</h2><h3>Each month</h3>${turnList()}<p>Steps 6 to 8 can go in any order. If an event card or a scavenging card starts a fight, you fight straight away.</p><div class="two">
    <div><h3>Scavenging</h3><p>Draw a card for each person. Each card has two steps.</p><ol><li>Roll the die to see how many you find.</li><li>Flip coins to see if they help or hurt you. All the same helps, and different hurts.</li></ol><p>If you roll 1 or 2, you don’t need to flip. For 3 to 5, flip 2 coins. For a 6, flip 3.</p></div>
    <div><h3>Actions at camp</h3><ul><li>Rest: your mood goes high and you can heal 1. It’s free with Lodgings, or 1 healing cube without.</li><li>Build: 1 brick to start, and 2 build actions to finish.</li></ul><p>Free skills don’t use up an action.</p></div>
    <div><h3>Fighting</h3><p>Add up your weapons and take off that many hearts. Take 1 damage for each heart left, then attack again. At camp, a building can soak up a whole attack, and then it’s gone.</p></div>
    <div><h3>Normal and hard</h3><ul>${Object.values(MODES).map(m => `<li>${m.name}: ${m.does}</li>`).join('')}</ul><p>Everything else is the same. You choose before you start.</p></div>
    <div><h3>Mood</h3><p>Low mood means you can’t scavenge. Resting, the Joker or a Common room will fix it. When someone dies, two moods go low.</p></div>
    <div><h3>Survivors</h3><p>You can have up to 4. Each eats 1 food, has 1 heart and fights with a knife. If one of your four dies, a Survivor takes the empty place and trains for up to 3 months.</p></div>
    <div><h3>Cubes</h3><p>Used cubes stay out of the bag until the next season.</p><p>Bag now: ${G ? Object.keys(CUBE).map(k => `${G.bag[k]} ${CUBE[k].name}`).join(', ') : Object.keys(CUBE).map(k => `${RULES.bag[k]} ${CUBE[k].name}`).join(', ')}.</p></div>
    <div><h3>Month 12</h3><p>IT arrives, and you won’t know which one until then. Survive all three phases, with a breather between them. In most of its fights you only get one attack. If none of your first four are left alive, you lose.</p></div>
    <div><h3>Buildings</h3><ul>${Object.values(BUILDINGS).map(b => `<li>${b.name}: ${b.does.toLowerCase()}.</li>`).join('')}</ul></div></div>`;
  x.innerHTML = what ? `<div role="dialog" aria-modal="true">${h}${what === 'quit' ? '' : '<div class="go"><button class="main" data-x="" id="shut">' + ({ taught: 'Pick your four', turn: 'Start month 1' }[what] || 'Close') + '</button></div>'}</div>` : ''; x.hidden = !what; if (what) x.querySelector('button').focus({ preventScroll: true }); x.scrollTop = 0;
}

document.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b || b.disabled) { if (e.target.id === 'extra') extra(''); return; }
  if (b.dataset.x !== undefined) return extra(b.dataset.x);
  if (b.dataset.pick) { const k = b.dataset.pick; party = party.includes(k) ? party.filter(x => x !== k) : party.length < 4 ? [...party, k] : party; const y = scrollY; home(); scrollTo(0, y); return $('#pick-' + k).focus({ preventScroll: true }); }
  if (b.dataset.mode) { mode = b.dataset.mode; const y = scrollY; home(); scrollTo(0, y); return $('#mode-' + mode).focus({ preventScroll: true }); }
  if (b.id === 'begin') return start({ v: VERSION, seed: crypto.getRandomValues(new Uint32Array(1))[0], mode, team: Object.keys(CLASSES).filter(k => party.includes(k)), log: [] });
  if (b.id === 'teach') return start({ v: VERSION, seed: TUTORIAL.seed, team: TUTORIAL.team, log: [] }, true);
  if (b.id === 'next') return teach(1);
  if (b.id === 'leave') { home(); return scrollTo(0, 0); }
  if (b.id === 'resume') return start(read());
  if (b.id === 'reallyquit') { extra(''); save = null; store(); return home(); }
  if (b.id === 'again') return home();
  if (b.dataset.a) answer(b.dataset.a);
});
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('#extra').hidden) extra(''); });
home();
}
