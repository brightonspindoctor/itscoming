// It's coming: every number and every word on the cards lives in this file.
// Change a rule here and the game follows. Bump VERSION when you do, so old saved games are not replayed under new rules.
const VERSION = 1;

const RULES = {
  start: { green: 8, red: 2, brown: 1 },     // cubes on the board at the start
  bag:   { green: 27, red: 8, brown: 5 },    // cubes in the bag at the start
  startGuns: [2, 2],                         // two handguns
  maxSurvivors: 4,
  maxParty: 3,                               // most people who can scavenge together
  farmFood: 2,                               // the Farmer's free skill
  farmAction: false,                         // true would let anyone use their action to take that food
  teacherTakes: 'green',                     // the only colour the Teacher can take back from the used cubes
  buildActions: 2,                           // build actions to finish a building
  defenceHits: 2,                            // attacks the Defences can soak up
  trainMonths: 3,                            // minus 1 with a Teacher, minus 1 with a Classroom
  hungerLeaves: 2,
  patrol: 3, dogs: 3, killerHearts: 7, killerDamage: 3, airDamage: 2, airCubes: 3,
  missingBuildingDamage: 2,                  // phase A, for each building you cannot give up
};

const CUBE = {
  green: { name: 'food',    one: 'food cube',    many: 'food cubes' },
  red:   { name: 'healing', one: 'healing cube', many: 'healing cubes' },
  brown: { name: 'brick',   one: 'brick',        many: 'bricks' },
};

const CLASSES = {
  hunter:  { name: 'Hunter',  hp: 3, colour: '#b52d25', skill: 'The only one who can use the sniper and grenades.', does: '' },
  teacher: { name: 'Teacher', hp: 3, colour: '#2a5fa8', skill: 'Take 1 food cube back from the used cubes. Training is also 1 month faster.', does: 'Take back 1 food' },
  joker:   { name: 'Joker',   hp: 2, colour: '#b8306c', skill: 'Make one person’s mood high. The Joker’s own mood is never low.', does: 'Cheer someone up' },
  healer:  { name: 'Healer',  hp: 2, colour: '#17745a', skill: 'Once a turn, heal anyone by 1. Costs 1 healing cube.', does: 'Heal someone' },
  farmer:  { name: 'Farmer',  hp: 3, colour: '#20699a', skill: 'Take 2 food cubes from the bag.', does: 'Take 2 food' },
  builder: { name: 'Builder', hp: 3, colour: '#b04a1e', skill: '1 extra build action, so the Builder can finish a building in one turn.', does: 'Build for free' },
};

// The nine steps of a month, for the tutorial and How to play. pic is a picture in img/.
const TURN = [
  { name: 'Food',               pic: 'screens_eat.jpg',  text: 'Everyone eats 1 food.' },
  { name: 'Boon roll',          pic: 'roll5.webp',       text: 'Roll the die and pull that many cubes from the bag.' },
  { name: 'Event',              pic: 'ev_hunger.jpg',    text: 'Draw an event card. In fall it comes at the end of the month instead, and in winter you get one at both ends.' },
  { name: 'Scavenging',         pic: 'sup_people.jpg',   text: 'Send 1 to 3 people. Roll for how many, then flip to see if it helps or hurts.' },
  { name: 'Fighting',           pic: 'ev_patrol.jpg',    text: 'If a card starts a fight, add up your weapons. You hit first.' },
  { name: 'Building',           pic: 'sup_brown.jpg',    text: 'People at camp can use their action to build.' },
  { name: 'Mood',               pic: 'c_joker.jpg',      text: 'Low mood stops you scavenging. Fix it with rest, the Joker or a Common room.' },
  { name: 'Resting',            pic: 'sup_red.jpg',      text: 'People at camp can rest instead of building. Mood goes high, and you can heal 1.' },
  { name: 'Death and training', pic: 'c_survivor.jpg',   text: 'If someone has died, a Survivor takes their place and starts training.' },
];

// Picked on the start screen. freeCubes is what you get each month: 'die' rolls the boon die, a number is that many cubes.
// step replaces the boon roll in TURN. Event cards that roll the boon die are the same in both.
const MODES = {
  normal: { name: 'Normal', freeCubes: 'die', does: 'Roll the die every month for 1 to 6 free cubes.' },
  hard:   { name: 'Hard',   freeCubes: 1,     does: 'No roll. You only get 1 free cube a month.', step: { name: 'Free cube', pic: 'green.png', text: 'Pull 1 cube from the bag without looking.' } },
};

const WEAPON = { 1: 'Knife', 2: 'Handgun', 3: 'M15', 4: 'Shotgun', 5: 'Sniper', 6: 'Grenade' };

const BUILDINGS = {
  lodgings:  { name: 'Lodgings',    does: 'Resting heals without a healing cube' },
  food:      { name: 'Food store',  does: 'Eat 1 less food each month' },
  infirmary: { name: 'Infirmary',   does: 'Take 1 healing cube every month' },
  common:    { name: 'Common room', does: 'Lifts one person’s mood every month' },
  defences:  { name: 'Defences',    does: 'Soak up two whole attacks' },
  classroom: { name: 'Classroom',   does: 'Training is 1 month faster' },
};

const SEASONS = [
  { name: 'Spring', from: 1,  to: 3,  startEvent: true,  endEvent: false, colour: '#f2a7c0' },
  { name: 'Summer', from: 4,  to: 6,  startEvent: true,  endEvent: false, colour: '#ffd75e' },
  { name: 'Fall',   from: 7,  to: 9,  startEvent: false, endEvent: true,  colour: '#f5a868' },
  { name: 'Winter', from: 10, to: 12, startEvent: true,  endEvent: true,  colour: '#a8cdf0' },
];

// bad: what happens if you flip different.  fight: how many ('roll' = the number you rolled), who: what you fight
const SUPPLY_TYPES = {
  people: { name: 'Survivors', die: 'The die is how many people you find.',         good: 'They all join you.' },
  green:  { name: 'Food',      die: 'The die is how many food cubes you find.',     good: 'Take them all.' },
  red:    { name: 'Healing',   die: 'The die is how many healing cubes you find.',  good: 'Take them all.' },
  weapon: { name: 'Weapon',    die: 'The die is which weapon you find.',            good: 'Take it.' },
  brown:  { name: 'Brick',     die: 'You always find 1 brick. The die is only how many coins you flip.', good: 'Take the brick.' },
};
const SUPPLY = [
  { type: 'people', place: 'School gym',          bad: { steal: 2 },                    text: 'They are scared, not violent. They take 2 food cubes from your camp and run.' },
  { type: 'people', place: 'Bus station',         bad: { fight: 'roll', who: 'strangers' }, text: 'They all fight you.' },
  { type: 'people', place: 'Church hall',         bad: { fight: 'roll', who: 'strangers' }, text: 'They all fight you.' },
  { type: 'people', place: 'Motorway camp',       bad: { fight: 'roll', who: 'strangers' }, text: 'They all fight you.' },
  { type: 'people', place: 'Underground station', bad: { fight: 'roll', who: 'strangers' }, text: 'They all fight you.' },
  { type: 'people', place: 'Apartment block',     bad: { fight: 2, who: 'machines' },   text: 'They lock the door, and the noise draws machines. Fight 2 machines.' },
  { type: 'people', place: 'Hospital car park',   bad: { damage: 1 },                   text: 'They are sick, and nobody can join. Take 1 damage.' },
  { type: 'people', place: 'Radio station',       bad: { fight: 3, who: 'machines' },   text: 'The voices were a trap. Fight 3 machines.' },
  { type: 'green',  place: 'Flooded supermarket', bad: { damage: 1 },                   text: 'No food, and the floor gives way. Take 1 damage.' },
  { type: 'green',  place: 'Petrol station',      bad: { fight: 2, who: 'machines' },   text: 'No food, and a machine patrol is waiting. Fight 2 machines.' },
  { type: 'green',  place: 'School kitchen',      bad: {},                              text: 'No food. The rats got here first.' },
  { type: 'green',  place: 'Farm shop',           bad: { damage: 1 },                   text: 'No food. The owner is still here, and armed. Take 1 damage.' },
  { type: 'green',  place: 'Corner shop',         bad: { mood: 1 },                     text: 'No food. You find the family who ran it. One mood in the party goes low.' },
  { type: 'green',  place: 'Food lorry',          bad: { fight: 3, who: 'machines' },   text: 'No food. It was bait. Fight 3 machines.' },
  { type: 'green',  place: 'Allotments',          bad: { damage: 1 },                   text: 'No food. The soil is poisoned. Take 1 damage.' },
  { type: 'green',  place: 'Roadside cafe',       bad: { fight: 2, who: 'strangers' },  text: 'No food. Someone got here before you. Fight 2 strangers.' },
  { type: 'green',  place: 'Pet shop',            bad: { mood: 1 },                     text: 'No food. Nothing in here survived. One mood in the party goes low.' },
  { type: 'green',  place: 'Warehouse',           bad: { skip: 1 },                     text: 'No food. The doors lock behind you. One person misses their next action.' },
  { type: 'red',    place: 'Pharmacy',            bad: { damage: 1 },                   text: 'No healing. Broken glass everywhere. Take 1 damage.' },
  { type: 'red',    place: 'Vet’s surgery',       bad: { damage: 1 },                   text: 'No healing. The dogs are loose, and hungry. Take 1 damage.' },
  { type: 'red',    place: 'Crashed ambulance',   bad: { fight: 2, who: 'machines' },   text: 'No healing. Its radio is still calling for help. Fight 2 machines.' },
  { type: 'red',    place: 'Dentist',             bad: {},                              text: 'No healing. The cupboards are bare.' },
  { type: 'red',    place: 'Care home',           bad: { mood: 1 },                     text: 'No healing. Nobody came back for them. One mood in the party goes low.' },
  { type: 'red',    place: 'Field hospital',      bad: { fight: 3, who: 'machines' },   text: 'No healing. It is still guarded. Fight 3 machines.' },
  { type: 'weapon', place: 'Police station',      bad: { alarm: 3 },                    text: 'The alarm goes off. Leave the weapon, or keep it and fight 3 machines.' },
  { type: 'weapon', place: 'Hunting lodge',       bad: { damage: 1 },                   text: 'The owner comes home. Leave the weapon and take 1 damage.' },
  { type: 'weapon', place: 'Army checkpoint',     bad: { fight: 2, who: 'machines' },   text: 'It is still guarded. Leave the weapon and fight 2 machines.' },
  { type: 'weapon', place: 'Farmhouse',           bad: { damage: 1 },                   text: 'It goes off in your hands. Lose the weapon and take 1 damage.' },
  { type: 'brown',  place: 'Building site',       bad: { damage: 1 },                   text: 'No brick. The scaffolding falls. Take 1 damage.' },
  { type: 'brown',  place: 'Brickworks',          bad: { fight: 2, who: 'machines' },   text: 'No brick. The machines are using it. Fight 2 machines.' },
];

// The 26 event cards. What each one does is in engine.js under the same name.
const EVENTS = {
  patrol:       { name: 'Machine patrol',       kind: 'attack',   hearts: 3, flavour: 'They were here before you heard them.', text: '3 machines hit first. Take 3 damage. Then fight them. Each one left does 1 more damage.' },
  airstrike:    { name: 'Air strike',           kind: 'attack',   flavour: 'You can’t shoot back.', text: 'Roll the die. 1 or 2: take 2 damage. 3 or 4: lose a building, or take 2 damage if you don’t have one. 5 or 6: lose 3 cubes from one tray for good.' },
  hunterkiller: { name: 'Hunter-killer',        kind: 'attack',   hearts: 7, flavour: 'One big machine that never gets tired.', text: 'You attack first. Take all 7 hearts to destroy it. If you fall short, take 3 damage and it leaves.' },
  signal:       { name: 'Signal trace',         kind: 'attack',   hearts: 3, flavour: 'Someone left a radio on.', text: 'Flip 2 coins. Same: the machines walk right past. Different: they find you. 3 machines hit first for 3 damage, then you fight them.' },
  dogs:         { name: 'Wild dogs',            kind: 'attack',   hearts: 3, flavour: 'They can smell who’s hurt.', text: 'Fight 3 dogs. You attack first. If any are left, they bite someone who is missing health.' },
  voices:       { name: 'Voices of the dead',   kind: 'trouble',  flavour: 'The AI calls, in the voices of people you’ve lost.', text: 'Two people’s moods go low. One Survivor walks out to find the voice and is gone, unless someone gives up their next action to bring them back.' },
  sickness:     { name: 'Sickness',             kind: 'trouble',  flavour: 'It started with a cough.', text: 'Flip 2 coins. Same: it passes. Different: two people take 1 damage each. Each can pay 1 healing cube to stop it.' },
  hunger:       { name: 'The hunger',           kind: 'trouble',  flavour: 'The shelves are nearly bare.', text: 'Go down to 2 food cubes. If you have 2 or fewer, nothing happens.' },
  scorched:     { name: 'Scorched earth',       kind: 'gone',     flavour: 'The AI burns everything around you.', text: 'Pull 4 cubes from the bag without looking. They’re gone for good. Put any bricks back in the bag.' },
  poisoned:     { name: 'Poisoned fields',      kind: 'gone',     flavour: 'Nothing will grow here again.', text: 'Take 4 food cubes out of the bag for good, or save the crop and one person takes 1 damage.' },
  traitor:      { name: 'The traitor',          kind: 'fighting', flavour: 'Someone is talking to the AI.', text: 'Flip 3 coins. Three plugs (tails): lose a main character, or 3 Survivors. Three smiles (heads): only a rumour. Anything else: two people take 1 damage each.' },
  thief:        { name: 'The thief',            kind: 'fighting', flavour: 'Someone has been helping themselves.', text: 'Lose 1 food, 1 healing and 1 brick. Skip any colour you don’t have.' },
  blows:        { name: 'It comes to blows',    kind: 'fighting', flavour: 'Everyone is tired, hungry and angry.', text: 'Everyone with low mood loses 1 health. 1 handgun leaves the camp, even if nobody’s mood is low.' },
  usthem:       { name: 'Us and them',          kind: 'fighting', flavour: 'The Survivors want their fair share.', text: 'Pay 1 cube for each Survivor, any colour. Any Survivor you don’t pay for leaves.' },
  believer:     { name: 'The believer',         kind: 'fighting', flavour: '“Maybe we should just obey it.”', text: 'Nobody can use their free skill this turn. If you draw this at the end of a turn, it counts for the next one.' },
  whispers:     { name: 'Whispers',             kind: 'fighting', flavour: 'Everyone has heard a different rumour.', text: 'Flip 2 coins. Same: you laugh it off. Different: one person’s mood goes low, then draw another event.' },
  clear:        { name: 'Clear skies',          kind: 'good',     flavour: 'For one day, nobody talks about the AI.', text: 'Everyone’s mood goes high.' },
  bunker:       { name: 'Old bunker',           kind: 'good',     flavour: 'Whoever dug this never came back for it.', text: 'Roll the boon die and pull that many cubes from the bag.' },
  friend:       { name: 'A friendly face',      kind: 'good',     flavour: 'They’ve walked for days to find you.', text: 'One Survivor joins your camp.' },
  lucky:        { name: 'Lucky break',          kind: 'good',     flavour: 'Some days, things just go right.', text: 'Draw a supply card and roll for it. Don’t flip: you get the “same” result. Then draw another event.' },
  trader:       { name: 'Trader',               kind: 'good',     flavour: '“Got anything good?”', text: 'Make one trade.' },
  campask:      { name: 'A camp asks for help', kind: 'good',     flavour: '', text: 'Give 2 food cubes, then flip 2 coins. Same: one of them joins you, and you roll the boon die and pull that many cubes. Different: you never see them again. Or refuse, and one person’s mood goes low.' },
  radio:        { name: 'Working radio',        kind: 'good',     flavour: 'Through the static, someone is reading a list.', text: 'Look at the next 3 event cards. Put them back in any order you like.' },
  armoury:      { name: 'Hidden armoury',       kind: 'good',     flavour: 'Someone was ready for this.', text: 'Take an M15. It does 3 damage. No roll and no flip.' },
  strangers:    { name: 'Strangers at the gate', kind: 'depends', hearts: 1, each: true, flavour: '', text: 'Roll for how many are out there. Keep the gate shut and they leave, or open it. 1 or 2: they all join. 3 to 5: flip 2 coins. 6: flip 3. Same: they all join. Different: they all fight you.' },
  fallen:       { name: 'Fallen camp',          kind: 'depends',  flavour: 'They didn’t make it.', text: 'Draw 2 supply cards, as if you were scavenging. Then one person’s mood goes low, because of what they found.' },
};
const KIND_COLOUR = { attack: '#b52d25', trouble: '#34508f', gone: '#9a4a12', fighting: '#6d3f9c', good: '#23733f', depends: '#17696f' };

const ITS = {
  titan:  { name: 'The Titan',  colour: '#a83c18', takes: 'defences',  a: { fight: 8 },   b: { strikes: 2 }, c: { hearts: 24, hits: [4, 8, 16], give: [1, 2, 3] },
    text: ['Lose the Defences (or 2 others). Then fight 8 machines.', 'Two Air strikes. Roll the die for each.', '24 hearts. It hits first for 4, then 8, then 16, or you give up 1, 2, then 3 buildings. You hit back after each one.'], lose: 'It stepped over the walls and kept walking.' },
  grey:   { name: 'The Grey',   colour: '#8a4760', takes: 'food',      a: { halfCubes: true }, b: { damage: 5 }, c: { damage: 26 },
    text: ['Lose the Food store (or 2 others) and half your cubes.', 'Take 5 damage, or lose 1 building.', 'Take 26 damage. Each cube you throw in stops 1.'], lose: 'It ate the camp, one crumb at a time.' },
  plague: { name: 'The Plague', colour: '#566110', takes: 'infirmary', a: { red: 2 },     b: { damage: 5 },  c: { each: 3 },
    text: ['Lose the Infirmary (or 2 others) and 2 healing cubes.', 'Take 5 damage. Each healing cube you pay stops 1.', 'Everyone takes 3 damage. Each healing cube you pay protects one person.'], lose: 'It only took one cough.' },
  voice:  { name: 'The Voice',  colour: '#4b3a96', takes: 'common',    a: { survivors: 3 }, b: { damage: 3 }, c: { hearts: 20 },
    text: ['Lose the Common room (or 2 others) and 3 Survivors.', 'Every mood goes low, or take 3 damage.', 'Bring down the tower: 20 hearts. Anyone with a low mood can’t fight. Take 1 damage for each heart left.'], lose: 'It asked nicely, and you all listened.' },
  copies: { name: 'The Copies', colour: '#1f6d64', takes: 'classroom', a: {},             b: { fight: 5 },   c: {},
    text: ['Lose the Classroom (or 2 others).', '5 copies hit first for 5 damage. Then fight them.', 'Everyone in camp has a copy, holding the same weapon. The copies hit first with those weapons. Whoever is still alive beats them.'], lose: 'The camp is still full of people. None of them are you.' },
  dark:   { name: 'The Long Dark', colour: '#2b3a86', takes: 'lodgings', a: {},           b: { fight: 9 },   c: { fight: 25 },
    text: ['Lose the Lodgings (or 2 others).', 'Fight 9 machines, with knives only.', 'One Air strike. Then fight 25 machines.'], lose: 'The sun never came back up.' },
};
if (typeof module !== 'undefined') module.exports = { VERSION, RULES, CUBE, CLASSES, WEAPON, BUILDINGS, TURN, MODES, SEASONS, SUPPLY_TYPES, SUPPLY, EVENTS, KIND_COLOUR, ITS };
