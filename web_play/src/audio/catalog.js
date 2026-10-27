// ============================================================================
// Grand Theft Argon - Audio & Radio Catalog
// ============================================================================

export const WEAPON_CATALOG = [
  {
    id: 'fists',
    aliases: ['fists', 'unarmed', 'brass_knuckles', 'knuckles', 'melee', 'fist'],
    name: 'BRASS KNUCKLES',
    shortName: 'KNUCKLES',
    defaultAmmo: '∞',
    slot: 0,
    sfx: 'melee',
  },
  {
    id: 'katana',
    aliases: ['katana', 'sword', 'blade'],
    name: 'ARGON KATANA',
    shortName: 'KATANA',
    defaultAmmo: '∞',
    slot: 1,
    sfx: 'katana',
  },
  {
    id: 'stun_baton',
    aliases: ['stun_baton', 'baton', 'taser', 'shock_baton'],
    name: 'NEON SHOCK BATON',
    shortName: 'SHOCK BATON',
    defaultAmmo: '∞',
    slot: 2,
    sfx: 'stun_baton',
  },
  {
    id: 'revolver',
    aliases: ['revolver', 'pistol', 'python', 'colt', 'handgun', 'magnum'],
    name: 'COLT PYTHON .357',
    shortName: 'PYTHON .357',
    defaultAmmo: '144-6',
    slot: 3,
    sfx: 'revolver',
  },
  {
    id: 'mac10',
    aliases: ['mac10', 'smg', 'uzi', 'micro_smg', 'mac-10', 'submachine'],
    name: 'MAC-10 MICRO-SMG',
    shortName: 'MAC-10',
    defaultAmmo: '580-0',
    slot: 4,
    sfx: 'mac10',
  },
  {
    id: 'shotgun',
    aliases: ['shotgun', 'stubby', 'pump', 'sawed_off'],
    name: 'STUBBY SHOTGUN',
    shortName: 'SHOTGUN',
    defaultAmmo: '64-2',
    slot: 5,
    sfx: 'shotgun',
  },
  {
    id: 'm16',
    aliases: ['m16', 'rifle', 'assault_rifle', 'ar15', 'carbine'],
    name: 'M16 ASSAULT RIFLE',
    shortName: 'M16 RIFLE',
    defaultAmmo: '601-2',
    slot: 6,
    sfx: 'm16',
  },
  {
    id: 'flamethrower',
    aliases: ['flamethrower', 'flame', 'burner'],
    name: 'FLAMETHROWER',
    shortName: 'FLAMER',
    defaultAmmo: '250-0',
    slot: 7,
    sfx: 'flamethrower',
  },
  {
    id: 'rpg',
    aliases: ['rpg', 'rocket', 'rocket_launcher', 'bazooka', 'RPG'],
    name: 'RPG-7 LAUNCHER',
    shortName: 'RPG-7',
    defaultAmmo: '12-1',
    slot: 8,
    sfx: 'rpg',
  },
];

export const RADIO_STATIONS = [
  {
    id: 'wave_103',
    name: 'WAVE 103',
    genre: '80s Synth-Pop & New Wave',
    src: './assets/audio/radio/wave_103.mp3',
    djIntro: 'dj_wave_intro',
    color: '#00f0ff',
    bpm: 118,
    rootNote: 220, // A3
    chordProg: [0, 8, 3, 10], // Am - F - C - G
  },
  {
    id: 'flash_fm',
    name: 'FLASH FM',
    genre: 'Upbeat 80s Dance Pop',
    src: './assets/audio/radio/flash_fm.mp3',
    djIntro: 'dj_flash_intro',
    color: '#ff2a85',
    bpm: 126,
    rootNote: 261.63, // C4
    chordProg: [0, 5, 9, 7], // C - F - Am - G
  },
  {
    id: 'emotion_983',
    name: 'EMOTION 98.3',
    genre: 'Sunset Power Ballads',
    src: './assets/audio/radio/emotion_983.mp3',
    djIntro: null,
    color: '#ffb800',
    bpm: 92,
    rootNote: 196.0, // G3
    chordProg: [0, 9, 5, 7], // G - Em - C - D
  },
  {
    id: 'v_rock',
    name: 'V-ROCK',
    genre: 'Hard Rock & Heavy Metal',
    src: './assets/audio/radio/v_rock.mp3',
    djIntro: null,
    color: '#ff3b30',
    bpm: 142,
    rootNote: 164.81, // E3
    chordProg: [0, 3, 5, 7], // E5 - G5 - A5 - B5
  },
  {
    id: 'off',
    name: 'RADIO OFF',
    genre: 'ACPD Scanner Only',
    src: null,
    djIntro: null,
    color: '#8e99ad',
    bpm: 0,
    rootNote: 0,
    chordProg: [0],
  },
];

export const VOICE_CLIPS = {
  protag_carjack: {
    file: 'protag_carjack_01',
    speaker: 'RICO',
    subtitle: 'Step out of the car, pal. I need these keys more than you do.',
    isDispatch: false,
    category: 'protag',
  },
  protag_carjack_01: {
    file: 'protag_carjack_01',
    speaker: 'RICO',
    subtitle: 'Step out of the car, pal. I need these keys more than you do.',
    isDispatch: false,
    category: 'protag',
  },
  protag_carjack_02: {
    file: 'protag_carjack_02',
    speaker: 'RICO',
    subtitle: 'Nice ride. Take a walk down Ocean Drive while I borrow the wheel.',
    isDispatch: false,
    category: 'protag',
  },
  protag_carjack_03: {
    file: 'protag_carjack_03',
    speaker: 'RICO',
    subtitle: "Don't play hero. Step onto the curb and nobody gets hurt.",
    isDispatch: false,
    category: 'protag',
  },
  protag_carjack_04: {
    file: 'protag_carjack_04',
    speaker: 'RICO',
    subtitle: 'Consider this vehicle requisitioned for Argon City business.',
    isDispatch: false,
    category: 'protag',
  },
  protag_takedown: {
    file: 'protag_takedown_01',
    speaker: 'RICO',
    subtitle: "That's one less ACPD cruiser on my tail.",
    isDispatch: false,
    category: 'protag',
  },
  protag_takedown_01: {
    file: 'protag_takedown_01',
    speaker: 'RICO',
    subtitle: "That's one less ACPD cruiser on my tail.",
    isDispatch: false,
    category: 'protag',
  },
  protag_takedown_02: {
    file: 'protag_takedown_02',
    speaker: 'RICO',
    subtitle: 'Tell Metro Squad to send a tow truck to Ocean Beach.',
    isDispatch: false,
    category: 'protag',
  },
  protag_takedown_03: {
    file: 'protag_takedown_03',
    speaker: 'RICO',
    subtitle: "Cops can't hold a line in the corners. Stay in the rearview.",
    isDispatch: false,
    category: 'protag',
  },
  protag_takedown_04: {
    file: 'protag_takedown_04',
    speaker: 'RICO',
    subtitle: 'Scrap metal. Keep sending patrol cars if you want the fleet wrecked.',
    isDispatch: false,
    category: 'protag',
  },
  protag_escape: {
    file: 'protag_escape_01',
    speaker: 'RICO',
    subtitle: "Lost 'em in the neon. Heat's off, back to business.",
    isDispatch: false,
    category: 'protag',
  },
  protag_escape_01: {
    file: 'protag_escape_01',
    speaker: 'RICO',
    subtitle: "Lost 'em in the neon. Heat's off, back to business.",
    isDispatch: false,
    category: 'protag',
  },
  protag_escape_02: {
    file: 'protag_escape_02',
    speaker: 'RICO',
    subtitle: 'ACPD is chasing ghosts now. Clear roads ahead.',
    isDispatch: false,
    category: 'protag',
  },
  protag_deal: {
    file: 'protag_deal_01',
    speaker: 'RICO',
    subtitle: 'Pure Starfish Island merchandise. Count the bills and keep it quiet.',
    isDispatch: false,
    category: 'protag',
  },
  protag_deal_01: {
    file: 'protag_deal_01',
    speaker: 'RICO',
    subtitle: 'Pure Starfish Island merchandise. Count the bills and keep it quiet.',
    isDispatch: false,
    category: 'protag',
  },
  protag_deal_02: {
    file: 'protag_deal_02',
    speaker: 'RICO',
    subtitle: 'Clean weight, clean cash. Pleasure doing business in Argon City.',
    isDispatch: false,
    category: 'protag',
  },
  protag_rampage: {
    file: 'protag_rampage_01',
    speaker: 'RICO',
    subtitle: 'You picked the wrong boulevard to start a war.',
    isDispatch: false,
    category: 'protag',
  },
  protag_rampage_01: {
    file: 'protag_rampage_01',
    speaker: 'RICO',
    subtitle: 'You picked the wrong boulevard to start a war.',
    isDispatch: false,
    category: 'protag',
  },
  protag_rampage_02: {
    file: 'protag_rampage_02',
    speaker: 'RICO',
    subtitle: "Lock and load. Let's clear out this turf once and for all.",
    isDispatch: false,
    category: 'protag',
  },
  cartel_taunt: {
    file: 'cartel_taunt',
    speaker: 'CARTEL',
    subtitle: 'You stepped on Diaz turf! Light him up!',
    isDispatch: false,
  },
  dispatch_ocean_drive: {
    file: 'dispatch_ocean_drive',
    speaker: 'ACPD DISPATCH',
    subtitle: '[10-31] All units: suspect tearing down Ocean Drive!',
    isDispatch: true,
  },
  dispatch_swat: {
    file: 'dispatch_swat',
    speaker: 'ACPD DISPATCH',
    subtitle: '[CODE 3] Deploy ACPD Enforcers & roadblocks immediately!',
    isDispatch: true,
  },
  dispatch_boat: {
    file: 'dispatch_boat',
    speaker: 'ACPD DISPATCH',
    subtitle: '[MARINE 1] Suspect watercraft high-speed in Argon Bay!',
    isDispatch: true,
  },
  dj_flash_intro: {
    file: 'dj_flash_intro',
    speaker: 'TONI (FLASH FM)',
    subtitle: '♪ You are locked into Flash FM — music for the 80s generation!',
    isDispatch: false,
  },
  dj_wave_intro: {
    file: 'dj_wave_intro',
    speaker: 'ADAM FIRST (WAVE 103)',
    subtitle: '♪ Wave 103 — where Argon City catches the new wave!',
    isDispatch: false,
  },
  // Ambient Pass-By Street Chatter (ped_chat_01..ped_chat_06 + alias ped_chat)
  ped_chat: {
    file: 'ped_chat_01',
    speaker: 'WALL ST YUPPIE',
    subtitle: "Buy synthetic, dump savings and loans! Look pal, I'm closing a million-dollar condo on my Motorola brick phone!",
    isDispatch: false,
    category: 'ped_chat',
  },
  ped_chat_01: {
    file: 'ped_chat_01',
    speaker: 'WALL ST YUPPIE',
    subtitle: "Buy synthetic, dump savings and loans! Look pal, I'm closing a million-dollar condo on my Motorola brick phone!",
    isDispatch: false,
    category: 'ped_chat',
  },
  ped_chat_02: {
    file: 'ped_chat_02',
    speaker: 'MIAMI LOCAL',
    subtitle: "Everyone who's anyone is heading to the Malibu Club tonight. If you're not wearing pastel linen, don't even bother!",
    isDispatch: false,
    category: 'ped_chat',
  },
  ped_chat_03: {
    file: 'ped_chat_03',
    speaker: 'MIAMI LOCAL',
    subtitle: 'Two cafecitos and a crate of Cohibas, hermano. Best afternoon on Ocean Drive if the Metro Squad stays away.',
    isDispatch: false,
    category: 'ped_chat',
  },
  ped_chat_04: {
    file: 'ped_chat_04',
    speaker: 'BEACH SKATER',
    subtitle: "Fresh batteries in the Walkman and Flash FM on the dial—nobody's ruining my Ocean Beach groove today!",
    isDispatch: false,
    category: 'ped_chat',
  },
  ped_chat_05: {
    file: 'ped_chat_05',
    speaker: 'MIAMI LOCAL',
    subtitle: "Another day in paradise... eighty-eight degrees in the shade and every tourist thinks they're on Argon Nights.",
    isDispatch: false,
    category: 'ped_chat',
  },
  ped_chat_06: {
    file: 'ped_chat_06',
    speaker: 'WALL ST YUPPIE',
    subtitle: 'My husband parked his yacht at the Marina and bought two Italian sports cars before breakfast. Only in Argon City!',
    isDispatch: false,
    category: 'ped_chat',
  },
  // Startled / Sidewalk Dodge (ped_panic_01..ped_panic_03 + alias ped_panic)
  ped_panic: {
    file: 'ped_panic_01',
    speaker: 'BEACH SKATER',
    subtitle: 'Watch the sidewalk, maniac! You almost clipped my neon rollerblades!',
    isDispatch: false,
    category: 'ped_panic',
  },
  ped_panic_01: {
    file: 'ped_panic_01',
    speaker: 'BEACH SKATER',
    subtitle: 'Watch the sidewalk, maniac! You almost clipped my neon rollerblades!',
    isDispatch: false,
    category: 'ped_panic',
  },
  ped_panic_02: {
    file: 'ped_panic_02',
    speaker: 'MIAMI LOCAL',
    subtitle: 'Are you out of your mind?! This is an Art Deco promenade, not the Daytona Five Hundred!',
    isDispatch: false,
    category: 'ped_panic',
  },
  ped_panic_03: {
    file: 'ped_panic_03',
    speaker: 'WALL ST YUPPIE',
    subtitle: 'Easy on the throttle, pal! Somebody call ACPD before he flattens the whole boulevard!',
    isDispatch: false,
    category: 'ped_panic',
  },
  // Bumped / Carjacked / Insult (ped_insult_01..ped_insult_03 + alias ped_insult)
  ped_insult: {
    file: 'ped_insult_01',
    speaker: 'WALL ST YUPPIE',
    subtitle: 'Hey! Watch the Italian linen suit, pal! Do you have any idea what dry cleaning costs on Ocean Beach?!',
    isDispatch: false,
    category: 'ped_insult',
  },
  ped_insult_01: {
    file: 'ped_insult_01',
    speaker: 'WALL ST YUPPIE',
    subtitle: 'Hey! Watch the Italian linen suit, pal! Do you have any idea what dry cleaning costs on Ocean Beach?!',
    isDispatch: false,
    category: 'ped_insult',
  },
  ped_insult_02: {
    file: 'ped_insult_02',
    speaker: 'MIAMI LOCAL',
    subtitle: "Hey, watch the paint job, amigo! That's a classic V8 you're messing with!",
    isDispatch: false,
    category: 'ped_insult',
  },
  ped_insult_03: {
    file: 'ped_insult_03',
    speaker: 'WALL ST YUPPIE',
    subtitle: 'He just yanked me right out of my leased convertible! My designer sunglasses are still on the dash!',
    isDispatch: false,
    category: 'ped_insult',
  },
};

export const VOICE_CATEGORY_POOLS = {
  protag_carjack: ['protag_carjack_01', 'protag_carjack_02', 'protag_carjack_03', 'protag_carjack_04'],
  protag_takedown: ['protag_takedown_01', 'protag_takedown_02', 'protag_takedown_03', 'protag_takedown_04'],
  protag_escape: ['protag_escape_01', 'protag_escape_02'],
  protag_deal: ['protag_deal_01', 'protag_deal_02'],
  protag_rampage: ['protag_rampage_01', 'protag_rampage_02'],
  ped_chat: ['ped_chat_01', 'ped_chat_02', 'ped_chat_03', 'ped_chat_04', 'ped_chat_05', 'ped_chat_06'],
  ped_panic: ['ped_panic_01', 'ped_panic_02', 'ped_panic_03'],
  ped_insult: ['ped_insult_01', 'ped_insult_02', 'ped_insult_03'],
};

// Default Argon City map layout for the Grand Theft Argon circular radar minimap
const DEFAULT_CITY_BLOCKS = [
  // Ocean Beach (East Island)
  { x: 68, z: -135, w: 32, d: 44, district: 'OCEAN BEACH' },
  { x: 68, z: -75, w: 32, d: 46, district: 'OCEAN BEACH' },
  { x: 68, z: -15, w: 32, d: 46, district: 'OCEAN BEACH' },
  { x: 68, z: 45, w: 32, d: 46, district: 'OCEAN BEACH' },
  { x: 68, z: 105, w: 32, d: 46, district: 'OCEAN BEACH' },
  { x: 24, z: -135, w: 30, d: 44, district: 'WASHINGTON BEACH' },
  { x: 24, z: -75, w: 30, d: 46, district: 'WASHINGTON BEACH' },
  { x: 24, z: -15, w: 30, d: 46, district: 'OCEAN BEACH' },
  { x: 24, z: 45, w: 30, d: 46, district: 'OCEAN BEACH' },
  { x: 24, z: 105, w: 30, d: 46, district: 'OCEAN BEACH' },
  // Starfish Island (Center Mansion Island)
  { x: -25, z: -20, w: 34, d: 28, district: 'STARFISH ISLAND' },
  { x: -25, z: 22, w: 34, d: 26, district: 'STARFISH ISLAND' },
  // Little Haiti & Argon Port Marina (West Mainland)
  { x: -78, z: -135, w: 34, d: 44, district: 'LITTLE HAITI' },
  { x: -78, z: -75, w: 34, d: 46, district: 'LITTLE HAITI' },
  { x: -78, z: -15, w: 34, d: 46, district: 'LITTLE HAITI' },
  { x: -78, z: 45, w: 34, d: 46, district: 'ARGON PORT MARINA' },
  { x: -78, z: 105, w: 34, d: 46, district: 'ARGON PORT MARINA' },
  { x: -124, z: -135, w: 34, d: 44, district: 'LITTLE HAITI' },
  { x: -124, z: -75, w: 34, d: 46, district: 'LITTLE HAITI' },
  { x: -124, z: -15, w: 34, d: 46, district: 'LITTLE HAITI' },
  { x: -124, z: 45, w: 34, d: 46, district: 'ARGON PORT MARINA' },
  { x: -124, z: 105, w: 34, d: 46, district: 'ARGON PORT MARINA' },
];

const DEFAULT_BRIDGES = [
  { x: -2, z: 0, w: 24, d: 14 },
  { x: -51, z: 0, w: 24, d: 14 },
  { x: -26, z: -95, w: 68, d: 12 },
  { x: -26, z: 95, w: 68, d: 12 },
];

const DEFAULT_POIS = {
  safehouses: [
    { x: 74, z: 48, label: 'Ocean View Safehouse' },
    { x: -25, z: -18, label: 'Starfish Estate' },
  ],
  gasStations: [
    { x: 26, z: -18, label: 'Ocean Gas & Pay-Spray' },
    { x: -76, z: 42, label: 'Little Haiti Fuel' },
  ],
  dealers: [
    { x: 32, z: -68, label: 'Kurt (Synth Runner)' },
    { x: 62, z: 98, label: 'Rico (Pier Contact)' },
    { x: -22, z: 24, label: 'Marco (Island Dealer)' },
    { x: -82, z: -64, label: 'Zoe (Haiti Contact)' },
  ],
  rampages: [
    { x: 84, z: -12, label: 'Ocean Drive Rampage' },
    { x: -72, z: -12, label: 'Boulevard Rampage' },
  ],
};
