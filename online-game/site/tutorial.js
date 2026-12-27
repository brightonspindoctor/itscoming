// The tutorial: month 1 of a real game with a fixed shuffle, played one marked tap at a time.
// Each step is one question from the engine, in order. allow is what can be tapped, say is the Teacher's tip.
// The shuffle was picked to show a clean win, a lucky find and an unlucky one. If a rule or a card changes,
// run "node tutorial_test.js" from the folder above; "node tutorial_test.js find" looks for a new seed.
const TUTORIAL = {
  seed: 42142,
  team: ['hunter', 'teacher', 'farmer', 'builder'], // p0 to p3 below
  steps: [
    { allow: ['ok'], say: 'Every month starts with food: 1 cube for each person. Then you roll for new cubes. Green is food, red heals and brown is a brick for building.' },
    { allow: ['ok'], say: 'Next is an event card. Some help you and some don’t.' },
    { allow: ['attack'], say: 'A fight! Add up everyone’s weapons: two handguns (2 each) and two knives (1 each) make 6. The dogs have 3 hearts, so you win.' },
    { allow: ['ok'], say: 'You always hit first, so nobody got hurt. Any hearts left over would each have done 1 damage to you.' },
    { allow: ['out:p0'], say: 'Someone has to go scavenging each month. The Hunter has a handgun, so send the Hunter.' },
    { allow: ['out:p1'], say: 'I’ll go too. You draw one card for each person, so two people means two cards.' },
    { allow: ['go'], say: 'The Farmer and Builder stay behind, because they have work to do at camp.' },
    { allow: ['ok'], say: 'We’re looking for food here. The die says how much there is.' },
    { allow: ['ok'], say: 'A 1 or 2 would be ours straight away. For 3 to 5 you flip 2 coins, and for a 6 you flip 3. If they all match, we keep it.' },
    { allow: ['ok'], say: 'They match, so the food is ours.' },
    { allow: ['ok'], say: 'Now the second card. The two boxes say what happens if the coins are the same, and if they’re different.' },
    { allow: ['ok'], say: 'Two coins again. Fingers crossed.' },
    { allow: ['p0', 'p1'], say: 'They’re different, so it goes wrong. You choose who gets hurt. At 0 hearts, a person is dead for good.' },
    { allow: ['ok'], say: 'Resting at camp heals 1 heart, for 1 healing cube.' },
    { allow: ['act:p3:build'], say: 'Everyone at camp gets one action: rest or build. A building needs 2 build actions, and the first one costs 1 brick.' },
    { allow: ['lodgings'], say: 'Each building helps in its own way. With Lodgings, resting heals you without using a healing cube.' },
    { allow: ['skill:p3'], say: 'It’s half built. Everyone also has a free skill, marked with a star, on top of their action. The Builder’s is a second build.' },
    { allow: ['lodgings'], say: 'Finish it off.' },
    { allow: ['skill:p2'], say: 'Lodgings in one month! Now use the Farmer’s free skill to get 2 more food.' },
    { allow: ['skill:p1'], say: 'My free skill takes back 1 food you’ve already used. Free skills work even while someone is out scavenging.' },
    { allow: ['end'], say: 'There’s no brick left to build with, and the Farmer doesn’t need a rest. That’s everything, so end the month.' },
  ],
  end: {
    title: 'That’s a month!',
    text: 'Now you know enough to play. A few things to watch for:',
    list: ['Low mood: that person can’t scavenge until they rest or get cheered up.', 'Attacks on camp: a building can take the whole hit for you, but then it’s gone.', 'Survivors: up to 4 can join. They eat, they fight, and they can take the place of someone who dies.', 'Month 12: IT comes. Keep at least one of your first four alive to the end, and you win.'],
  },
};
if (typeof module !== 'undefined') module.exports = { TUTORIAL };
