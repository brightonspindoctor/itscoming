// The tutorial: month 1 of a real game with a fixed shuffle, played one marked tap at a time, in turn order.
// Each step answers one question from the engine: allow is what can be tapped, say is the Teacher's tip.
// A step with next has no question of its own. It shows its tip with a Next button.
// turn is the step's place in TURN (data.js), which the tip shows as "Step 4 of 9".
// The shuffle was picked so the cards fit the tips. If a rule or a card changes, run "node tutorial_test.js"
// from the folder above; "node tutorial_test.js find" looks for a new seed.
const TUTORIAL = {
  seed: 14092,
  team: ['hunter', 'teacher', 'farmer', 'builder'], // p0 to p3 below
  steps: [
    { turn: 1, next: true, say: 'Every month starts with food. Each person eats 1 food cube, so the four of us just used 4.' },
    { turn: 2, allow: ['ok'], say: 'Now roll the boon die. You pull that many cubes from the bag: green is food, red heals and brown is a brick.' },
    { turn: 3, allow: ['ok'], say: 'Next comes an event card. Some help you and some don’t.' },
    { turn: 3, allow: ['p2'], say: 'This one hurts. Two people’s moods go low, and you choose who. Pick the Farmer.' },
    { turn: 3, allow: ['p3'], say: 'And the Builder. They’re staying at camp this month, so it matters less.' },
    { turn: 3, allow: ['ok'], say: 'We’ll sort out those moods later in the month.' },
    { turn: 4, allow: ['out:p0'], say: 'Someone has to go scavenging each month. The Hunter has a handgun, so send the Hunter.' },
    { turn: 4, allow: ['out:p1'], say: 'I’ll go too. You draw one card for each person, so two people means two cards.' },
    { turn: 4, allow: ['go'], say: 'The Farmer and Builder can’t come, because a low mood stops you scavenging.' },
    { turn: 4, allow: ['ok'], say: 'Each card has two steps. First you roll the die to see how many you find. Then you flip coins to see if they help or hurt you.' },
    { turn: 4, allow: ['ok'], say: 'Now flip: the same helps us, different hurts us. It’s 2 coins for a 3, 4 or 5, and 3 coins for a 6. A 1 or 2 is ours without a flip.' },
    { turn: 4, allow: ['ok'], say: 'Both coins are the same, so the food is ours.' },
    { turn: 4, allow: ['ok'], say: 'Now the second card. Roll first.' },
    { turn: 4, allow: ['ok'], say: 'Then flip to see if it helps or hurts us.' },
    { turn: 5, allow: ['attack'], say: 'The coins are different, so we have to fight. Add up our weapons: two handguns, 2 damage each, make 4. You always hit first.' },
    { turn: 5, allow: ['ok'], say: 'We beat them all, so nobody got hurt. Each one left standing would have done 1 damage to us.' },
    { turn: 6, allow: ['act:p3:build'], say: 'Everyone at camp gets one action. The Builder can build. A building costs 1 brick and needs 2 build actions.' },
    { turn: 6, allow: ['lodgings'], say: 'Each building helps in its own way. With Lodgings, resting heals you without using a healing cube.' },
    { turn: 6, allow: ['skill:p3'], say: 'It’s half built. Most people also have a free skill, marked with a star, on top of their action. The Builder’s is a second build.' },
    { turn: 6, allow: ['lodgings'], say: 'Finish it off.' },
    { turn: 7, next: true, say: 'Now check moods. The Farmer and Builder are still low, so they can’t scavenge. Resting fixes that. So do the Joker and the Common room.' },
    { turn: 8, allow: ['act:p2:rest'], say: 'The Farmer hasn’t used their action, so let them rest. Resting makes your mood high, and heals 1 if you’re hurt.' },
    { turn: 8, allow: ['skill:p2'], say: 'The Farmer still has a free skill, so take 2 more food.' },
    { turn: 9, next: true, say: 'Nobody died this month. If one of us dies, a Survivor can take our place. They train for 3 months, or 2 with a Teacher in camp.' },
    { turn: 9, allow: ['end'], say: 'That’s all nine steps. End the month, and it starts again with food.' },
  ],
  end: {
    title: 'That’s a month!',
    text: 'Now you know enough to play. A few things to watch for:',
    list: ['Fall and winter: an event hits at the end of the month, while your scavengers are still out.', 'Attacks on camp: a building can take the whole hit for you, but then it’s gone.', 'Survivors: up to 4 can join you. They eat and they fight.', 'Month 12: IT comes. Keep at least one of your first four alive to the end, and you win.'],
  },
};
if (typeof module !== 'undefined') module.exports = { TUTORIAL };
