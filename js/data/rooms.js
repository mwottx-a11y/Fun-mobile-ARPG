// What rooms ARE. Each theme lists room recipes built from its Blender kit; js/furnish.js lays them out.
// solid: 3 = low (blocks feet, not arrows)   4 = tall (blocks both)   0 = decoration you can walk over
export const SOLID = {
  sarcophagus: 3, grave: 3, angel: 4, candelabra: 3, pew: 3, altar: 3, urn: 3, stalagmite: 4, fungus: 3, minecart: 3, barrels: 3, crates: 3, tent: 4, totem: 4, cauldron: 3,
  eggcluster: 3, cocoon: 3, webposts: 4, ribs: 3, spidereye: 3, crystals: 4, pine: 4, snowman: 3, iceblock: 3, sled: 3, brazier: 3, anvil: 3, cage: 3, pikes: 3, coalpile: 3, crucible: 3,
  spikes: 3, tesla: 3, boiler: 4, gears: 3, console: 3, lamp: 3, clock: 3, deadtree: 4, toadstools: 3, log: 3, frog: 4, witchpot: 3, crystal: 3, eyestalk: 3, tentacles: 3, obelisk: 4, arch: 4, books: 3, col: 4, boss: 4,
};
// tiles covered [w, h]; everything else is 1x1
export const FOOT = { pew: [2, 1], altar: [2, 1], webposts: [2, 1], arch: [2, 1], crucible: [1, 1], log: [2, 1] };

export const ROOMS = {
  crypt: {
    liquid: 'water', center: 'carpet', torches: 0.13, columns: true,
    recipes: [['rows', 3, { item: 'pew', focal: 'altar', side: 'candelabra' }], ['grid', 3, { item: 'grave', step: 2, jitter: 0.25 }], ['grid', 2, { item: 'sarcophagus', step: 3, center: 'carpet' }], ['ring', 2, { item: 'candelabra', n: 6, focal: 'bones' }], ['ring', 2, { item: 'angel', n: 4, center: 'carpet' }], ['moat', 2, { corner: 'candelabra' }], ['channel', 2, { item: 'urn' }]],
    wall: [['angel', 0.025], ['sarcophagus', 0.03], ['candelabra', 0.05], ['urn', 0.07], ['bones', 0.06], ['grave', 0.03]], floor: [['bones', 0.012]],
  },
  caves: {
    liquid: 'pool', center: null, torches: 0.05, columns: true,
    recipes: [['camp', 3, { item: 'tent', focal: 'cauldron', extra: ['crates', 'barrels', 'totem'] }], ['grove', 3, { items: ['fungus', 'glowcap', 'fungus', 'stalagmite'], density: 0.13 }], ['line', 2, { item: 'minecart', extra: ['crates', 'barrels'] }], ['ring', 2, { item: 'totem', n: 4, focal: 'cauldron' }], ['pools', 3, { edge: 'glowcap' }], ['channel', 2, { item: 'stalagmite' }]],
    wall: [['stalagmite', 0.09], ['fungus', 0.05], ['barrels', 0.03], ['crates', 0.03], ['glowcap', 0.07]], floor: [['pebbles', 0.05], ['glowcap', 0.012]],
  },
  nest: {
    liquid: 'acid', center: 'webfloor', torches: 0, columns: true,
    recipes: [['grid', 3, { item: 'eggcluster', step: 3, jitter: 0.5 }], ['ring', 2, { item: 'cocoon', n: 7, center: 'webfloor' }], ['grove', 2, { items: ['cocoon', 'eggcluster', 'webposts', 'puffs'], density: 0.12 }], ['ring', 2, { item: 'spidereye', n: 4, center: 'webfloor' }], ['pools', 3, { edge: 'puffs' }], ['line', 1, { item: 'ribs', extra: ['silkball', 'cocoon'] }]],
    wall: [['eggcluster', 0.08], ['cocoon', 0.06], ['puffs', 0.08], ['ribs', 0.015]], floor: [['silkball', 0.02], ['puffs', 0.012]],
  },
  frozen: {
    liquid: 'icewater', center: 'icefloor', torches: 0.06, columns: true,
    recipes: [['grove', 3, { items: ['pine', 'pine', 'snowman', 'drift'], density: 0.12 }], ['ring', 2, { item: 'iceblock', n: 6, center: 'icefloor' }], ['ring', 2, { item: 'crystals', n: 5, center: 'icefloor' }], ['pools', 3, { edge: 'drift' }], ['camp', 2, { item: 'pine', focal: 'brazier', extra: ['sled', 'snowman'] }], ['moat', 2, { corner: 'crystals' }]],
    wall: [['crystals', 0.05], ['pine', 0.05], ['drift', 0.09], ['iceblock', 0.02], ['brazier', 0.03]], floor: [['snowlumps', 0.03]],
  },
  hell: {
    liquid: 'lava', center: 'pentacle', torches: 0.07, columns: true,
    recipes: [['moat', 3, { corner: 'brazier' }], ['channel', 3, { item: 'spikes' }], ['rows', 2, { item: 'anvil', focal: 'crucible', side: 'coalpile' }], ['grid', 2, { item: 'cage', step: 3 }], ['ring', 2, { item: 'brazier', n: 5, center: 'pentacle' }], ['ring', 1, { item: 'pikes', n: 7, center: 'pentacle' }], ['pools', 2, { edge: 'cinders' }]],
    wall: [['brazier', 0.04], ['spikes', 0.07], ['pikes', 0.04], ['coalpile', 0.05], ['cage', 0.025]], floor: [['cinders', 0.04]],
  },
  storm: {
    liquid: 'shock', center: 'floorplate', torches: 0, columns: true,
    recipes: [['rows', 3, { item: 'boiler', focal: 'console', side: 'lamp' }], ['ring', 3, { item: 'tesla', n: 4, center: 'floorplate' }], ['channel', 3, { item: 'lamp' }], ['moat', 2, { corner: 'tesla' }], ['ring', 1, { item: 'clock', n: 5, center: 'floorplate' }], ['grid', 1, { item: 'gears', step: 3 }]],
    wall: [['boiler', 0.04], ['console', 0.035], ['gears', 0.04], ['crates', 0.05], ['lamp', 0.05]], floor: [['bolts', 0.03]],
  },
  swamp: {
    liquid: 'bog', center: null, torches: 0, columns: true,
    recipes: [['pools', 4, { edge: 'reeds', big: true }], ['channel', 3, { item: 'reeds' }], ['ring', 2, { item: 'toadstools', n: 7, focal: 'witchpot' }], ['grove', 3, { items: ['deadtree', 'toadstools', 'log', 'glowshroom'], density: 0.12 }], ['ring', 2, { item: 'frog', n: 4, focal: 'glowshroom' }], ['moat', 1, { corner: 'deadtree' }]],
    wall: [['reeds', 0.12], ['toadstools', 0.05], ['deadtree', 0.04], ['glowshroom', 0.07], ['log', 0.02]], floor: [['tufts', 0.08], ['glowshroom', 0.01]],
  },
  abyss: {
    liquid: 'void', center: 'runecircle', torches: 0, columns: true,
    recipes: [['island', 4, {}], ['moat', 3, { corner: 'crystal' }], ['channel', 2, { item: 'crystal' }], ['ring', 2, { item: 'eyestalk', n: 6, center: 'runecircle' }], ['ring', 2, { item: 'obelisk', n: 5, center: 'runecircle' }], ['grid', 1, { item: 'books', step: 3 }], ['grove', 2, { items: ['tentacles', 'eyestalk', 'shards', 'crystal'], density: 0.12 }], ['line', 1, { item: 'arch', extra: ['books', 'shards'] }]],
    wall: [['crystal', 0.07], ['tentacles', 0.05], ['obelisk', 0.025], ['books', 0.03], ['eyestalk', 0.025]], floor: [['shards', 0.012]],
  },
};
export const LIQUID_MAP = { water: [40, 80, 120], pool: [40, 150, 150], acid: [130, 180, 50], icewater: [60, 120, 190], lava: [230, 100, 30], shock: [50, 150, 220], bog: [70, 100, 40], void: [70, 30, 120] };
