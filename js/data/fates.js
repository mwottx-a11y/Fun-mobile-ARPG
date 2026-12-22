// Everything that makes one delve unlike the last: boons, duo boons, floor twists and door bounties.
// A delve starts when you set out (new hero, waypoint or after death) and its boons last until you fall.

// rar: 0 common, 1 rare, 2 epic. max: stack cap. mods: flat stat mods per stack (read by stats.js).
// req 'proj': only offered to classes with projectile skills. desc(n) describes the boon at n stacks.
export const BOONS = [
  { id: 'popcorn', name: 'Popcorn Finish', icon: '🍿', rar: 0, max: 4, desc: (n) => `Slain monsters have a ${15 + 15 * n}% chance to pop, blasting everything nearby. Pops can set off more pops.` },
  { id: 'bees', name: 'Pocketful of Bees', icon: '🐝', rar: 0, max: 5, desc: (n) => `Every second or so, ${n + 1} angry bees fly out and sting someone.` },
  { id: 'snowball', name: 'Snowball Effect', icon: '⛄', rar: 1, max: 3, desc: (n) => `Every kill makes you bigger and hit 2% harder, up to +${40 * n}%. Getting hit shrinks you.` },
  { id: 'chicken', name: 'Fowl Play', icon: '🐔', rar: 1, max: 4, desc: (n) => `Hits have a ${2 + 2 * n}% chance to turn a monster into a panicking chicken.` },
  { id: 'twin', name: 'Shadow Twin', icon: '👥', rar: 2, max: 3, desc: (n) => `A shadow repeats each of your attack skills a moment later for ${15 + 20 * n}% damage.` },
  { id: 'boots', name: 'Thunder Boots', icon: '👢', rar: 0, max: 4, desc: (n) => `Running builds a charge. Every dozen steps it bursts for ${80 + 60 * n}% weapon damage.` },
  { id: 'coins', name: 'Money Talks', icon: '🪙', rar: 1, max: 4, desc: (n) => `Picking up gold fires ${1 + n} homing coins at your enemies.` },
  { id: 'frostheart', name: 'Cold Shoulder', icon: '❄️', rar: 0, max: 3, desc: (n) => `When you're hurt, everything near you freezes solid. (${6 - n}s cooldown)` },
  { id: 'volatile', name: 'Volatile Brew', icon: '🧪', rar: 1, max: 3, desc: (n) => `Potions explode for ${300 + 200 * n}% weapon damage. You carry ${n} more.` },
  { id: 'party', name: 'Dead Man\'s Party', icon: '⚰️', rar: 1, max: 4, desc: (n) => `Slain monsters have a ${4 + 6 * n}% chance to rise and dance for your side.` },
  { id: 'gambler', name: 'Loaded Dice', icon: '🎲', rar: 1, max: 3, desc: (n) => `Every hit deals anywhere from 20% to ${150 + 70 * n}% damage.` },
  { id: 'clock', name: 'Borrowed Time', icon: '⏳', rar: 2, max: 3, desc: (n) => `Every ${30 - 5 * n} kills, time slows to a crawl for your enemies for 3 seconds.` },
  { id: 'rubber', name: 'Rubber Bullets', icon: '🏀', rar: 0, max: 3, req: 'proj', desc: (n) => `Your projectiles bounce off walls ${n * 2} times, hitting harder each bounce.` },
  { id: 'garlic', name: 'Garlic Breath', icon: '🧄', rar: 0, max: 5, desc: (n) => `A pungent aura wears down everything close to you for ${25 + 15 * n}% weapon damage a pulse.` },
  { id: 'overkill', name: 'Overkill', icon: '💥', rar: 1, max: 3, desc: (n) => `Damage beyond what a kill needed leaps to the ${n + 1} nearest monsters.` },
  { id: 'glass', name: 'Glass Everything', icon: '🥂', rar: 1, max: 2, mods: { dmgPct: 60, hpPct: -20 }, desc: (n) => `+${60 * n}% damage. -${20 * n}% life. Don't trip.` },
  { id: 'bigbones', name: 'Big Bones', icon: '🦴', rar: 0, max: 4, mods: { hpPct: 25, hpRegenPct: 40 }, desc: (n) => `You're ${8 * n}% larger with +${25 * n}% life and +${40 * n}% regeneration.` },
  { id: 'zoomies', name: 'Zoomies', icon: '💨', rar: 0, max: 3, mods: { moveSpd: 12 }, desc: (n) => `+${12 * n}% movement speed, and +${25 * n}% damage while moving.` },
  { id: 'zen', name: 'Statue Garden', icon: '🧘', rar: 0, max: 3, desc: (n) => `After standing still for a second: +${50 * n}% damage and quick healing.` },
  { id: 'cling', name: 'Static Cling', icon: '⚡', rar: 0, max: 4, desc: (n) => `Hits have a ${8 + 7 * n}% chance to arc lightning through three more monsters.` },
  { id: 'meteor', name: 'Wrong Place, Wrong Time', icon: '☄️', rar: 1, max: 4, desc: (n) => `Hits have a ${2 + 2 * n}% chance to drop a meteor on the victim.` },
  { id: 'saws', name: 'Unsafe Machinery', icon: '⚙️', rar: 1, max: 3, desc: (n) => `${n + 1} whirling saw blades circle you, always.` },
  { id: 'hotfoot', name: 'Hot Foot', icon: '🔥', rar: 0, max: 3, desc: (n) => `You leave burning footprints. (${20 + 15 * n}% weapon damage a tick)` },
  { id: 'fireworks', name: 'Fireworks', icon: '🎆', rar: 1, max: 3, desc: (n) => `Every ${14 - 3 * n}th hit goes off in a ring of sparks.` },
  { id: 'cheat', name: 'Cheat Death', icon: '🃏', rar: 2, max: 2, desc: (n) => `Once per floor${n > 1 ? ' (twice)' : ''}, a killing blow leaves you at half life instead.` },
  { id: 'finders', name: 'Finders Keepers', icon: '🧲', rar: 0, max: 3, mods: { mf: 50, gf: 50, pickup: 60 }, desc: (n) => `+${50 * n}% magic and gold find, bigger pickup radius, and chests hold ${n} more item${n > 1 ? 's' : ''}.` },
  { id: 'guillotine', name: 'Off With Their Heads', icon: '🪓', rar: 1, max: 3, desc: (n) => `Monsters below ${8 + 7 * n}% life die at once. Bosses don't fall for it.` },
  { id: 'encore', name: 'Encore', icon: '🎻', rar: 1, max: 3, desc: (n) => `Skills have a ${12 * n}% chance to cost nothing and be ready again at once.` },
  { id: 'bubble', name: 'Bubble Wrap', icon: '🫧', rar: 0, max: 3, desc: (n) => `A bubble pops to absorb a whole hit, then reforms in ${14 - 3 * n}s.` },
  { id: 'hole', name: 'Personal Space', icon: '🌀', rar: 1, max: 3, desc: (n) => `Every ${8 - n}s you pull everything nearby in, then squash it for ${100 + 60 * n}% weapon damage.` },
  { id: 'dragon', name: 'Pocket Dragon', icon: '🐉', rar: 2, max: 3, desc: (n) => `Something small in your pocket breathes fire at the nearest monster. (${60 + 50 * n}% weapon damage)` },
  { id: 'wild', name: 'Wild Magic', icon: '🌈', rar: 1, max: 3, desc: (n) => `Skills have a ${8 + 6 * n}% chance to also do something else entirely.` },
  { id: 'giantkiller', name: 'Pick On Someone Bigger', icon: '🏹', rar: 0, max: 3, mods: { eliteDmg: 45 }, desc: (n) => `+${45 * n}% damage to champions, elites, rivals and bosses.` },
];

// Offered only when you hold both parents. These are the build-defining ones.
export const DUOS = [
  { id: 'firebees', name: 'Bees, But On Fire', icon: '🐝🔥', needs: ['bees', 'hotfoot'], desc: () => 'Twice the bees. All of them burning.' },
  { id: 'poultry', name: 'Explosive Poultry', icon: '🐔💥', needs: ['chicken', 'popcorn'], desc: () => 'Chickens always explode when slain, for three times the blast. Twice as many chickens.' },
  { id: 'superconductor', name: 'Superconductor', icon: '❄️⚡', needs: ['cling', 'frostheart'], desc: () => 'Your arcing lightning freezes everything it touches.' },
  { id: 'jackpot', name: 'Jackpot', icon: '🎲🪙', needs: ['gambler', 'coins'], desc: () => 'One hit in twenty deals ten times damage and showers gold.' },
  { id: 'choir', name: 'The Bone Choir', icon: '⚰️🍿', needs: ['party', 'popcorn'], desc: () => 'Your risen dead hit twice as hard and explode when they fall.' },
  { id: 'doomsday', name: 'Doomsday Clock', icon: '⏳☄️', needs: ['clock', 'meteor'], desc: () => 'While time is slowed, meteors rain on everyone but you.' },
  { id: 'avalanche', name: 'Runaway Boulder', icon: '⛄💨', needs: ['snowball', 'zoomies'], desc: () => 'At full size you flatten anything you run into.' },
  { id: 'duet', name: 'Shadow Duet', icon: '👥🎻', needs: ['twin', 'encore'], desc: () => 'Your shadow repeats every skill a second time.' },
].map((d) => ({ ...d, rar: 3, max: 1, duo: true }));

export const ALL_BOONS = [...BOONS, ...DUOS];
export const boonById = (id) => ALL_BOONS.find((b) => b.id === id);
export const BOON_RARITY = [
  { name: 'Common', color: '#f4f4f4', weight: 100 }, { name: 'Rare', color: '#4a8cff', weight: 48 }, { name: 'Epic', color: '#b45cff', weight: 16 }, { name: 'Duo', color: '#ffc531', weight: 0 },
];

// Floor twists. danger 0-3 sets how good the door's bounty is. boss: also allowed on boss floors.
export const TWISTS = [
  { id: 'calm', name: 'Quiet, for once', icon: '🕯️', danger: 0, boss: true, desc: 'Nothing unusual. Suspicious.' },
  { id: 'giants', name: 'Land of Giants', icon: '🗿', danger: 2, desc: 'Fewer monsters. Much bigger monsters. Double loot.' },
  { id: 'tiny', name: 'Tiny Terrors', icon: '🐜', danger: 1, desc: 'Pocket-sized, fast, and far too many.' },
  { id: 'dark', name: 'Lights Out', icon: '🌑', danger: 2, boss: true, desc: 'Someone blew out the torches. Bring your own light.' },
  { id: 'pinata', name: 'Piñata Party', icon: '🪅', danger: 1, desc: 'Monsters are tougher, and stuffed with treasure.' },
  { id: 'glasshouse', name: 'Glass House', icon: '🥂', danger: 3, boss: true, desc: 'Everyone hits more than twice as hard. Everyone.' },
  { id: 'civilwar', name: 'Civil War', icon: '⚔️', danger: 1, desc: 'Two monster factions hate each other almost as much as you.' },
  { id: 'ice', name: 'Skating Rink', icon: '⛸️', danger: 1, boss: true, desc: 'The floor is very, very slippery.' },
  { id: 'meteors', name: 'Falling Sky', icon: '☄️', danger: 2, boss: true, desc: 'Rocks fall. They hit monsters too.' },
  { id: 'bombs', name: 'Bomb Convention', icon: '💣', danger: 2, desc: 'Half the monsters are lit fuses. Bombs hurt their friends.' },
  { id: 'hyper', name: 'Too Much Coffee', icon: '☕', danger: 2, boss: true, mods: { moveSpd: 30, atkSpd: 25, cdr: 15 }, desc: 'Absolutely everything runs faster. Including you.' },
  { id: 'bloodmoon', name: 'Blood Moon', icon: '🌕', danger: 3, mods: { xp: 75 }, desc: 'They never stop coming. +75% experience.' },
  { id: 'menagerie', name: 'The Menagerie', icon: '🎪', danger: 1, desc: 'Monsters from every corner of the dungeon, all invited.' },
  { id: 'ghosts', name: 'Now You See Them', icon: '👻', danger: 2, desc: 'Monsters are invisible until they\'re close. Watch for the eyes.' },
  { id: 'elites', name: 'Officers\' Ball', icon: '🎖️', danger: 3, desc: 'Every single pack is a champion pack.' },
  { id: 'gold', name: 'Gold Rush', icon: '💰', danger: 1, mods: { gf: 200 }, desc: 'Triple gold, and loot goblins everywhere.' },
  { id: 'haunted', name: 'Something Follows', icon: '😱', danger: 2, desc: 'It walks through walls. It cannot be killed. It is slow. Keep moving.' },
  { id: 'pinball', name: 'Pinball', icon: '🪩', danger: 1, desc: 'Your hits send monsters flying. Walls hurt them.' },
];
export const twistById = (id) => TWISTS.find((t) => t.id === id) || TWISTS[0];

// What a door promises when you reach the next stairs. min: least danger that can offer it.
export const BOUNTIES = [
  { id: 'gold', name: 'A heap of gold', icon: '💰', min: 0, weight: 10 },
  { id: 'essence', name: 'Forge essence', icon: '✦', min: 0, weight: 7 },
  { id: 'reroll', name: '2 boon rerolls', icon: '🎲', min: 0, weight: 7 },
  { id: 'potion', name: '+1 potion for this delve', icon: '🧪', min: 0, weight: 7 },
  { id: 'items', name: 'Three Rare or better items', icon: '🎁', min: 1, weight: 12 },
  { id: 'forge', name: 'A worn item upgraded twice', icon: '⚒️', min: 1, weight: 10 },
  { id: 'skill', name: 'A skill point, forever', icon: '✨', min: 2, weight: 10 },
  { id: 'boon', name: 'An extra boon', icon: '🃏', min: 2, weight: 14 },
  { id: 'legend', name: 'A Legendary item', icon: '🌟', min: 3, weight: 12 },
];
export const bountyById = (id) => BOUNTIES.find((b) => b.id === id);

export const LAYOUTS = ['rooms', 'rooms', 'citadel', 'ring', 'warren', 'expanse', 'spine'];

// Boss epithets: each gives the boss one extra trait.
export const BOSS_TRAITS = [
  { mod: 'fast', title: 'the Caffeinated' }, { mod: 'huge', title: 'the Twice-Fed' }, { mod: 'arcane', title: 'Who Read a Book Once' },
  { mod: 'summoner', title: 'the Popular' }, { mod: 'teleporter', title: 'the Uninvited' }, { mod: 'vampiric', title: 'the Thirsty' },
  { mod: 'frozen', title: 'of the Cold Hands' }, { mod: 'berserk', title: 'the Sore Loser' }, { mod: 'molten', title: 'the Indigestible' },
];
export const RIVAL_TITLES = ['the Unpaid', 'the Second-Best', 'the Overconfident', 'of the Borrowed Sword', 'the Loud', 'the Technically Undefeated', 'the Lost', 'Who Was Here First'];
export const RIVAL_LINES = ['This dungeon is MINE.', 'I saw that chest first!', 'Nice hat. I\'ll take it.', 'Hand over the loot.', 'I\'ve been practising!'];
export const ALLY_LINES = ['Mind if I tag along?', 'Finally, a friendly face!', 'I\'ll hold the torch. You hold the monsters.', 'Oh good, a professional.'];

// Fine print on fiendish contracts. Lasts until the delve ends.
export const CURSES = [
  { id: 'frail', name: 'Paper Skin', icon: '📜', mods: { hpPct: -20 }, desc: '-20% life' },
  { id: 'heavy', name: 'Lead Socks', icon: '🧦', mods: { moveSpd: -12 }, desc: '-12% movement speed' },
  { id: 'butter', name: 'Butterfingers', icon: '🧈', potions: -2, desc: 'You carry 2 fewer potions' },
  { id: 'loud', name: 'Squeaky Shoes', icon: '📢', desc: 'Hunting packs find you twice as often' },
  { id: 'dull', name: 'Foggy Head', icon: '🌫️', mods: { manaRegenPct: -35 }, desc: '-35% mana regeneration' },
  { id: 'marked', name: 'Famous', icon: '🎯', desc: 'Champion and elite packs appear twice as often' },
];
export const curseById = (id) => CURSES.find((c) => c.id === id);

const OF_A = ['Damp', 'Regrettable', 'Borrowed', 'Unlicensed', 'Suspicious', 'Seventeen', 'Loose', 'Haunted', 'Second-Hand', 'Enormous', 'Overdue', 'Slightly Cursed', 'Unpaid', 'Furious', 'Forbidden', 'Lukewarm'];
const OF_B = ['Socks', 'Geese', 'Promises', 'Teeth', 'Lanterns', 'Turnips', 'Decisions', 'Spoons', 'Ladders', 'Candles', 'Hats', 'Invoices', 'Trousers', 'Bells', 'Omens', 'Soup'];
export const delveName = () => `The Delve of ${OF_A[Math.floor(Math.random() * OF_A.length)]} ${OF_B[Math.floor(Math.random() * OF_B.length)]}`;

// Flat stat mods the current delve gives a hero (boons, floor twist, curses).
export function delveMods(hero, add) {
  const d = hero.delve;
  if (!d) return;
  for (const id in d.boons) { const b = boonById(id); if (b && b.mods) add(b.mods, d.boons[id]); }
  for (const id of d.curses || []) { const c = curseById(id); if (c && c.mods) add(c.mods); }
  const t = d.now && twistById(d.now.twist);
  if (t && t.mods) add(t.mods);
}
