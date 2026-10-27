import { RADIO_STATIONS } from '../audio/catalog.js';
import * as THREE from '../../assets/vendor/three.module.js';

/**
 * Grand Theft Argon: Argon City Stories / Grand Theft Argon (1986)
 * Mini-Games, 1986 Pocket Pager/PDA & Black Market Contraband Economy System
 *
 * Implements:
 * 1. Three Interactive Grand Theft Argon Contextual Canvas Mini-Games (#vc-minigame-modal):
 *    - Hotwiring 80s Exotics (3-stage: Unscrew Column -> Strip & Twist Wires -> Bridge Starter Fuse / Turn Screwdriver)
 *    - Gas Station Molotov Assembly at ARGON GAS '86 (2-stage: Pump High-Octane Fuel -> Stuff Pastel Bandana Wicks & Flick Lighter)
 *    - Dumpster Diving & Beach Cooler Stash Search (Flip Lid -> Drag Aside Trash/Ice/Coconuts -> Collect Hidden Loot)
 * 2. 1986 Argon City Pocket Terminal & Motorola Beeper Pager (#vc-pda-modal):
 *    - Tab 1: Pager Tips & Hotspots ("59" unread yellow envelope messages, Fire Sales, Kingpin Surges, GPS Waypoint setter)
 *    - Tab 2: Contraband Market Matrix (6 1980s commodities, Buy Low / Sell High, local vs. avg prices, ACPD Sting risk)
 *    - Tab 3: Starfish Island Safehouse Stash (transfer between 50-unit mobile briefcase & 500-unit Mansion Vault)
 *    - Tab 4: Argon City Rampages & Challenges Launcher (instant trigger or waypoint to 3D skull markers)
 * 3. 1980s Argon City Rampage Challenges & Grand Theft Argon Combo Chain Multipliers:
 *    - 3 rotating neon-magenta 3D Skull Markers + 90s timer + 2X..5X VICE KINGPIN combo chain multiplier
 */

const COMMODITIES = [
  {
    id: 'miami_snow',
    name: 'Miami Snow',
    unit: 'Kilo Brick',
    icon: '❄️',
    basePrice: 1800,
    minPrice: 650,
    maxPrice: 4400,
    color: '#00f6ff',
    desc: 'High-purity Starfish Cayo powder smuggled via fast cigarette boats.'
  },
  {
    id: 'starfish_dust',
    name: 'Starfish Dust',
    unit: 'Neon Vial',
    icon: '✨',
    basePrice: 950,
    minPrice: 340,
    maxPrice: 2400,
    color: '#ff2a9d',
    desc: 'Ocean Drive nightclub favorite; surges every midnight along the strip.'
  },
  {
    id: 'voodoo_herb',
    name: 'Haitian Voodoo Herb',
    unit: 'Pressed Bale',
    icon: '🌿',
    basePrice: 420,
    minPrice: 150,
    maxPrice: 1150,
    color: '#39ff14',
    desc: 'Aromatic Little Haiti botanical bundles cured in Auntie Poulet’s compound.'
  },
  {
    id: 'synth_tabs',
    name: 'Vice Synth-Tabs',
    unit: 'Chrome Blister',
    icon: '💊',
    basePrice: 620,
    minPrice: 220,
    maxPrice: 1650,
    color: '#bd00ff',
    desc: '80s synth-wave club tablets pressed behind Washington Beach arcades.'
  },
  {
    id: 'cohiba_crates',
    name: 'Cuban Cohiba Crates',
    unit: 'Cedar Box',
    icon: '🚬',
    basePrice: 310,
    minPrice: 110,
    maxPrice: 820,
    color: '#ff9e00',
    desc: 'Embargo-run Havana reserve cigars prized by Little Havana bosses.'
  },
  {
    id: 'gold_bullion',
    name: 'Smuggled Gold Bullion',
    unit: 'Stamped Ingot',
    icon: '🪙',
    basePrice: 2600,
    minPrice: 1050,
    maxPrice: 5900,
    color: '#ffe600',
    desc: 'Untraceable Cortez syndicate Krugerrands & bullion bars.'
  }
];

const DEALERS = [
  {
    id: 'dealer_ocean_beach',
    name: 'Rico’s Marina Dock',
    contact: 'Colonel Cortez’s Lieutenant',
    district: 'Ocean Beach',
    x: 52,
    z: 38,
    surveillance: 0.14,
    surveillanceLabel: 'LOW (14%)',
    specialtyLow: 'cohiba_crates',
    specialtyHigh: 'starfish_dust',
    color: '#00f6ff'
  },
  {
    id: 'dealer_washington',
    name: 'Neon Strip Backlot',
    contact: 'Ken Rosenberg’s Runner',
    district: 'Washington Beach',
    x: 46,
    z: -12,
    surveillance: 0.28,
    surveillanceLabel: 'HIGH (28% ACPD METRO)',
    specialtyLow: 'synth_tabs',
    specialtyHigh: 'miami_snow',
    color: '#ff2a9d'
  },
  {
    id: 'dealer_starfish',
    name: 'Starfish Cabana Dock',
    contact: 'Ricardo Diaz’s Broker',
    district: 'Starfish Island',
    x: -16,
    z: 10,
    surveillance: 0.10,
    surveillanceLabel: 'MINIMAL (10%)',
    specialtyLow: 'gold_bullion',
    specialtyHigh: 'gold_bullion',
    color: '#ffe600'
  },
  {
    id: 'dealer_little_haiti',
    name: 'Poulet’s Courtyard',
    contact: 'Auntie Poulet’s Scout',
    district: 'Little Haiti',
    x: -106,
    z: -36,
    surveillance: 0.18,
    surveillanceLabel: 'MODERATE (18%)',
    specialtyLow: 'voodoo_herb',
    specialtyHigh: 'synth_tabs',
    color: '#39ff14'
  },
  {
    id: 'dealer_little_havana',
    name: 'Umberto’s Bodega Alley',
    contact: 'Umberto Robina’s Crew',
    district: 'Little Havana',
    x: -106,
    z: 32,
    surveillance: 0.22,
    surveillanceLabel: 'ELEVATED (22%)',
    specialtyLow: 'miami_snow',
    specialtyHigh: 'cohiba_crates',
    color: '#ff9e00'
  }
];

const STASH_SPOTS = [
  {
    id: 'stash_haiti_motel',
    type: 'dumpster',
    name: 'Little Haiti Motel Dumpster',
    district: 'Little Haiti',
    x: -124,
    z: -29
  },
  {
    id: 'stash_havana_backlot',
    type: 'dumpster',
    name: 'Calle Ocho Cafe Dumpster',
    district: 'Little Havana',
    x: -124,
    z: 18
  },
  {
    id: 'stash_ocean_cooler',
    type: 'beach_stash',
    name: 'Ocean Beach Buried Cooler',
    district: 'Ocean Beach',
    x: 106,
    z: 18
  },
  {
    id: 'stash_washington_cooler',
    type: 'beach_stash',
    name: 'North Lifeguard Dune Cooler',
    district: 'Washington Beach',
    x: 106,
    z: -24
  }
];

const RAMPAGE_DEFS = {
  neon_arcade_blitz: {
    id: 'neon_arcade_blitz',
    title: 'OCEAN DRIVE TURBO BLITZ',
    subtitle: 'Take down 12 Syndicate Enforcers along Ocean Beach in 90s!',
    district: 'Ocean Beach Promenade',
    x: 90.5,
    z: -12,
    target: 12,
    duration: 90.0,
    rewardCash: 5000,
    weaponGrant: 'mac10',
    acceptsTypes: ['kill', 'melee', 'any'],
    color: '#ff006e'
  },
  molotov_mayhem: {
    id: 'molotov_mayhem',
    title: 'MOLOTOV MAYHEM',
    subtitle: 'Torch 10 Gangsters & Rides with Molotovs & MAC-10 in 90s!',
    district: 'Little Haiti Boulevard',
    x: -106.5,
    z: -22,
    target: 10,
    duration: 90.0,
    rewardCash: 5000,
    weaponGrant: 'molotov',
    acceptsTypes: ['kill', 'vehicle', 'molotov', 'explosion', 'any'],
    color: '#ff7b00'
  },
  vcpd_demolition: {
    id: 'vcpd_demolition',
    title: 'ACPD TAKEDOWN DERBY',
    subtitle: 'Wreck 4 Pursuing Police Cruisers & Enforcers in 90s!',
    district: 'Starfish Causeway',
    x: -18,
    z: -6,
    target: 4,
    duration: 90.0,
    rewardCash: 6500,
    weaponGrant: 'python',
    acceptsTypes: ['police_vehicle', 'vehicle', 'kill', 'explosion', 'any'],
    color: '#00f6ff'
  }
};
Object.defineProperty(RAMPAGE_DEFS, 'chainsaw_carnage', {
  value: RAMPAGE_DEFS.neon_arcade_blitz,
  enumerable: false
});

const COMBO_LABELS = [
  '',
  '1X HIT',
  '2X CHAIN!',
  '3X CHAIN!',
  '4X WICKED!',
  '5X OUTRUN!',
  'VICE KINGPIN!'
];

const TIKI_PACKAGE_DEFS = [
  {
    id: 'tiki_ocean_promenade',
    name: 'Ocean Drive Beach Promenade',
    district: 'Ocean Beach',
    x: 90.2,
    z: -28.0,
    hint: 'Right along the neon palm boardwalk near player start!'
  },
  {
    id: 'tiki_synth_studio',
    name: "Ocean Drive '86 Synth Studio",
    district: 'Ocean Beach',
    x: 54.5,
    z: 4.5,
    hint: 'Outside the glowing 1986 analog synthesizer studio on Ocean Beach!'
  },
  {
    id: 'tiki_seaplane_pier',
    name: 'Ocean Beach Seaplane Charter Pad',
    district: 'Ocean Beach Pier',
    x: 112.0,
    z: -22.0,
    hint: 'Floating dock beside the Skimmer Dodo Seaplane!'
  },
  {
    id: 'tiki_malibu_club',
    name: 'The Malibu Club VIP Entrance',
    district: 'Washington Beach',
    x: 70.0,
    z: -115.0,
    hint: 'Under the neon pink palm arches of The Malibu!'
  },
  {
    id: 'tiki_sunshine_autos',
    name: 'Sunshine Autos Showroom Lot',
    district: 'Little Havana South',
    x: 44.0,
    z: 118.0,
    hint: 'Tucked beside the exotic import garage bays!'
  },
  {
    id: 'tiki_vercetti_pool',
    name: 'Vercetti Estate Turquoise Swimming Pool',
    district: 'Starfish Island',
    x: -30.0,
    z: -44.0,
    hint: 'By the Starfish Mansion mosaic diving board!'
  },
  {
    id: 'tiki_film_studio',
    name: 'InterGlobal Films Apollo Moon Lander',
    district: 'Prawn Island Studio',
    x: -52.0,
    z: -50.0,
    hint: 'Inside Soundstage C next to the lunar module prop!'
  },
  {
    id: 'tiki_cherry_popper',
    name: 'Cherry Popper Ice Cream Factory',
    district: 'Little Havana',
    x: -124.0,
    z: -80.0,
    hint: 'Loading bay behind the "ice cream" distribution depot!'
  },
  {
    id: 'tiki_escobar_tower',
    name: 'Escobar International Airport Control Tower',
    district: 'Escobar Airport',
    x: -142.0,
    z: 132.0,
    hint: 'At the base of the radar control tower tarmac!'
  },
  {
    id: 'tiki_lighthouse',
    name: 'Ocean Beach Southern Lighthouse',
    district: 'Ocean Beach Point',
    x: 118.0,
    z: 148.0,
    hint: 'At the rocky southern headland beneath the coastal beacon!'
  }
];

const EASTER_EGG_DEFS = [
  {
    id: 'egg_synth_studio',
    name: "Jan Hammer '86 Synth Studio",
    subtitle: 'ANALOG KEYTAR & DEGENATRON ARCADE LOUNGE • OCEAN BEACH',
    x: 54.5,
    z: 4.5
  },
  {
    id: 'egg_cement_shoes',
    name: 'Submerged Cement-Shoes Goon',
    subtitle: 'SLEEPING WITH THE FISHES OFF STARFISH REEF',
    x: 16.0,
    z: 14.0
  },
  {
    id: 'egg_vcn_chocolate',
    name: 'VCN Chocolate Easter Egg',
    subtitle: 'SECRET ROOFTOP WINDOW ROOM • DOWNTOWN VCN TOWER',
    x: 42.0,
    z: -96.0
  },
  {
    id: 'egg_moon_lander',
    name: 'InterGlobal Moon Lander',
    subtitle: 'APOLLO 11 SOUNDSTAGE PROP • INTERGLOBAL FILMS',
    x: -52.0,
    z: -50.0
  },
  {
    id: 'egg_sandcastle',
    name: 'Beach Sandcastle Treasure',
    subtitle: 'SMUGGLER GOLD DUBLOON FORTRESS • OCEAN BEACH SANDS',
    x: 108.0,
    z: -8.0
  },
  {
    id: 'egg_lighthouse',
    name: 'Ocean Beach Lighthouse',
    subtitle: 'HISTORIC 1986 MARITIME BEACON • SOUTHERN POINT',
    x: 118.0,
    z: 148.0
  }
];

const AVIATION_GPS_TARGETS = [
  {
    id: 'gps_dodo_seaplane',
    label: 'Dodo Seaplane Charter',
    badge: '🛩️ DODO SEAPLANE',
    x: 112,
    z: -26,
    color: '#00f6ff',
    desc: 'Ocean Beach Pier Seaplane Dock (x: 112, z: -26)'
  },
  {
    id: 'gps_vice_maverick',
    label: 'Argon Maverick Helipad',
    badge: '🚁 ARGON MAVERICK HELI',
    x: 90,
    z: -16,
    color: '#ff2a9d',
    desc: 'Ocean Drive Rooftop / Promenade Helipad (x: 90, z: -16)'
  },
  {
    id: 'gps_escobar_airport',
    label: 'Escobar International Airport',
    badge: '✈️ ESCOBAR AIRPORT',
    x: -146,
    z: 128,
    color: '#ffe600',
    desc: 'Main Runway & Hangar Terminal (x: -146, z: 128)'
  }
];


const SMARTPHONE_SVG_ICONS = {
  home: '<path d="M3 10.5 12 3l9 7.5"/><path d="M5.5 9.5V21h13V9.5M9.5 21v-7h5v7"/>',
  briefcase: '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V4h8v3M3 12h18M10 12v2h4v-2"/>',
  vault: '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="12" cy="12" r="4"/><path d="M12 8v4l3 2M6 6h.01M6 18h.01"/>',
  bolt: '<path d="m13 2-8 12h7l-1 8 8-12h-7l1-8Z"/>',
  mission: '<rect x="5" y="4" width="14" height="17" rx="1"/><path d="M9 4V2h6v2M8 9h8M8 13h8M8 17h5"/>',
  message: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .34 1.88l.06.06-2.83 2.83-.06-.06A1.7 1.7 0 0 0 15 19.4a1.7 1.7 0 0 0-1 .6 1.7 1.7 0 0 0-.4 1.1V21h-4v-.1A1.7 1.7 0 0 0 8.6 19.4a1.7 1.7 0 0 0-1.88.34l-.06.06-2.83-2.83.06-.06A1.7 1.7 0 0 0 4.6 15a1.7 1.7 0 0 0-1.6-1H3v-4h.1A1.7 1.7 0 0 0 4.6 9a1.7 1.7 0 0 0-.34-1.88l-.06-.06 2.83-2.83.06.06A1.7 1.7 0 0 0 9 4.6a1.7 1.7 0 0 0 1-1.6V3h4v.1A1.7 1.7 0 0 0 15 4.6a1.7 1.7 0 0 0 1.88-.34l.06-.06 2.83 2.83-.06.06A1.7 1.7 0 0 0 19.4 9a1.7 1.7 0 0 0 1.6 1h.1v4H21a1.7 1.7 0 0 0-1.6 1Z"/>',
  call: '<path d="M6.6 3h3l1.5 5-2.2 1.3a15 15 0 0 0 5.8 5.8L16 13l5 1.5v3c0 1.9-1.6 3.5-3.5 3.3C10 20 4 14 3.2 6.5 3 4.6 4.6 3 6.6 3Z"/>',
  map: '<path d="m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3V6Z"/><path d="M9 3v15M15 6v15"/>',
  signal: '<path d="M4 18v2M8 14v6M12 10v10M16 6v14M20 2v18"/>',
  battery: '<rect x="3" y="7" width="17" height="10" rx="1"/><path d="M20 10h2v4h-2M6 10h10v4H6z"/>',
  back: '<path d="m15 18-6-6 6-6"/>',
  close: '<path d="m6 6 12 12M18 6 6 18"/>',
  pin: '<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>',
  chevron: '<path d="m9 18 6-6-6-6"/>',
  radio: '<path d="M4 8h16a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2z"/><circle cx="8" cy="14" r="2.5"/><circle cx="16" cy="14" r="2.5"/><path d="M4 8l14-5"/>',
  play: '<polygon points="6,4 20,12 6,20" fill="currentColor" stroke="none"/>',
  pause: '<rect x="6" y="4" width="4" height="16" fill="currentColor" stroke="none"/><rect x="14" y="4" width="4" height="16" fill="currentColor" stroke="none"/>',
  prev: '<polygon points="19,20 9,12 19,4" fill="currentColor" stroke="none"/><line x1="5" y1="4" x2="5" y2="20" stroke="currentColor" stroke-width="2"/>',
  next: '<polygon points="5,4 15,12 5,20" fill="currentColor" stroke="none"/><line x1="19" y1="4" x2="19" y2="20" stroke="currentColor" stroke-width="2"/>',
  volume: '<polygon points="11,5 6,9 2,9 2,15 6,15 11,19" fill="currentColor" stroke="none"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/>'
};

function renderPhoneIcon(name, size = 20, className = 'icon') {
  const path = SMARTPHONE_SVG_ICONS[name] || '';
  return `<svg class="${className}" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${path}</svg>`;
}

export class MiniGamesAndEconomySystem {
  constructor(scene, world, combatSystem, vehicleSystem, callbacks = {}) {
    this.scene = scene;
    this.world = world;
    this.combatSystem = combatSystem;
    this.vehicleSystem = vehicleSystem;
    this.audioEngine = callbacks.audioEngine || null;
    this.callbacks = {
      onCallout: callbacks.onCallout || null,
      onCashChange: callbacks.onCashChange || null,
      onPlaySFX: callbacks.onPlaySFX || null,
      onPlayVoice: callbacks.onPlayVoice || null,
      onWaypointChange: callbacks.onWaypointChange || null,
      onNotification: callbacks.onNotification || null
    };

    // CyberCell 2001 Retro Smartphone State
    this.currentScreen = 'home'; // 'home' | 'trade' | 'vault' | 'rampage' | 'missions' | 'radio' | 'location' | 'call' | 'settings'
    this.phoneOpen = false;
    this.notificationsOpen = false;
    this.activeNotificationTab = 'all'; // 'all' | 'market' | 'alert' | 'system'
    this.liveDistrict = 'OCEAN BEACH';
    this.livePlayerX = 0;
    this.livePlayerZ = 0;
    this.stepperQty = 5;
    this.selectedVaultComm = 'miami_snow';
    this.vaultQty = 10;
    this.displaySettings = {
      celShading: true,
      scanlines: true,
      masterVolume: 80,
      musicVolume: 75,
      sfxVolume: 85
    };

    // Player economy & contraband inventory
    this.briefcaseCap = 50;
    this.stashCap = 500;
    this.netProfit = 0;
    this.unreadTipsCount = 4;
    this.activeDistrict = 'Ocean Beach';
    this.selectedDealerId = DEALERS[0].id;
    this.activePDATab = 'tips'; // backward compatibility
    this.pdaOpen = false;

    this.briefcase = {};
    this.safehouseStash = {};
    for (const c of COMMODITIES) {
      this.briefcase[c.id] = 0;
      this.safehouseStash[c.id] = 0;
    }
    // Starter contraband sample in Starfish Vault & briefcase
    this.briefcase.cohiba_crates = 4;
    this.briefcase.voodoo_herb = 3;
    this.safehouseStash.miami_snow = 6;
    this.safehouseStash.gold_bullion = 2;
    this.safehouseStash.starfish_dust = 8;

    // Notifications Shade List
    this.notifications = [
      {
        id: 1,
        type: 'market',
        title: 'FIRE SALE: Miami Snow',
        body: 'Lance Croc at Washington Beach is dumping Miami Snow at $475/unit (-35% discount). Briefcase profit potential high!',
        time: '2m ago'
      },
      {
        id: 2,
        type: 'alert',
        title: 'ACPD Undercover Alert',
        body: 'ACPD Vice detectives have increased beach patrols. Maintain low heat or stash goods in Starfish Vault.',
        time: '8m ago'
      },
      {
        id: 3,
        type: 'info',
        title: 'Syndicate Pager: Rosenberg',
        body: 'Tommy, I need to see you at the office near Washington Beach. We have business to settle.',
        time: '14m ago'
      },
      {
        id: 4,
        type: 'system',
        title: 'ARGON OS // 2001 Online',
        body: 'System boot successful. FM radio receiver locked. GPS tracking active.',
        time: '22m ago'
      }
    ];

    // Dynamic district market prices & pager tips
    this.marketPrices = {};
    this.pagerMessages = [];
    this.marketCycleTimer = 0;
    this.marketCycleIndex = 0;
    this._generateMarketCycle(0);

    // Active GPS Waypoint
    this.waypoint = null;

    // Active mini-game modal state
    this.activeMiniGame = null;
    this.canvasAnimFrame = null;
    this.pointerState = { down: false, x: 0, y: 0, startX: 0, startY: 0 };

    // Stash cooldowns
    this.stashCooldowns = new Map();

    // Active Rampage & Combo state
    this.activeRampage = null;
    this.comboChain = 0;
    this.comboTimer = 0;
    this.comboMaxWindow = 6.0;
    this.bestComboChain = 0;

    this.lastPlayerState = null;
    this.nearbyContext = null;
    this.interactCooldown = 0;

    // Collectibles
    this.tikiPackages = [];
    this.tikiCollectedCount = 0;
    this.easterEggs = [];
    this.discoveredEggsCount = 0;

    // 3D Markers Group
    this.markersGroup = new THREE.Group();
    this.markersGroup.name = 'ViceCityEconomyAndRampageMarkers';
    if (this.scene) {
      this.scene.add(this.markersGroup);
    }
    this.worldMarkers = [];
    this.waypointArrowMesh = null;
    this.waypointBeaconMesh = null;

    this._build3DWorldMarkers();
    this._initHiddenTikiPackages();
    this._initEasterEggLandmarks();

    this._injectStylesAndDOM();
    this._bindGlobalEvents();
  }

  _generateMarketCycle(seedOffset = 0) {
    this.marketCycleIndex = seedOffset;
    const dealersCount = DEALERS.length;
    const fireSaleDealer = DEALERS[(seedOffset * 2) % dealersCount];
    const surgeDealer = DEALERS[(seedOffset * 2 + 2) % dealersCount];
    const secondaryLowDealer = DEALERS[(seedOffset + 3) % dealersCount];

    const fireSaleItem = COMMODITIES[(seedOffset) % COMMODITIES.length];
    const surgeItem = COMMODITIES[(seedOffset + 1) % COMMODITIES.length];
    const secondaryItem = COMMODITIES[(seedOffset + 3) % COMMODITIES.length];

    for (const dealer of DEALERS) {
      this.marketPrices[dealer.id] = {};
      for (let i = 0; i < COMMODITIES.length; i++) {
        const comm = COMMODITIES[i];
        // Deterministic pseudo-random variance around basePrice
        const hash = Math.sin((seedOffset + 1) * 17.3 + i * 11.7 + dealer.x * 0.13) * 0.5 + 0.5;
        let factor = 0.82 + hash * 0.38;

        if (dealer.specialtyLow === comm.id) factor *= 0.72;
        if (dealer.specialtyHigh === comm.id) factor *= 1.38;

        if (dealer.id === fireSaleDealer.id && comm.id === fireSaleItem.id) {
          factor = 0.40; // FIRE SALE -60%
        } else if (dealer.id === surgeDealer.id && comm.id === surgeItem.id) {
          factor = 2.20; // KINGPIN SURGE +220% (or 3.2x base capped at maxPrice)
        } else if (dealer.id === secondaryLowDealer.id && comm.id === secondaryItem.id) {
          factor = 0.48;
        }

        const rawPrice = Math.round((comm.basePrice * factor) / 10) * 10;
        const clamped = Math.max(comm.minPrice, Math.min(comm.maxPrice, rawPrice));
        this.marketPrices[dealer.id][comm.id] = {
          price: clamped,
          basePrice: comm.basePrice,
          diffPct: Math.round(((clamped - comm.basePrice) / comm.basePrice) * 100),
          tag:
            dealer.id === fireSaleDealer.id && comm.id === fireSaleItem.id
              ? 'FIRE SALE -60%'
              : dealer.id === surgeDealer.id && comm.id === surgeItem.id
              ? 'KINGPIN SURGE +220%'
              : dealer.id === secondaryLowDealer.id && comm.id === secondaryItem.id
              ? 'BULK CLEARANCE -52%'
              : 'STANDARD'
        };
      }
    }

    const firePrice = this.marketPrices[fireSaleDealer.id][fireSaleItem.id].price;
    const surgePrice = this.marketPrices[surgeDealer.id][surgeItem.id].price;
    const secPrice = this.marketPrices[secondaryLowDealer.id][secondaryItem.id].price;

    this.pagerMessages = [
      {
        id: 'msg_diaz_surge',
        sender: 'RICARDO DIAZ // STARFISH PAGER #01',
        badge: 'KINGPIN SURGE +220%',
        badgeColor: '#39ff14',
        time: '22:14 EST',
        body: `"Listen up! Buyers at ${surgeDealer.name} (${surgeDealer.district}) are desperate for ${surgeItem.icon} ${surgeItem.name} — paying $${surgePrice.toLocaleString()} per unit! Move your stash NOW!"`,
        dealerId: surgeDealer.id,
        x: surgeDealer.x,
        z: surgeDealer.z,
        commodityId: surgeItem.id
      },
      {
        id: 'msg_cortez_firesale',
        sender: 'COLONEL CORTEZ // YACHT FREQ #59',
        badge: 'FIRE SALE -60%',
        badgeColor: '#00f6ff',
        time: '21:58 EST',
        body: `"Amigo, a speedboat just unloaded excess ${fireSaleItem.icon} ${fireSaleItem.name} at ${fireSaleDealer.name} (${fireSaleDealer.district}) for only $${firePrice.toLocaleString()}! Load your briefcase before dawn."`,
        dealerId: fireSaleDealer.id,
        x: fireSaleDealer.x,
        z: fireSaleDealer.z,
        commodityId: fireSaleItem.id
      },
      {
        id: 'msg_poulet_clearance',
        sender: 'AUNTIE POULET // HAITI BEEPER #14',
        badge: 'LOW STOCK DEAL -52%',
        badgeColor: '#ff9e00',
        time: '21:40 EST',
        body: `"Chérie, the spirits say ${secondaryLowDealer.name} (${secondaryLowDealer.district}) is quietly moving ${secondaryItem.icon} ${secondaryItem.name} at $${secPrice.toLocaleString()}. Stash it in your Starfish Mansion vault."`,
        dealerId: secondaryLowDealer.id,
        x: secondaryLowDealer.x,
        z: secondaryLowDealer.z,
        commodityId: secondaryItem.id
      },
      {
        id: 'msg_ken_sting',
        sender: 'KEN ROSENBERG // ESQ. WIRE #86',
        badge: 'ACPD METRO ALERT',
        badgeColor: '#ff2a9d',
        time: '21:19 EST',
        body: `"I'm having a panic attack here! Undercover ACPD Metro Squad detectives are staking out Washington Beach (${DEALERS[1].name}). Keep your piece loaded if you deal there!"`,
        dealerId: DEALERS[1].id,
        x: DEALERS[1].x,
        z: DEALERS[1].z,
        commodityId: 'miami_snow'
      },
      {
        id: 'msg_umberto_molotov',
        sender: 'UMBERTO ROBINA // HAVANA CAFE #07',
        badge: 'ARGON GAS ’86 TIP',
        badgeColor: '#ffe600',
        time: '20:55 EST',
        body: `"Oye! Drive into the glowing blue fuel ring at ARGON GAS '86 (Washington Beach, x:62 z:-42) to pump high-octane Molotov Cocktails on the house!"`,
        dealerId: null,
        x: 62,
        z: -42,
        commodityId: null
      }
    ];
  }

  // ============================================================================
  // 3D WORLD MARKERS (GAS STATION RING, DEALERS, STASHES, SAFEHOUSE, RAMPAGES, GPS)
  // ============================================================================

  _build3DWorldMarkers() {
    if (!this.scene) return;

    // 1. ARGON GAS '86 Blue Pulsing Molotov Fuel Ring (x: 66, z: -38)
    const gasGroup = new THREE.Group();
    gasGroup.position.set(66, 0.08, -38);

    const ringGeo = new THREE.RingGeometry(2.4, 3.1, 32);
    ringGeo.rotateX(-Math.PI / 2);
    const ringMat = new THREE.MeshBasicMaterial({
      color: 0x00e5ff,
      side: THREE.DoubleSide,
      transparent: true,
      opacity: 0.88
    });
    const ringMesh = new THREE.Mesh(ringGeo, ringMat);
    gasGroup.add(ringMesh);

    const innerRingGeo = new THREE.RingGeometry(1.3, 1.65, 24);
    innerRingGeo.rotateX(-Math.PI / 2);
    const innerRingMat = new THREE.MeshBasicMaterial({
      color: 0xff7b00,
      side: THREE.DoubleSide,
      transparent: true,
      opacity: 0.75
    });
    const innerRing = new THREE.Mesh(innerRingGeo, innerRingMat);
    gasGroup.add(innerRing);

    // Floating Molotov Bottle Hologram inside the ring
    const bottleGroup = new THREE.Group();
    bottleGroup.position.set(0, 1.5, 0);
    const bodyMesh = new THREE.Mesh(
      new THREE.CylinderGeometry(0.28, 0.32, 0.9, 10),
      new THREE.MeshBasicMaterial({ color: 0xff6d00, wireframe: false })
    );
    const neckMesh = new THREE.Mesh(
      new THREE.CylinderGeometry(0.11, 0.16, 0.42, 8),
      new THREE.MeshBasicMaterial({ color: 0x00f6ff })
    );
    neckMesh.position.y = 0.62;
    const flameMesh = new THREE.Mesh(
      new THREE.ConeGeometry(0.22, 0.55, 8),
      new THREE.MeshBasicMaterial({ color: 0xffe600 })
    );
    flameMesh.position.y = 1.05;
    bottleGroup.add(bodyMesh, neckMesh, flameMesh);
    gasGroup.add(bottleGroup);

    this.markersGroup.add(gasGroup);
    this.worldMarkers.push({
      id: 'vice_gas_molotov',
      type: 'molotov_station',
      label: "ARGON GAS '86 — MOLOTOV PUMP",
      x: 62,
      z: -42,
      radius: 4.5,
      color: '#00f6ff',
      group: gasGroup,
      spinner: bottleGroup,
      ring: ringMesh
    });

    // 2. Street Contraband Dealers (5 Districts)
    for (const dealer of DEALERS) {
      const dGroup = new THREE.Group();
      dGroup.position.set(dealer.x, 0.08, dealer.z);

      const dRingGeo = new THREE.RingGeometry(1.6, 2.1, 24);
      dRingGeo.rotateX(-Math.PI / 2);
      const dRing = new THREE.Mesh(
        dRingGeo,
        new THREE.MeshBasicMaterial({
          color: dealer.color,
          side: THREE.DoubleSide,
          transparent: true,
          opacity: 0.82
        })
      );
      dGroup.add(dRing);

      // Floating Neon Briefcase Icon
      const caseGroup = new THREE.Group();
      caseGroup.position.set(0, 1.65, 0);
      const caseBox = new THREE.Mesh(
        new THREE.BoxGeometry(0.85, 0.6, 0.24),
        new THREE.MeshBasicMaterial({ color: dealer.color })
      );
      const caseOutline = new THREE.Mesh(
        new THREE.BoxGeometry(0.93, 0.68, 0.28),
        new THREE.MeshBasicMaterial({ color: 0x090414, side: THREE.BackSide })
      );
      caseGroup.add(caseBox, caseOutline);
      dGroup.add(caseGroup);

      this.markersGroup.add(dGroup);
      this.worldMarkers.push({
        id: dealer.id,
        type: 'dealer',
        label: `${dealer.name} (${dealer.district})`,
        x: dealer.x,
        z: dealer.z,
        radius: 3.6,
        color: dealer.color,
        dealerData: dealer,
        group: dGroup,
        spinner: caseGroup,
        ring: dRing
      });
    }

    // 3. Starfish Island Safehouse Vault Marker (x: -30, z: -8)
    const safeGroup = new THREE.Group();
    safeGroup.position.set(-30, 0.08, -8);
    const safeRingGeo = new THREE.RingGeometry(1.9, 2.45, 28);
    safeRingGeo.rotateX(-Math.PI / 2);
    const safeRing = new THREE.Mesh(
      safeRingGeo,
      new THREE.MeshBasicMaterial({
        color: 0xffe600,
        side: THREE.DoubleSide,
        transparent: true,
        opacity: 0.85
      })
    );
    safeGroup.add(safeRing);

    const vaultSpinner = new THREE.Mesh(
      new THREE.OctahedronGeometry(0.55, 0),
      new THREE.MeshBasicMaterial({ color: 0xffe600, wireframe: false })
    );
    vaultSpinner.position.y = 1.75;
    safeGroup.add(vaultSpinner);
    this.markersGroup.add(safeGroup);
    this.worldMarkers.push({
      id: 'starfish_safehouse_vault',
      type: 'safehouse_stash',
      label: 'STARFISH MANSION VAULT STASH',
      x: -30,
      z: -8,
      radius: 3.8,
      color: '#ffe600',
      group: safeGroup,
      spinner: vaultSpinner,
      ring: safeRing
    });

    // 4. Dumpster Diving & Beach Cooler Stash Spots
    for (const stash of STASH_SPOTS) {
      const sGroup = new THREE.Group();
      sGroup.position.set(stash.x, 0.08, stash.z);

      const isDumpster = stash.type === 'dumpster';
      const propColor = isDumpster ? 0x2ec4b6 : 0xff2a9d;

      // Physical 3D Dumpster or Beach Cooler prop with comic outline
      const propBox = new THREE.Mesh(
        new THREE.BoxGeometry(isDumpster ? 1.8 : 1.1, isDumpster ? 1.15 : 0.7, isDumpster ? 1.1 : 0.75),
        new THREE.MeshBasicMaterial({ color: propColor })
      );
      propBox.position.y = isDumpster ? 0.58 : 0.35;
      const propOutline = new THREE.Mesh(
        new THREE.BoxGeometry(isDumpster ? 1.92 : 1.2, isDumpster ? 1.25 : 0.8, isDumpster ? 1.2 : 0.85),
        new THREE.MeshBasicMaterial({ color: 0x05020a, side: THREE.BackSide })
      );
      propOutline.position.copy(propBox.position);
      sGroup.add(propBox, propOutline);

      const sRingGeo = new THREE.RingGeometry(1.5, 1.95, 20);
      sRingGeo.rotateX(-Math.PI / 2);
      const sRing = new THREE.Mesh(
        sRingGeo,
        new THREE.MeshBasicMaterial({
          color: 0x39ff14,
          side: THREE.DoubleSide,
          transparent: true,
          opacity: 0.78
        })
      );
      sGroup.add(sRing);

      const starLoot = new THREE.Mesh(
        new THREE.OctahedronGeometry(0.35, 0),
        new THREE.MeshBasicMaterial({ color: 0x39ff14 })
      );
      starLoot.position.y = 1.75;
      sGroup.add(starLoot);

      this.markersGroup.add(sGroup);
      this.worldMarkers.push({
        id: stash.id,
        type: stash.type,
        label: stash.name,
        x: stash.x,
        z: stash.z,
        radius: 3.4,
        color: '#39ff14',
        stashData: stash,
        group: sGroup,
        spinner: starLoot,
        ring: sRing
      });
    }

    // 5. Three Rotating Neon-Magenta Rampage Skull Markers
    for (const key of Object.keys(RAMPAGE_DEFS)) {
      const rDef = RAMPAGE_DEFS[key];
      const rGroup = new THREE.Group();
      rGroup.position.set(rDef.x, 0.08, rDef.z);

      const rRingGeo = new THREE.RingGeometry(1.8, 2.35, 28);
      rRingGeo.rotateX(-Math.PI / 2);
      const rRing = new THREE.Mesh(
        rRingGeo,
        new THREE.MeshBasicMaterial({
          color: 0xff006e,
          side: THREE.DoubleSide,
          transparent: true,
          opacity: 0.9
        })
      );
      rGroup.add(rRing);

      // Stylized 3D Neon Skull Token
      const skullGroup = new THREE.Group();
      skullGroup.position.set(0, 1.8, 0);
      const cranium = new THREE.Mesh(
        new THREE.DodecahedronGeometry(0.52, 0),
        new THREE.MeshBasicMaterial({ color: 0xff006e })
      );
      const jaw = new THREE.Mesh(
        new THREE.BoxGeometry(0.46, 0.32, 0.42),
        new THREE.MeshBasicMaterial({ color: 0xffbe0b })
      );
      jaw.position.set(0, -0.38, 0.08);
      const eyeL = new THREE.Mesh(
        new THREE.BoxGeometry(0.16, 0.16, 0.16),
        new THREE.MeshBasicMaterial({ color: 0x08020f })
      );
      eyeL.position.set(-0.16, 0.05, 0.44);
      const eyeR = eyeL.clone();
      eyeR.position.x = 0.16;
      skullGroup.add(cranium, jaw, eyeL, eyeR);
      rGroup.add(skullGroup);

      this.markersGroup.add(rGroup);
      this.worldMarkers.push({
        id: rDef.id,
        type: 'rampage',
        label: `RAMPAGE: ${rDef.title}`,
        x: rDef.x,
        z: rDef.z,
        radius: 3.6,
        color: '#ff006e',
        rampageDef: rDef,
        group: rGroup,
        spinner: skullGroup,
        ring: rRing
      });
    }

    // 6. 3D Neon Directional GPS Arrow & Destination Pillar
    const arrowGroup = new THREE.Group();
    const cone = new THREE.Mesh(
      new THREE.ConeGeometry(0.55, 1.35, 6),
      new THREE.MeshBasicMaterial({ color: 0x00f6ff })
    );
    cone.rotation.x = Math.PI / 2;
    cone.position.z = 0.45;
    const tail = new THREE.Mesh(
      new THREE.BoxGeometry(0.42, 0.22, 0.95),
      new THREE.MeshBasicMaterial({ color: 0xffe600 })
    );
    tail.position.z = -0.35;
    arrowGroup.add(cone, tail);
    arrowGroup.visible = false;
    this.waypointArrowMesh = arrowGroup;
    this.markersGroup.add(arrowGroup);

    const beaconGeo = new THREE.CylinderGeometry(0.55, 1.4, 26, 16, 1, true);
    const beaconMat = new THREE.MeshBasicMaterial({
      color: 0x00f6ff,
      transparent: true,
      opacity: 0.35,
      side: THREE.DoubleSide
    });
    this.waypointBeaconMesh = new THREE.Mesh(beaconGeo, beaconMat);
    this.waypointBeaconMesh.position.y = 13;
    this.waypointBeaconMesh.visible = false;
    this.markersGroup.add(this.waypointBeaconMesh);
  }

  // ============================================================================
  // 10 COLLECTIBLE 3D JADE TIKI STATUES (HIDDEN PACKAGES) & EASTER EGG LANDMARKS
  // ============================================================================

  _initHiddenTikiPackages() {
    this.tikiPackages = [];
    this.tikiCollectedCount = 0;

    for (let i = 0; i < TIKI_PACKAGE_DEFS.length; i++) {
      const def = TIKI_PACKAGE_DEFS[i];
      const tikiGroup = new THREE.Group();
      tikiGroup.name = `HiddenTikiPackage_${def.id}`;
      tikiGroup.position.set(def.x, 0.08, def.z);

      // Ground pulsing gold & neon-emerald aura rings
      const outerRingGeo = new THREE.RingGeometry(1.15, 1.58, 24);
      outerRingGeo.rotateX(-Math.PI / 2);
      const outerRing = new THREE.Mesh(
        outerRingGeo,
        new THREE.MeshBasicMaterial({
          color: 0x39ff14,
          side: THREE.DoubleSide,
          transparent: true,
          opacity: 0.86
        })
      );
      tikiGroup.add(outerRing);

      const innerGoldRingGeo = new THREE.RingGeometry(0.68, 0.92, 20);
      innerGoldRingGeo.rotateX(-Math.PI / 2);
      const innerGoldRing = new THREE.Mesh(
        innerGoldRingGeo,
        new THREE.MeshBasicMaterial({
          color: 0xffe600,
          side: THREE.DoubleSide,
          transparent: true,
          opacity: 0.85
        })
      );
      innerGoldRing.position.y = 0.02;
      tikiGroup.add(innerGoldRing);

      // Rotating & bobbing carved Polynesian Jade Tiki Statue totem
      const totemSpinner = new THREE.Group();
      totemSpinner.position.set(0, 1.45, 0);

      // Comic black BackSide outline for the jade body
      const bodyOutline = new THREE.Mesh(
        new THREE.CylinderGeometry(0.50, 0.56, 1.46, 8),
        new THREE.MeshBasicMaterial({ color: 0x05020a, side: THREE.BackSide })
      );
      // Glowing Neon-Emerald Jade carved cylinder body
      const bodyCore = new THREE.Mesh(
        new THREE.CylinderGeometry(0.42, 0.48, 1.34, 8),
        new THREE.MeshBasicMaterial({ color: 0x18e85e })
      );

      // Polynesian Gold Feather Crest / Crown
      const crestOutline = new THREE.Mesh(
        new THREE.BoxGeometry(1.06, 0.36, 0.62),
        new THREE.MeshBasicMaterial({ color: 0x05020a, side: THREE.BackSide })
      );
      crestOutline.position.set(0, 0.76, 0);
      const crestGold = new THREE.Mesh(
        new THREE.BoxGeometry(0.96, 0.28, 0.52),
        new THREE.MeshBasicMaterial({ color: 0xffe600 })
      );
      crestGold.position.set(0, 0.76, 0);

      // Carved Jade Brow Ridge & Cheek Flanges
      const browMesh = new THREE.Mesh(
        new THREE.BoxGeometry(0.84, 0.16, 0.58),
        new THREE.MeshBasicMaterial({ color: 0x0a8754 })
      );
      browMesh.position.set(0, 0.34, 0.12);

      // Glowing Gold/Ruby Polynesian Mask Eyes
      const eyeGeo = new THREE.BoxGeometry(0.19, 0.14, 0.14);
      const eyeMat = new THREE.MeshBasicMaterial({ color: 0xffe600 });
      const eyeL = new THREE.Mesh(eyeGeo, eyeMat);
      eyeL.position.set(-0.18, 0.16, 0.44);
      const eyeR = new THREE.Mesh(eyeGeo, eyeMat);
      eyeR.position.set(0.18, 0.16, 0.44);

      // Carved Tiki Nose & Grimacing Gold Mouth
      const noseMesh = new THREE.Mesh(
        new THREE.BoxGeometry(0.16, 0.26, 0.18),
        new THREE.MeshBasicMaterial({ color: 0x39ff14 })
      );
      noseMesh.position.set(0, 0.02, 0.46);

      const mouthMesh = new THREE.Mesh(
        new THREE.BoxGeometry(0.56, 0.22, 0.15),
        new THREE.MeshBasicMaterial({ color: 0xffe600 })
      );
      mouthMesh.position.set(0, -0.26, 0.43);

      // Floating Gold Halo Ring orbiting the Tiki Totem
      const haloRing = new THREE.Mesh(
        new THREE.TorusGeometry(0.74, 0.055, 8, 24),
        new THREE.MeshBasicMaterial({ color: 0xffe600 })
      );
      haloRing.rotation.x = Math.PI / 2;
      haloRing.position.y = 0.05;

      totemSpinner.add(
        bodyOutline,
        bodyCore,
        crestOutline,
        crestGold,
        browMesh,
        eyeL,
        eyeR,
        noseMesh,
        mouthMesh,
        haloRing
      );
      tikiGroup.add(totemSpinner);

      if (this.scene) {
        this.markersGroup.add(tikiGroup);
      }

      this.tikiPackages.push({
        id: def.id,
        name: def.name,
        district: def.district,
        x: def.x,
        z: def.z,
        hint: def.hint,
        collected: false,
        mesh: tikiGroup,
        spinner: totemSpinner,
        ring: outerRing
      });
    }
  }

  _initEasterEggLandmarks() {
    this.easterEggs = EASTER_EGG_DEFS.map((def) => ({
      ...def,
      discovered: false
    }));
    this.discoveredEggsCount = 0;
  }

  _checkEasterEggDiscoveries(playerState) {
    if (!playerState || !this.easterEggs || this.easterEggs.length === 0) return;
    const px =
      (playerState && (playerState.x ?? (playerState.position && playerState.position.x))) ?? 0;
    const pz =
      (playerState && (playerState.z ?? (playerState.position && playerState.position.z))) ?? 0;

    for (const egg of this.easterEggs) {
      if (egg.discovered) continue;
      const dist = Math.hypot(px - egg.x, pz - egg.z);
      if (dist <= 11.0) {
        egg.discovered = true;
        this.discoveredEggsCount++;
        this._addPlayerCash(playerState, 1000, `EASTER EGG: ${egg.name.toUpperCase()}`);
        this.callbacks.onCallout?.(
          'EASTER EGG DISCOVERED! +$1,000',
          `${egg.name.toUpperCase()} — ${egg.subtitle}`,
          '#ffe600'
        );
        this.callbacks.onPlaySFX?.('cash');
        if (this.pdaOpen) {
          this._renderPDAContent();
        }
      }
    }
  }

  // ============================================================================
  // DOM & CSS INJECTION (MINI-GAME CANVAS MODAL, 1986 PAGER/PDA, RAMPAGE & COMBO HUD)
  // ============================================================================

  _injectStylesAndDOM() {
    if (typeof document === 'undefined') return;

    if (!document.getElementById('vc-minigames-pda-styles')) {
      const style = document.createElement('style');
      style.id = 'vc-minigames-pda-styles';
      style.textContent = `
        /* Mini-Games Modal Backdrop & Comic Frame */
        #vc-minigame-modal {
          position: fixed;
          inset: 0;
          z-index: 9500;
          display: none;
          align-items: center;
          justify-content: center;
          background: radial-gradient(circle at center, rgba(16, 4, 34, 0.82) 0%, rgba(4, 2, 10, 0.94) 100%);
          backdrop-filter: blur(4px);
          font-family: 'Impact', 'Arial Black', 'Trebuchet MS', sans-serif;
          user-select: none;
          -webkit-user-select: none;
        }
        #vc-minigame-modal.vc-open {
          display: flex;
        }
        .vc-comic-window {
          position: relative;
          width: min(760px, 94vw);
          background: linear-gradient(165deg, #16082c 0%, #0b0418 65%, #1d0936 100%);
          border: 4px solid #00f6ff;
          box-shadow: 0 0 0 4px #05020a, 8px 8px 0 0 #ff2a9d, 0 0 36px rgba(0, 246, 255, 0.45);
          border-radius: 6px;
          overflow: hidden;
          color: #ffffff;
        }
        .vc-modal-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 12px 18px;
          background: linear-gradient(90deg, #ff2a9d 0%, #7928ca 50%, #00f6ff 100%);
          border-bottom: 3px solid #05020a;
        }
        .vc-modal-title {
          font-size: 20px;
          letter-spacing: 2px;
          text-transform: uppercase;
          color: #fff;
          text-shadow: 2px 2px 0 #05020a;
        }
        .vc-modal-subtitle {
          font-size: 13px;
          letter-spacing: 1px;
          color: #ffe600;
          font-weight: 700;
        }
        .vc-modal-body {
          padding: 16px;
          display: flex;
          flex-direction: column;
          align-items: center;
          background: #090314;
        }
        #vc-minigame-canvas {
          width: min(700px, 90vw);
          height: auto;
          aspect-ratio: 700 / 360;
          background: #04010a;
          border: 3px solid #ff2a9d;
          box-shadow: inset 0 0 20px rgba(0, 246, 255, 0.25);
          cursor: crosshair;
          touch-action: none;
        }
        .vc-minigame-footer {
          margin-top: 12px;
          width: min(700px, 90vw);
          display: flex;
          justify-content: space-between;
          align-items: center;
          font-size: 13px;
        }
        .vc-btn {
          font-family: 'Impact', 'Arial Black', sans-serif;
          font-size: 14px;
          letter-spacing: 1.5px;
          padding: 8px 16px;
          border: 2px solid #05020a;
          cursor: pointer;
          text-transform: uppercase;
          transition: transform 0.08s ease, filter 0.1s ease;
          box-shadow: 3px 3px 0 #05020a;
        }
        .vc-btn:active {
          transform: translate(2px, 2px);
          box-shadow: 1px 1px 0 #05020a;
        }
        .vc-btn-pink { background: #ff2a9d; color: #fff; }
        .vc-btn-cyan { background: #00f6ff; color: #05020a; }
        .vc-btn-green { background: #39ff14; color: #05020a; }

        /* Proximity Prompts & Overlays */
        #vc-economy-prompt {
          position: fixed;
          bottom: 110px;
          left: 50%;
          transform: translateX(-50%);
          z-index: 8000;
          display: none;
          padding: 10px 20px;
          background: rgba(8, 2, 20, 0.92);
          border: 3px solid #ffe600;
          box-shadow: 0 0 0 2px #05020a, 4px 4px 0 #ff2a9d, 0 0 20px rgba(255, 230, 0, 0.4);
          color: #ffffff;
          font-family: 'Impact', 'Arial Black', sans-serif;
          font-size: 16px;
          letter-spacing: 1.5px;
          text-transform: uppercase;
          pointer-events: auto;
          cursor: pointer;
        }
        #vc-rampage-banner {
          position: fixed;
          top: 85px;
          left: 50%;
          transform: translateX(-50%);
          z-index: 8500;
          display: none;
          padding: 8px 22px;
          background: rgba(255, 0, 110, 0.95);
          border: 3px solid #ffffff;
          box-shadow: 0 0 24px rgba(255, 0, 110, 0.7);
          color: #ffffff;
          font-family: 'Impact', 'Arial Black', sans-serif;
          font-size: 18px;
          letter-spacing: 2px;
          text-transform: uppercase;
          text-align: center;
        }
        #vc-combo-popup {
          position: fixed;
          top: 140px;
          left: 50%;
          transform: translateX(-50%);
          z-index: 8500;
          display: none;
          padding: 6px 18px;
          background: rgba(0, 246, 255, 0.95);
          border: 2px solid #05020a;
          box-shadow: 0 0 20px rgba(0, 246, 255, 0.6);
          color: #05020a;
          font-family: 'Impact', 'Arial Black', sans-serif;
          font-size: 17px;
          letter-spacing: 1.5px;
          text-transform: uppercase;
          font-weight: 900;
        }

        /* ==========================================================================
           CYBERCELL 2001 RETRO SMARTPHONE UI MODAL & COMPONENTS
           ========================================================================== */
        #vc-smartphone-modal {
          position: fixed;
          inset: 0;
          z-index: 9500;
          display: none;
          align-items: center;
          justify-content: center;
          background: radial-gradient(circle at center, rgba(3, 6, 9, 0.84) 0%, rgba(1, 3, 5, 0.95) 100%);
          backdrop-filter: blur(5px);
          font-family: 'Chakra Petch', 'Space Mono', monospace, sans-serif;
          user-select: none;
          -webkit-user-select: none;
          box-sizing: border-box;
          --cyan: #00e5ff;
          --pink: #ff006e;
          --gold: #ffd60a;
          --green: #38f28c;
          --ink: #06090d;
          --panel: #0b1118;
          --raised: #111a24;
          --line: #203041;
          --muted: #71808f;
          --white: #f4f7f5;
          --font-mono: 'Space Mono', monospace;
        }
        #vc-smartphone-modal * { box-sizing: border-box; }
        #vc-smartphone-modal.vc-open {
          display: flex;
        }
        .vc-phone-backdrop {
          position: absolute;
          inset: 0;
          z-index: 0;
        }
        .device-wrap {
          z-index: 1;
          position: relative;
          filter: drop-shadow(0 30px 60px #000);
          max-height: 96vh;
        }
        .device {
          position: relative;
          width: 388px;
          max-width: 95vw;
          height: 720px;
          max-height: 92vh;
          padding: 16px 22px 20px;
          border: 1px solid #4a5661;
          border-radius: 46px 46px 58px 58px;
          background: linear-gradient(145deg, #303a43, #10161c 30%, #222c34 65%, #080c0f);
          box-shadow: inset 0 0 0 2px #080a0c, inset 0 0 0 5px #313d46, inset 6px 0 12px rgba(68, 80, 90, 0.35), 0 0 0 2px #030405;
          display: flex;
          flex-direction: column;
        }
        .device:before, .device:after {
          content: '';
          position: absolute;
          top: 155px;
          width: 5px;
          height: 85px;
          background: #131a20;
          border: 1px solid #56616a;
        }
        .device:before { left: -6px; border-radius: 4px 0 0 4px; }
        .device:after { right: -6px; border-radius: 0 4px 4px 0; }
        .antenna {
          position: absolute;
          z-index: -1;
          top: -38px;
          right: 48px;
          width: 28px;
          height: 70px;
          border: 2px solid #47535c;
          border-radius: 8px 8px 4px 4px;
          background: repeating-linear-gradient(0deg, #0a0e12 0 5px, #303942 6px 8px);
        }
        .speaker {
          height: 14px;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 7px;
        }
        .speaker i {
          width: 22px;
          height: 3px;
          border-radius: 3px;
          background: #080b0e;
          box-shadow: 0 1px #56616a;
        }
        .brand {
          height: 28px;
          display: flex;
          justify-content: space-between;
          align-items: center;
          color: #d7dde0;
          padding: 0 4px;
        }
        .brand span {
          font-weight: 700;
          letter-spacing: .18em;
          font-size: 13px;
        }
        .brand small {
          font: 7px var(--font-mono);
          letter-spacing: .1em;
          color: #83909a;
        }
        .display {
          position: relative;
          flex: 1;
          height: 575px;
          max-height: calc(92vh - 95px);
          overflow: hidden;
          border: 2px solid #020305;
          border-radius: 12px;
          background: var(--ink);
          box-shadow: 0 0 0 4px #10161b, 0 0 0 5px #44505a, inset 0 0 35px rgba(0, 229, 255, 0.05);
          color: var(--white);
        }
        .display:after {
          content: '';
          position: absolute;
          inset: 0;
          pointer-events: none;
          border-radius: 10px;
          box-shadow: inset 0 0 18px #000;
          z-index: 15;
        }
        .statusbar {
          width: 100%;
          height: 30px;
          display: grid;
          grid-template-columns: 1fr auto 1fr;
          align-items: center;
          padding: 0 11px;
          border: 0;
          border-bottom: 1px solid var(--line);
          background: #080e14;
          color: var(--cyan);
          text-align: left;
          font: 8px var(--font-mono);
          letter-spacing: .12em;
          cursor: pointer;
        }
        .statusbar.open {
          background: #111a24;
          border-bottom-color: var(--cyan);
        }
        .statusbar .network {
          color: var(--muted);
          font-weight: 700;
        }
        .status-icons {
          display: flex;
          justify-content: flex-end;
          align-items: center;
          gap: 7px;
        }
        .status-icons i {
          width: 5px;
          height: 5px;
          border-radius: 50%;
          background: var(--pink);
          box-shadow: 0 0 7px var(--pink);
          animation: pulse-pink 1.5s infinite;
        }
        @keyframes pulse-pink {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.3; }
        }
        .screen {
          height: calc(100% - 30px);
          overflow: hidden;
          position: relative;
        }
        .app-header {
          height: 46px;
          padding: 0 11px;
          display: grid;
          grid-template-columns: 42px 1fr 42px;
          align-items: center;
          border-bottom: 1px solid var(--line);
          background: #070c12;
        }
        .app-header strong {
          text-align: center;
          font: 700 12px var(--font-mono);
          letter-spacing: .12em;
          color: var(--white);
        }
        .icon-button {
          width: 38px;
          height: 38px;
          display: grid;
          place-items: center;
          border: 0;
          background: transparent;
          color: var(--cyan);
          cursor: pointer;
          border-radius: 4px;
        }
        .icon-button:hover {
          background: var(--raised);
        }
        .header-mark {
          color: var(--cyan);
          font: 700 9px var(--font-mono);
          padding-left: 6px;
        }
        .header-spacer { width: 38px; }
        .scroll {
          height: calc(100% - 46px);
          overflow-y: auto;
          padding: 12px 13px 74px;
          scrollbar-width: thin;
          scrollbar-color: var(--cyan) var(--ink);
        }
        .home-screen .app-header { height: 42px; }
        .home-location {
          height: 36px;
          padding: 0 14px;
          display: flex;
          align-items: center;
          justify-content: space-between;
          color: var(--cyan);
          border-bottom: 1px solid var(--line);
          font: 7px var(--font-mono);
          letter-spacing: .13em;
          background: #070e16;
        }
        .home-location b { color: var(--muted); font-weight: 400; }
        .eyebrow { display: block; color: var(--cyan); font: 7px var(--font-mono); letter-spacing: .13em; margin-bottom: 6px; }
        .app-grid {
          display: grid;
          grid-template-columns: repeat(3, 1fr);
          padding: 16px 8px 12px;
          gap: 16px 8px;
        }
        .app-tile {
          position: relative;
          min-width: 0;
          padding: 0;
          display: flex;
          flex-direction: column;
          gap: 6px;
          align-items: center;
          border: 0;
          background: transparent;
          cursor: pointer;
          transition: .15s ease;
          color: inherit;
        }
        .app-tile:hover { transform: translateY(-2px); }
        .app-tile:hover .app-icon { background: #132530; box-shadow: 0 0 16px rgba(0, 229, 255, 0.25); }
        .app-tile:active { opacity: 0.8; }
        .app-icon {
          position: relative;
          width: 56px;
          height: 56px;
          display: grid;
          place-items: center;
          color: var(--cyan);
          border: 1px solid currentColor;
          background: rgba(0, 229, 255, 0.06);
          transition: .15s ease;
          border-radius: 6px;
        }
        .app-icon.rampage, .app-icon.messages { color: var(--pink); background: rgba(255, 0, 110, 0.06); }
        .app-icon.missions { color: var(--gold); background: rgba(255, 214, 10, 0.06); }
        .app-icon.settings { color: var(--muted); background: rgba(113, 128, 143, 0.06); }
        .app-icon.radio { color: #00f0ff; background: rgba(0, 240, 255, 0.08); }
        .app-icon.location { color: #38f28c; background: rgba(56, 242, 140, 0.08); }
        .app-icon.call { color: #ff9f1c; background: rgba(255, 159, 28, 0.08); }
        .app-icon b {
          position: absolute;
          top: -6px;
          right: -6px;
          width: 17px;
          height: 17px;
          display: grid;
          place-items: center;
          background: var(--pink);
          color: white;
          font: 7px var(--font-mono);
          border-radius: 50%;
        }
        .app-tile > strong {
          display: block;
          width: 100%;
          overflow: hidden;
          text-align: center;
          text-overflow: ellipsis;
          text-transform: uppercase;
          font: 700 8px var(--font-mono);
          white-space: nowrap;
          color: var(--white);
        }
        .app-tile > small {
          display: block;
          width: 100%;
          text-align: center;
          font: 6px var(--font-mono);
          color: var(--muted);
        }
        .ticker {
          margin: 6px 9px 0;
          min-height: 28px;
          padding: 0 10px;
          display: flex;
          align-items: center;
          gap: 8px;
          border: 1px solid var(--line);
          font: 7px var(--font-mono);
          background: #070c12;
        }
        .ticker span { color: var(--muted); }
        .ticker b { flex: 1; color: var(--white); }
        .ticker em { color: var(--green); font-style: normal; }
        .bottom-nav {
          position: absolute;
          z-index: 10;
          bottom: 0;
          left: 0;
          right: 0;
          height: 56px;
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          border-top: 1px solid var(--line);
          background: #080e14;
        }
        .bottom-nav button {
          position: relative;
          border: 0;
          background: transparent;
          color: var(--muted);
          display: flex;
          flex-direction: column;
          gap: 3px;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          transition: .15s ease;
        }
        .bottom-nav button .icon { width: 20px; height: 20px; padding: 2px; }
        .bottom-nav button span { font: 7px var(--font-mono); letter-spacing: .08em; }
        .bottom-nav button.active { color: var(--cyan); background: rgba(0, 229, 255, 0.06); }
        .bottom-nav button.active .icon { filter: drop-shadow(0 0 5px rgba(0, 229, 255, 0.6)); }
        .bottom-nav button:hover { color: var(--cyan); }
        .hardware-row {
          height: 40px;
          display: grid;
          grid-template-columns: 1fr 52px 1fr;
          align-items: end;
          justify-items: center;
          padding-top: 6px;
        }
        .hardware-row > span { width: 62px; height: 4px; border-radius: 4px; background: #080b0e; box-shadow: 0 1px #47535c; }
        .hardware-row button {
          width: 44px;
          height: 30px;
          border: 1px solid #66727b;
          border-radius: 0 0 16px 16px;
          background: linear-gradient(#252e35, #0b1014);
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
        }
        .hardware-row button i {
          display: inline-block;
          width: 8px;
          height: 8px;
          border: 1px solid var(--cyan);
          transform: rotate(45deg);
        }
        .hint {
          margin: 10px 0 0;
          text-align: center;
          color: #6a7882;
          font: 7px var(--font-mono);
          letter-spacing: .15em;
        }
        .inventory-strip {
          height: 42px;
          padding: 0 12px;
          display: grid;
          grid-template-columns: 1fr 1fr;
          border-bottom: 1px solid var(--line);
          background: #070d14;
        }
        .inventory-strip span { display: flex; align-items: center; justify-content: space-between; padding-right: 10px; }
        .inventory-strip span + span { padding-left: 10px; border-left: 1px solid var(--line); }
        .inventory-strip small { color: var(--muted); font: 6px var(--font-mono); letter-spacing: .1em; }
        .inventory-strip b { color: var(--cyan); font: 9px var(--font-mono); }
        .card { padding: 12px; margin-top: 10px; border: 1px solid var(--line); background: var(--panel); border-radius: 4px; }
        .card.featured { border-color: var(--cyan); box-shadow: inset 3px 0 var(--cyan); }
        .card-title { display: flex; justify-content: space-between; align-items: center; }
        .card-title small, .challenge-top small, .mission-copy small { color: var(--pink); font: 7px var(--font-mono); letter-spacing: .12em; font-weight: 700; }
        .card h2 { margin: 3px 0; font-size: 15px; line-height: 1.1; text-transform: uppercase; color: var(--white); font-weight: 700; }
        .price { color: var(--cyan); font: 700 16px var(--font-mono); }
        .sparkline { position: relative; height: 36px; margin: 6px 0; }
        .sparkline svg { width: 100%; height: 100%; overflow: visible; }
        .sparkline path { fill: none; stroke: var(--cyan); stroke-width: 2; vector-effect: non-scaling-stroke; }
        .sparkline .fill { stroke: none; fill: rgba(0, 229, 255, 0.08); }
        .sparkline em { position: absolute; top: 0; right: 0; color: var(--green); font: 7px var(--font-mono); font-style: normal; }
        .own { display: flex; justify-content: space-between; color: var(--muted); font: 7px var(--font-mono); margin: 6px 0; }
        .own b { color: var(--white); }
        .stepper { height: 34px; margin: 8px 0; display: grid; grid-template-columns: 34px 1fr 34px; align-items: center; text-align: center; border: 1px solid var(--line); background: #080d14; border-radius: 4px; }
        .stepper button { height: 100%; border: 0; background: var(--raised); color: var(--cyan); font-size: 18px; cursor: pointer; }
        .stepper button:hover { background: #1a2736; }
        .stepper b { font: 10px var(--font-mono); color: var(--white); }
        .actions { display: flex; gap: 6px; margin-top: 8px; }
        .button { min-height: 34px; padding: 0 10px; display: inline-flex; gap: 5px; justify-content: center; align-items: center; border: 1px solid var(--line); background: var(--raised); color: var(--muted); font: 700 8px var(--font-mono); letter-spacing: .08em; cursor: pointer; transition: .12s; border-radius: 3px; }
        .button:hover { filter: brightness(1.25); }
        .button.primary { flex: 1; border-color: var(--cyan); color: var(--ink); background: var(--cyan); font-weight: 700; }
        .button.danger { border-color: var(--pink); color: var(--pink); background: rgba(255, 0, 110, 0.08); }
        .button.wide { width: 100%; min-height: 38px; }
        .section-heading { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
        .section-heading b { display: block; margin-top: 3px; font: 700 11px var(--font-mono); color: var(--white); }
        .secure { padding: 4px 6px; color: var(--green); border: 1px solid var(--green); font: 6px var(--font-mono); }
        .capacity { display: grid; grid-template-columns: 1fr 60px 1fr; gap: 7px; align-items: center; margin-bottom: 14px; font: 6px var(--font-mono); color: var(--muted); }
        .capacity span:last-child { text-align: right; }
        .capacity b { display: block; color: white; margin-top: 2px; font-size: 9px; }
        .capacity i { height: 4px; background: var(--line); display: block; border-radius: 2px; }
        .capacity u { display: block; height: 100%; background: var(--cyan); border-radius: 2px; }
        .transfer-grid { display: grid; grid-template-columns: 1fr 24px 1fr; gap: 6px; }
        .transfer-grid > div > small { display: block; margin-bottom: 6px; color: var(--muted); font: 7px var(--font-mono); }
        .item { width: 100%; min-height: 68px; padding: 8px; display: flex; flex-direction: column; text-align: left; justify-content: space-between; border: 1px solid var(--line); background: var(--panel); cursor: pointer; border-radius: 4px; color: inherit; }
        .item + .item { margin-top: 6px; }
        .item.active { color: var(--cyan); border-color: var(--cyan); box-shadow: inset 2px 0 var(--cyan); background: #0c1622; }
        .item span { font-size: 9px; text-transform: uppercase; font-weight: 700; }
        .item small { display: block; color: var(--muted); font: 6px var(--font-mono); margin-top: 4px; }
        .item > b { color: var(--white); font: 8px var(--font-mono); }
        .transfer-arrows { display: flex; flex-direction: column; align-items: center; justify-content: center; color: var(--cyan); font: 12px var(--font-mono); gap: 8px; }
        .move-summary { margin: 12px 0 8px; padding: 8px 10px; display: flex; justify-content: space-between; border: 1px solid var(--line); background: #080e14; border-radius: 4px; }
        .move-summary b { display: block; margin-top: 2px; font: 8px var(--font-mono); color: var(--white); }
        .challenge-top { display: flex; gap: 10px; align-items: flex-start; }
        .challenge-top .number { color: var(--cyan); font: 20px var(--font-mono); font-weight: 700; line-height: 1; }
        .challenge-top h2 { font-size: 15px; margin: 0; color: var(--white); }
        .metric { margin-top: 12px; display: flex; justify-content: space-between; color: var(--muted); font: 7px var(--font-mono); }
        .metric b { color: white; }
        .progress { height: 4px; margin-top: 6px; background: var(--line); border-radius: 2px; overflow: hidden; }
        .progress i { display: block; height: 100%; background: var(--pink); box-shadow: 0 0 8px var(--pink); }
        .reward { margin-top: 10px; display: flex; justify-content: space-between; font: 7px var(--font-mono); color: var(--muted); }
        .reward b { color: var(--gold); font-size: 11px; }
        .mission-hero { margin-top: 8px; border: 1px solid var(--line); background: var(--panel); border-radius: 4px; overflow: hidden; }
        .mission-map { position: relative; height: 95px; overflow: hidden; background: #111c24; background-image: linear-gradient(34deg, transparent 48%, #223441 49% 52%, transparent 53%), linear-gradient(-22deg, transparent 48%, #223441 49% 52%, transparent 53%); }
        .road { position: absolute; background: #314858; }
        .road.r1 { width: 150%; height: 12px; left: -20px; top: 40px; transform: rotate(-11deg); }
        .road.r2 { width: 12px; height: 150%; left: 65%; top: -20px; transform: rotate(20deg); }
        .map-pin { position: absolute; left: 56%; top: 32%; width: 18px; height: 18px; border: 1px solid var(--pink); transform: rotate(45deg); background: rgba(255, 0, 110, 0.2); }
        .map-pin span { display: block; width: 6px; height: 6px; margin: 5px; background: var(--pink); }
        .distance { position: absolute; right: 6px; bottom: 6px; padding: 3px 5px; background: var(--ink); color: var(--cyan); font: 7px var(--font-mono); border-radius: 2px; }
        .mission-copy, .objectives, .mission-reward { padding: 10px; border-top: 1px solid var(--line); }
        .mission-copy p { margin: 4px 0 0; color: var(--muted); font: 7px var(--font-mono); }
        .objectives > small { display: block; margin-bottom: 6px; color: var(--muted); font: 6px var(--font-mono); }
        .objectives span { display: flex; gap: 8px; padding: 4px 0; color: var(--muted); font: 7px var(--font-mono); }
        .objectives span b { color: white; font-weight: 400; }
        .objectives .done, .objectives .done b { color: var(--green); text-decoration: line-through; }
        .mission-reward { display: flex; gap: 30px; }
        .mission-reward b { display: block; margin-top: 2px; color: var(--gold); font: 10px var(--font-mono); }
        .mission-hero > .actions { padding: 0 10px 10px; }
        .notification-shade { position: absolute; z-index: 20; top: 30px; left: 0; right: 0; bottom: 0; padding: 6px 12px 20px; overflow: hidden; background: linear-gradient(180deg, #101923 0%, #080d12 65%, #05080b 100%); animation: shade-down .2s ease-out; }
        @keyframes shade-down { from { transform: translateY(-100%); opacity: .5; } to { transform: translateY(0); opacity: 1; } }
        .shade-handle { width: 44px; height: 5px; margin: 0 auto 8px; border-radius: 3px; background: var(--muted); opacity: .6; cursor: pointer; transition: opacity .15s, background .15s, transform .15s; }
        .shade-handle:hover { opacity: 1; background: var(--cyan); transform: scaleY(1.3); }
        .shade-heading { height: 40px; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--line); }
        .shade-heading small { display: block; color: var(--cyan); font: 6px var(--font-mono); letter-spacing: .12em; }
        .shade-heading b { display: block; margin-top: 2px; font-size: 15px; text-transform: uppercase; color: var(--white); }
        .quick-controls { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin: 8px 0; }
        .quick-controls button { height: 48px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; border: 1px solid var(--line); border-radius: 4px; background: var(--raised); color: var(--cyan); cursor: pointer; }
        .quick-controls button:hover { background: #162432; }
        .quick-controls button span { color: var(--muted); font: 6px var(--font-mono); letter-spacing: .08em; }
        .message-tabs { height: 34px; display: grid; grid-template-columns: repeat(4, 1fr); border-radius: 4px; overflow: hidden; background: #05090d; margin: 6px 0; }
        .message-tabs button { border: 0; background: transparent; color: var(--muted); font: 7px var(--font-mono); cursor: pointer; transition: .15s; }
        .message-tabs button.active { color: var(--cyan); background: var(--raised); }
        .shade-messages { height: calc(100% - 150px); overflow-y: auto; scrollbar-width: thin; scrollbar-color: var(--cyan) transparent; padding-right: 4px; }
        .message-card { position: relative; padding: 10px; margin-bottom: 8px; border: 1px solid var(--line); background: #131c25; border-radius: 4px; }
        .message-card.alert { border-left: 3px solid var(--pink); }
        .message-card.market { border-left: 3px solid var(--green); }
        .message-card.info { border-left: 3px solid var(--cyan); }
        .message-card.system { border-left: 3px solid var(--gold); }
        .message-meta { display: flex; justify-content: space-between; color: var(--muted); font: 6px var(--font-mono); }
        .message-card.alert .message-meta span { color: var(--pink); }
        .message-card h2 { margin: 6px 0 4px; font-size: 13px; color: var(--white); }
        .message-card p { margin: 4px 0 6px; color: #9aa7b1; font: 7px/1.5 var(--font-mono); }
        .settings section { margin-bottom: 14px; }
        .settings-title { height: 28px; display: flex; align-items: center; gap: 8px; border-bottom: 1px solid var(--line); }
        .settings-title span { color: var(--cyan); font: 7px var(--font-mono); }
        .settings-title b { font: 8px var(--font-mono); color: var(--white); }
        .range { display: block; padding: 8px 0 4px; }
        .range > span { display: flex; justify-content: space-between; font: 7px var(--font-mono); }
        .range span b { color: var(--cyan); }
        .range input { width: 100%; height: 20px; margin: 3px 0 0; accent-color: var(--cyan); cursor: pointer; }
        .setting-row { width: 100%; min-height: 42px; padding: 0; display: flex; justify-content: space-between; align-items: center; text-align: left; border: 0; border-bottom: 1px solid var(--line); background: transparent; cursor: pointer; color: inherit; }
        .setting-row b { display: block; margin-top: 2px; font: 8px var(--font-mono); color: var(--white); }
        .setting-row small { color: var(--muted); font: 6px var(--font-mono); }
        .toggle { width: 38px; height: 20px; padding: 2px; border: 1px solid var(--line); background: var(--raised); cursor: pointer; border-radius: 10px; position: relative; }
        .toggle i { display: block; width: 14px; height: 14px; background: var(--muted); transition: .15s; border-radius: 50%; }
        .toggle.on { border-color: var(--cyan); background: #072630; }
        .toggle.on i { transform: translateX(18px); background: var(--cyan); }
        .simple-content { height: calc(100% - 46px); padding: 36px 18px; text-align: center; background: radial-gradient(circle at 50% 30%, #10232c, transparent 40%); box-sizing: border-box; }
        .simple-icon { width: 64px; height: 64px; margin: 0 auto 14px; display: grid; place-items: center; color: var(--cyan); border: 1px solid var(--cyan); transform: rotate(45deg); border-radius: 4px; }
        .simple-icon .icon { transform: rotate(-45deg); }
        .simple-content h2 { margin-top: 8px; font-size: 20px; color: var(--white); }
        .simple-content p { color: var(--muted); font: 8px/1.6 var(--font-mono); max-width: 240px; margin: 6px auto; }
        .simple-content .button { margin-top: 16px; min-width: 130px; }
        /* FM Radio App Specific Styles */
        .radio-hero { padding: 14px; border: 1px solid var(--cyan); background: linear-gradient(135deg, #091a24 0%, #060b10 100%); border-radius: 6px; box-shadow: inset 0 0 20px rgba(0, 229, 255, 0.08); margin-bottom: 12px; }
        .radio-meta { display: flex; justify-content: space-between; align-items: center; }
        .radio-meta small { color: var(--cyan); font: 7px var(--font-mono); letter-spacing: .15em; }
        .on-air { padding: 3px 6px; border-radius: 2px; font: 700 6px var(--font-mono); }
        .on-air.live { background: rgba(56, 242, 140, 0.15); color: var(--green); border: 1px solid var(--green); }
        .on-air.off { background: rgba(255, 0, 110, 0.15); color: var(--pink); border: 1px solid var(--pink); }
        .radio-title { font-size: 22px; font-weight: 700; color: var(--white); margin: 6px 0 2px; }
        .radio-genre { color: var(--muted); font: 7px var(--font-mono); }
        .radio-eq { display: flex; align-items: flex-end; justify-content: space-between; height: 32px; gap: 3px; margin: 12px 0 6px; padding: 4px 6px; background: rgba(0, 0, 0, 0.3); border-radius: 4px; }
        .radio-eq-bar { flex: 1; background: var(--cyan); border-radius: 1px; min-height: 4px; }
        .radio-eq.playing .radio-eq-bar { animation: eq-pulse 0.6s infinite ease-in-out alternate; }
        .radio-eq.playing .radio-eq-bar:nth-child(2n) { animation-duration: 0.45s; }
        .radio-eq.playing .radio-eq-bar:nth-child(3n) { animation-duration: 0.75s; }
        .radio-eq.playing .radio-eq-bar:nth-child(4n) { animation-duration: 0.55s; }
        @keyframes eq-pulse { 0% { height: 15%; } 100% { height: 95%; } }
        .radio-controls { display: flex; justify-content: center; align-items: center; gap: 12px; margin: 10px 0; }
        .radio-ctrl-btn { width: 44px; height: 44px; border-radius: 50%; border: 1px solid var(--line); background: var(--raised); color: var(--white); display: grid; place-items: center; cursor: pointer; }
        .radio-ctrl-btn:hover { border-color: var(--cyan); color: var(--cyan); }
        .radio-ctrl-btn.play { width: 52px; height: 52px; border-color: var(--cyan); background: var(--cyan); color: var(--ink); box-shadow: 0 0 12px rgba(0, 229, 255, 0.4); }
        .radio-station-card { padding: 10px 12px; margin-bottom: 6px; border: 1px solid var(--line); background: var(--panel); border-radius: 4px; display: flex; justify-content: space-between; align-items: center; cursor: pointer; transition: .12s; color: inherit; }
        .radio-station-card:hover { border-color: #31485c; }
        .radio-station-card.active { border-color: var(--cyan); background: #0c1822; box-shadow: inset 3px 0 var(--cyan); }
        .radio-station-card strong { display: block; font-size: 11px; color: var(--white); }
        .radio-station-card small { color: var(--muted); font: 7px var(--font-mono); }
        .radio-station-card .freq { color: var(--cyan); font: 700 9px var(--font-mono); }
        /* Live Location App Specific Styles */
        .loc-hero { padding: 16px; border: 1px solid var(--green); background: linear-gradient(145deg, #071815 0%, #050b09 100%); border-radius: 6px; margin-bottom: 12px; }
        .loc-district-name { font-size: 24px; font-weight: 700; color: var(--green); letter-spacing: .08em; text-transform: uppercase; margin: 4px 0; }
        .loc-coords { color: var(--white); font: 700 11px var(--font-mono); margin: 4px 0; }
        .loc-turf { color: var(--muted); font: 7px var(--font-mono); }
        .poi-card { padding: 10px; margin-bottom: 6px; border: 1px solid var(--line); background: var(--panel); border-radius: 4px; display: flex; justify-content: space-between; align-items: center; }
        .poi-card b { display: block; font-size: 10px; color: var(--white); }
        .poi-card small { color: var(--muted); font: 7px var(--font-mono); }
      `;
      document.head.appendChild(style);
    }

    // 1. Mini-Game Canvas Modal (#vc-minigame-modal)
    let mgModal = document.getElementById('vc-minigame-modal');
    if (!mgModal) {
      mgModal = document.createElement('div');
      mgModal.id = 'vc-minigame-modal';
      mgModal.innerHTML = `
        <div class="vc-comic-window">
          <div class="vc-modal-header">
            <div>
              <div class="vc-modal-title" id="vc-mg-title">GRAND THEFT ARGON MINI-GAME</div>
              <div id="vc-mg-desc" style="font-family:'Courier New',monospace;font-size:12px;font-weight:700;color:#fff;text-shadow:1px 1px 0 #05020a;"></div>
            </div>
            <div class="vc-modal-subtitle" id="vc-mg-stage">STAGE 1 / 3</div>
          </div>
          <div class="vc-modal-body">
            <canvas id="vc-minigame-canvas" width="700" height="360"></canvas>
            <div class="vc-minigame-footer">
              <div id="vc-mg-hint" style="color:#00f6ff;font-weight:700;">
                TIP: Click/Drag on Canvas or press [SPACE] / [1][2][3] to perform action!
              </div>
              <div style="display:flex;gap:8px;">
                <button type="button" class="vc-btn vc-btn-green" id="vc-mg-instant-btn" title="Deterministic Quick Complete">[SPACE] ACTION / AUTO-COMPLETE</button>
                <button type="button" class="vc-btn vc-btn-pink" id="vc-mg-cancel-btn">[ESC] ABORT</button>
              </div>
            </div>
          </div>
        </div>
      `;
      document.body.appendChild(mgModal);
    }
    this.mgModalEl = mgModal;
    this.mgCanvas = document.getElementById('vc-minigame-canvas');
    this.mgCtx = this.mgCanvas ? this.mgCanvas.getContext('2d') : null;

    // 2. CyberCell 2001 Retro Smartphone Modal (#vc-smartphone-modal)
    let phoneModal = document.getElementById('vc-smartphone-modal');
    if (!phoneModal) {
      phoneModal = document.createElement('div');
      phoneModal.id = 'vc-smartphone-modal';
      phoneModal.innerHTML = `
        <div class="vc-phone-backdrop" id="vc-phone-backdrop"></div>
        <div class="device-wrap">
          <div class="antenna"></div>
          <div class="device">
            <div class="speaker"><i></i><i></i><i></i><i></i><i></i></div>
            <div class="brand"><span>ARGON</span><small>CYBERCELL // 2001</small></div>
            <div class="display" id="vc-phone-display"></div>
            <div class="hardware-row">
              <span></span>
              <button type="button" id="vc-phone-hw-home" aria-label="Home"><i></i></button>
              <span></span>
            </div>
          </div>
          <p class="hint">TAP STATUS BAR FOR NOTIFICATIONS · ESC TO CLOSE</p>
        </div>
      `;
      document.body.appendChild(phoneModal);
    }
    this.phoneModalEl = phoneModal;
    this.phoneDisplayEl = document.getElementById('vc-phone-display');
    this.pdaModalEl = phoneModal; // Backward-compatibility alias

    // 3. Contextual Proximity Prompt Banner (#vc-economy-prompt)
    let ctxPrompt = document.getElementById('vc-economy-prompt');
    if (!ctxPrompt) {
      ctxPrompt = document.createElement('div');
      ctxPrompt.id = 'vc-economy-prompt';
      document.body.appendChild(ctxPrompt);
    }
    this.ctxPromptEl = ctxPrompt;

    // 4. Active Rampage & Combo Overlays
    let rampBanner = document.getElementById('vc-rampage-banner');
    if (!rampBanner) {
      rampBanner = document.createElement('div');
      rampBanner.id = 'vc-rampage-banner';
      document.body.appendChild(rampBanner);
    }
    this.rampageBannerEl = rampBanner;

    let comboPopup = document.getElementById('vc-combo-popup');
    if (!comboPopup) {
      comboPopup = document.createElement('div');
      comboPopup.id = 'vc-combo-popup';
      document.body.appendChild(comboPopup);
    }
    this.comboPopupEl = comboPopup;
  }

  _bindGlobalEvents() {
    if (typeof window === 'undefined' || typeof document === 'undefined') return;

    // Mini-game buttons
    const instantBtn = document.getElementById('vc-mg-instant-btn');
    if (instantBtn) {
      instantBtn.addEventListener('click', () => {
        this._advanceOrCompleteMiniGameStep();
      });
    }
    const cancelBtn = document.getElementById('vc-mg-cancel-btn');
    if (cancelBtn) {
      cancelBtn.addEventListener('click', () => {
        this.cancelActiveMiniGame();
      });
    }

    // Phone hardware home button and backdrop
    const hwHomeBtn = document.getElementById('vc-phone-hw-home');
    if (hwHomeBtn) {
      hwHomeBtn.addEventListener('click', () => {
        if (this.notificationsOpen) {
          this.notificationsOpen = false;
          this._playSFX('ui_tab');
          this._renderPhone();
        } else if (this.currentScreen !== 'home') {
          this.navigateTo('home');
        } else {
          this.closePhone();
        }
      });
    }
    const backdrop = document.getElementById('vc-phone-backdrop');
    if (backdrop) {
      backdrop.addEventListener('click', () => {
        this.closePhone();
      });
    }

    // Escape key closes notification shade, navigates home, or closes phone
    window.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        if (this.activeMiniGame) {
          this.cancelActiveMiniGame();
        } else if (this.phoneOpen) {
          if (this.notificationsOpen) {
            this.notificationsOpen = false;
            this._renderPhone();
          } else if (this.currentScreen !== 'home') {
            this.navigateTo('home');
          } else {
            this.closePhone();
          }
        }
      }
    });

    // Contextual prompt click
    if (this.ctxPromptEl) {
      this.ctxPromptEl.addEventListener('click', () => {
        this._triggerNearbyContext();
      });
    }

    // Canvas pointer interaction
    if (this.mgCanvas) {
      const getCanvasPos = (clientX, clientY) => {
        const rect = this.mgCanvas.getBoundingClientRect();
        return {
          x: ((clientX - rect.left) / Math.max(1, rect.width)) * this.mgCanvas.width,
          y: ((clientY - rect.top) / Math.max(1, rect.height)) * this.mgCanvas.height
        };
      };

      this.mgCanvas.addEventListener('pointerdown', (e) => {
        if (!this.activeMiniGame) return;
        const pos = getCanvasPos(e.clientX, e.clientY);
        this.pointerState.down = true;
        this.pointerState.x = pos.x;
        this.pointerState.y = pos.y;
        this.pointerState.startX = pos.x;
        this.pointerState.startY = pos.y;
        this._handleMiniGamePointerDown(pos.x, pos.y);
      });

      window.addEventListener('pointermove', (e) => {
        if (!this.activeMiniGame || !this.pointerState.down) return;
        const pos = getCanvasPos(e.clientX, e.clientY);
        this.pointerState.x = pos.x;
        this.pointerState.y = pos.y;
        this._handleMiniGamePointerMove(pos.x, pos.y);
      });

      window.addEventListener('pointerup', () => {
        this.pointerState.down = false;
      });
    }
  }

  _playSFX(name) {
    if (this.callbacks.onPlaySFX) {
      try {
        this.callbacks.onPlaySFX(name);
      } catch (_) {}
    }
  }

  _playVoice(line, speaker = 'PAGER') {
    if (this.callbacks.onPlayVoice) {
      try {
        this.callbacks.onPlayVoice(line, speaker);
      } catch (_) {}
    }
  }

  _callout(text, speaker = 'VICE PAGER', color = '#00f6ff') {
    if (this.callbacks.onCallout) {
      try {
        this.callbacks.onCallout(text, speaker, color);
      } catch (_) {}
    }
  }

  _getPlayerCash(playerState) {
    const ps = playerState || this.lastPlayerState;
    if (ps && typeof ps.cash === 'number') return ps.cash;
    if (ps && typeof ps.money === 'number') return ps.money;
    if (this.combatSystem && typeof this.combatSystem.cash === 'number') return this.combatSystem.cash;
    return this._internalCash ?? 2500;
  }

  _addPlayerCash(arg1, arg2 = '', arg3 = '') {
    let ps = this.lastPlayerState;
    let delta = 0;
    let reason = '';
    if (typeof arg1 === 'object' && arg1 !== null) {
      ps = arg1;
      delta = Number(arg2) || 0;
      reason = String(arg3 || '');
    } else {
      delta = Number(arg1) || 0;
      reason = String(arg2 || '');
    }

    if (this.combatSystem && typeof this.combatSystem.addCash === 'function') {
      try {
        this.combatSystem.addCash(delta);
      } catch (_) {}
    }
    if (ps) {
      if (typeof ps.cash === 'number') {
        ps.cash = Math.max(0, ps.cash + delta);
      } else if (typeof ps.money === 'number') {
        ps.money = Math.max(0, ps.money + delta);
      } else {
        ps.cash = Math.max(0, 2500 + delta);
      }
    }
    this._internalCash = Math.max(0, (this._internalCash ?? 2500) + delta);
    if (this.callbacks.onCashChange) {
      try {
        this.callbacks.onCashChange(delta, reason, this._getPlayerCash(ps));
      } catch (_) {}
    }
  }

  _grantWeaponOrAmmo(weaponId, ammoAmount = 6) {
    const resolvedId =
      weaponId === 'chainsaw' ? 'stun_baton' : weaponId === 'python' ? 'revolver' : weaponId;
    if (this.combatSystem) {
      if (resolvedId === 'molotov' && typeof this.combatSystem.addMolotovs === 'function') {
        this.combatSystem.addMolotovs(ammoAmount);
      } else if (typeof this.combatSystem.addAmmo === 'function') {
        this.combatSystem.addAmmo(resolvedId, ammoAmount);
      } else if (typeof this.combatSystem.addWeaponAmmo === 'function') {
        this.combatSystem.addWeaponAmmo(resolvedId, ammoAmount);
      } else if (typeof this.combatSystem.giveWeapon === 'function') {
        this.combatSystem.giveWeapon(resolvedId, ammoAmount);
      } else if (typeof this.combatSystem.unlockWeapon === 'function') {
        this.combatSystem.unlockWeapon(resolvedId, ammoAmount);
      } else if (this.combatSystem.weapons && this.combatSystem.weapons[resolvedId]) {
        const w = this.combatSystem.weapons[resolvedId];
        w.unlocked = true;
        if (typeof w.ammo === 'number') w.ammo += ammoAmount;
      }
    }
    const ps = this.lastPlayerState;
    if (ps && ps.weapons && ps.weapons[resolvedId]) {
      ps.weapons[resolvedId].unlocked = true;
      ps.weapons[resolvedId].ammo = (ps.weapons[resolvedId].ammo || 0) + ammoAmount;
    }
  }

  _triggerPoliceWanted(minStars = 1, reason = 'ACPD METRO DISPATCH') {
    const ps = this.lastPlayerState;
    if (ps && typeof ps.wantedStars === 'number') {
      ps.wantedStars = Math.max(ps.wantedStars, minStars);
    }
    if (this.combatSystem && typeof this.combatSystem.setWantedLevel === 'function') {
      this.combatSystem.setWantedLevel(minStars, reason);
    } else if (this.combatSystem && typeof this.combatSystem.addWantedStars === 'function') {
      this.combatSystem.addWantedStars(minStars);
    }
  }

  // ============================================================================
  // PUBLIC MODAL STATE & INSTANT TEST COMPLETION
  // ============================================================================

  isModalOpen() {
    return Boolean(this.activeMiniGame || this.phoneOpen || this.pdaOpen);
  }

  closeActiveModal() {
    if (this.activeMiniGame) this.cancelActiveMiniGame();
    if (this.phoneOpen) this.closePhone();
    if (this.pdaOpen) this.togglePDA(false);
  }

  completeActiveMiniGameInstantly() {
    if (!this.activeMiniGame) return false;
    this._finishMiniGameSuccess();
    return true;
  }

  cancelActiveMiniGame() {
    if (!this.activeMiniGame) return;
    const cb = this.activeMiniGame.onCancel;
    this.activeMiniGame = null;
    if (this.mgModalEl) this.mgModalEl.classList.remove('vc-open');
    this.interactCooldown = 1.2;
    this._playSFX('ui_cancel');
    if (typeof cb === 'function') {
      try {
        cb();
      } catch (_) {}
    }
  }

  // ============================================================================
  // MINI-GAME 1: HOTWIRING 80s EXOTICS (CHEETAH / INFERNUS)
  // ============================================================================

  startHotwireMiniGame(vehicle, onSuccess, onCancel) {
    if (this.pdaOpen) this.togglePDA(false);
    const carName = (vehicle && (vehicle.name || vehicle.model || vehicle.type)) || '80s V12 EXOTIC SUPERCAR';

    this.activeMiniGame = {
      type: 'hotwire',
      title: `HOTWIRE EXOTIC: ${String(carName).toUpperCase()}`,
      subtitle: 'Bypass the 1986 Alpine Alarm before ACPD Dispatch arrives!',
      stage: 1,
      maxStage: 3,
      timer: 18.0,
      maxTimer: 18.0,
      vehicle,
      onSuccess,
      onCancel,
      sparks: [],
      data: {
        screws: [
          { x: 195, y: 85, unscrewed: false },
          { x: 505, y: 85, unscrewed: false },
          { x: 195, y: 275, unscrewed: false },
          { x: 505, y: 275, unscrewed: false }
        ],
        wires: [
          { id: 'pink', label: 'IGNITION 12V (NEON PINK)', y: 135, color: '#ff2a9d', progress: 0, twisted: false },
          { id: 'cyan', label: 'STARTER SOLENOID (ELECTRIC CYAN)', y: 225, color: '#00f6ff', progress: 0, twisted: false }
        ],
        fuseTurn: 0
      }
    };

    this._openMiniGameModal();
    this._playSFX('alarm_chirp');
    this._callout(`HOTWIRING ${String(carName).toUpperCase()} — POP THE COLUMN & TWIST IGNITION WIRES!`, 'STREET MECHANIC');
  }

  // ============================================================================
  // MINI-GAME 2: GAS STATION MOLOTOV ASSEMBLY (ARGON GAS '86)
  // ============================================================================

  startMolotovMiniGame(onSuccess, onCancel) {
    if (this.pdaOpen) this.togglePDA(false);

    this.activeMiniGame = {
      type: 'molotov',
      title: "ARGON GAS '86 — HIGH-OCTANE MOLOTOV ASSEMBLY",
      subtitle: 'Fill 3 glass bottles to the green 85% target zone, stuff paisley wicks & flick the lighter!',
      stage: 1,
      maxStage: 2,
      timer: 25.0,
      maxTimer: 25.0,
      onSuccess,
      onCancel,
      sparks: [],
      data: {
        activeBottle: 0,
        bottles: [
          { x: 185, fill: 0.15, wicked: false, lit: false },
          { x: 350, fill: 0.10, wicked: false, lit: false },
          { x: 515, fill: 0.12, wicked: false, lit: false }
        ],
        lighterFlicked: false
      }
    };

    this._openMiniGameModal();
    this._playSFX('gas_pump');
    this._callout("ARGON GAS '86: PUMP OCTANE INTO BOTTLES & STUFF BANDANA WICKS FOR +6 MOLOTOVS!", 'UMBERTO');
  }

  // ============================================================================
  // MINI-GAME 3: DUMPSTER DIVING & BEACH COOLER STASH SEARCH
  // ============================================================================

  startStashMiniGame(stashInfo = {}, onSuccess, onCancel) {
    if (this.pdaOpen) this.togglePDA(false);
    const isBeach = stashInfo && stashInfo.type === 'beach_stash';
    const stashTitle = (stashInfo && stashInfo.name) || (isBeach ? 'OCEAN BEACH BURIED COOLER' : 'LITTLE HAITI MOTEL DUMPSTER');

    this.activeMiniGame = {
      type: 'stash',
      title: `STASH RUMMAGE: ${String(stashTitle).toUpperCase()}`,
      subtitle: isBeach
        ? 'Flip the cooler lid & brush aside coconuts and ice packs to grab smuggled loot!'
        : 'Flip the heavy dumpster lid & drag aside trash bags to uncover syndicate contraband!',
      stage: 1,
      maxStage: 2,
      timer: 20.0,
      maxTimer: 20.0,
      stashInfo,
      onSuccess,
      onCancel,
      sparks: [],
      data: {
        isBeach,
        lidOpen: false,
        debris: [
          { id: 0, x: 230, y: 150, r: 54, cleared: false, label: isBeach ? 'ICE PACK' : 'TRASH BAG', color: isBeach ? '#00b4d8' : '#2b9348' },
          { id: 1, x: 355, y: 135, r: 58, cleared: false, label: isBeach ? 'COCONUT HUSK' : 'CARDBOARD', color: isBeach ? '#b08968' : '#bc6c25' },
          { id: 2, x: 470, y: 165, r: 54, cleared: false, label: isBeach ? 'KELP BUNDLE' : 'GARBAGE SACK', color: isBeach ? '#38b000' : '#495057' },
          { id: 3, x: 290, y: 230, r: 56, cleared: false, label: isBeach ? 'DRIFTWOOD' : 'OLD TIRE', color: isBeach ? '#9c6644' : '#343a40' },
          { id: 4, x: 420, y: 235, r: 54, cleared: false, label: isBeach ? 'SEA SHELLS' : 'NEON SCRAP', color: isBeach ? '#ffafcc' : '#7209b7' }
        ],
        lootClaimed: false
      }
    };

    this._openMiniGameModal();
    this._playSFX('stash_open');
    this._callout(`SEARCHING ${String(stashTitle).toUpperCase()} — CLEAR DEBRIS FOR WEAPONS & CONTRABAND!`, 'VICE PAGER');
  }

  _openMiniGameModal() {
    if (!this.mgModalEl || !this.activeMiniGame) return;
    this.mgModalEl.classList.add('vc-open');
    this._syncMiniGameHeader();
    this._renderMiniGameCanvas();
  }

  _syncMiniGameHeader() {
    if (!this.activeMiniGame) return;
    const titleEl = document.getElementById('vc-mg-title');
    const descEl = document.getElementById('vc-mg-desc');
    const stageEl = document.getElementById('vc-mg-stage');
    if (titleEl) titleEl.textContent = this.activeMiniGame.title;
    if (descEl) descEl.textContent = this.activeMiniGame.subtitle;
    if (stageEl) {
      stageEl.textContent = `STAGE ${this.activeMiniGame.stage} / ${this.activeMiniGame.maxStage}  |  ${this.activeMiniGame.timer.toFixed(1)}s`;
    }
  }

  // ============================================================================
  // MINI-GAME INTERACTION & STEP ADVANCEMENT
  // ============================================================================

  _addSparks(x, y, color = '#ffe600', count = 14) {
    if (!this.activeMiniGame) return;
    for (let i = 0; i < count; i++) {
      const angle = (Math.PI * 2 * i) / count + Math.random() * 0.5;
      const speed = 60 + Math.random() * 140;
      this.activeMiniGame.sparks.push({
        x,
        y,
        vx: Math.cos(angle) * speed,
        vy: Math.sin(angle) * speed,
        life: 0.45 + Math.random() * 0.25,
        color
      });
    }
  }

  _handleMiniGamePointerDown(x, y) {
    const mg = this.activeMiniGame;
    if (!mg) return;

    if (mg.type === 'hotwire') {
      if (mg.stage === 1) {
        // Unscrew the nearest screw or clicked screw
        let hit = false;
        for (const s of mg.data.screws) {
          if (!s.unscrewed && Math.hypot(x - s.x, y - s.y) < 58) {
            s.unscrewed = true;
            hit = true;
            this._addSparks(s.x, s.y, '#00f6ff', 12);
            this._playSFX('ratchet_click');
            break;
          }
        }
        if (!hit) {
          const nextScrew = mg.data.screws.find((s) => !s.unscrewed);
          if (nextScrew) {
            nextScrew.unscrewed = true;
            this._addSparks(nextScrew.x, nextScrew.y, '#00f6ff', 12);
            this._playSFX('ratchet_click');
          }
        }
        if (mg.data.screws.every((s) => s.unscrewed)) {
          mg.stage = 2;
          this._playSFX('panel_pop');
        }
      } else if (mg.stage === 2) {
        for (const w of mg.data.wires) {
          if (!w.twisted && Math.abs(y - w.y) < 55) {
            w.progress = Math.min(1, w.progress + 0.55);
            this._addSparks(350, w.y, w.color, 16);
            this._playSFX('wire_spark');
            if (w.progress >= 1) w.twisted = true;
          }
        }
        if (mg.data.wires.every((w) => w.twisted)) {
          mg.stage = 3;
        }
      } else if (mg.stage === 3) {
        mg.data.fuseTurn = Math.min(1, mg.data.fuseTurn + 0.55);
        this._addSparks(350, 190, '#ffe600', 20);
        this._playSFX('engine_crank');
        if (mg.data.fuseTurn >= 1) {
          this._finishMiniGameSuccess();
        }
      }
    } else if (mg.type === 'molotov') {
      if (mg.stage === 1) {
        // Fill bottles toward 88%
        const b = mg.data.bottles.find((bt) => bt.fill < 0.85);
        if (b) {
          b.fill = Math.min(0.9, b.fill + 0.42);
          this._addSparks(b.x, 180, '#ff9e00', 10);
          this._playSFX('fuel_glug');
        }
        if (mg.data.bottles.every((bt) => bt.fill >= 0.82)) {
          mg.stage = 2;
        }
      } else if (mg.stage === 2) {
        const unwicked = mg.data.bottles.find((bt) => !bt.wicked);
        if (unwicked) {
          unwicked.wicked = true;
          this._addSparks(unwicked.x, 105, '#ff2a9d', 12);
          this._playSFX('cloth_stuff');
        } else {
          mg.data.lighterFlicked = true;
          for (const bt of mg.data.bottles) bt.lit = true;
          this._addSparks(350, 95, '#ffe600', 22);
          this._finishMiniGameSuccess();
        }
      }
    } else if (mg.type === 'stash') {
      if (mg.stage === 1) {
        mg.data.lidOpen = true;
        mg.stage = 2;
        this._addSparks(350, 90, '#39ff14', 16);
        this._playSFX('lid_slam');
      } else if (mg.stage === 2) {
        let hitDebris = mg.data.debris.find((d) => !d.cleared && Math.hypot(x - d.x, y - d.y) <= d.r + 22);
        if (!hitDebris) {
          hitDebris = mg.data.debris.find((d) => !d.cleared);
        }
        if (hitDebris) {
          hitDebris.cleared = true;
          this._addSparks(hitDebris.x, hitDebris.y, '#00f6ff', 14);
          this._playSFX('rummage_toss');
        }
        if (mg.data.debris.every((d) => d.cleared)) {
          this._finishMiniGameSuccess();
        }
      }
    }

    this._syncMiniGameHeader();
    this._renderMiniGameCanvas();
  }

  _handleMiniGamePointerMove(x, y) {
    const mg = this.activeMiniGame;
    if (!mg) return;

    if (mg.type === 'hotwire' && mg.stage === 2) {
      for (const w of mg.data.wires) {
        if (!w.twisted && Math.abs(y - w.y) < 48) {
          w.progress = Math.min(1, w.progress + 0.045);
          if (Math.random() < 0.35) this._addSparks(x, w.y, w.color, 3);
          if (w.progress >= 1) w.twisted = true;
        }
      }
      if (mg.data.wires.every((w) => w.twisted)) mg.stage = 3;
    } else if (mg.type === 'hotwire' && mg.stage === 3) {
      mg.data.fuseTurn = Math.min(1, mg.data.fuseTurn + 0.04);
      if (mg.data.fuseTurn >= 1) this._finishMiniGameSuccess();
    } else if (mg.type === 'molotov' && mg.stage === 1) {
      for (const b of mg.data.bottles) {
        if (Math.abs(x - b.x) < 62 && b.fill < 0.88) {
          b.fill = Math.min(0.9, b.fill + 0.032);
        }
      }
      if (mg.data.bottles.every((bt) => bt.fill >= 0.82)) mg.stage = 2;
    } else if (mg.type === 'stash' && mg.stage === 2) {
      for (const d of mg.data.debris) {
        if (!d.cleared && Math.hypot(x - d.x, y - d.y) < d.r) {
          d.cleared = true;
          this._addSparks(d.x, d.y, '#39ff14', 8);
        }
      }
      if (mg.data.debris.every((d) => d.cleared)) this._finishMiniGameSuccess();
    }
  }

  _advanceOrCompleteMiniGameStep() {
    const mg = this.activeMiniGame;
    if (!mg) return;

    if (mg.type === 'hotwire') {
      if (mg.stage === 1) {
        mg.data.screws.forEach((s) => { s.unscrewed = true; });
        mg.stage = 2;
        this._addSparks(350, 180, '#00f6ff', 18);
      } else if (mg.stage === 2) {
        mg.data.wires.forEach((w) => {
          w.progress = 1;
          w.twisted = true;
        });
        mg.stage = 3;
        this._addSparks(350, 180, '#ff2a9d', 20);
      } else {
        mg.data.fuseTurn = 1;
        this._finishMiniGameSuccess();
        return;
      }
    } else if (mg.type === 'molotov') {
      if (mg.stage === 1) {
        mg.data.bottles.forEach((b) => { b.fill = 0.88; });
        mg.stage = 2;
        this._addSparks(350, 200, '#ff9e00', 18);
      } else {
        mg.data.bottles.forEach((b) => {
          b.wicked = true;
          b.lit = true;
        });
        this._finishMiniGameSuccess();
        return;
      }
    } else if (mg.type === 'stash') {
      if (mg.stage === 1) {
        mg.data.lidOpen = true;
        mg.stage = 2;
      } else {
        mg.data.debris.forEach((d) => { d.cleared = true; });
        this._finishMiniGameSuccess();
        return;
      }
    }

    this._syncMiniGameHeader();
    this._renderMiniGameCanvas();
  }

  _finishMiniGameSuccess() {
    const mg = this.activeMiniGame;
    if (!mg) return;

    const { type, vehicle, stashInfo, onSuccess } = mg;
    this.activeMiniGame = null;
    if (this.mgModalEl) this.mgModalEl.classList.remove('vc-open');
    this.interactCooldown = 1.2;

    if (type === 'hotwire') {
      if (vehicle) {
        vehicle.locked = false;
        vehicle.hotwired = true;
      }
      this._addPlayerCash(350, 'EXOTIC HOTWIRE BONUS');
      this._playSFX('v12_roar');
      this._callout('V12 IGNITION HOTWIRED! EXOTIC SUPERCAR UNLOCKED (+$350)', 'HOTWIRE SUCCESS');
    } else if (type === 'molotov') {
      this._grantWeaponOrAmmo('molotov', 6);
      this._playSFX('molotov_ready');
      this._callout("ARGON GAS '86: +6 HIGH-OCTANE MOLOTOV COCKTAILS ADDED TO INVENTORY!", 'ARMORY');
    } else if (type === 'stash') {
      if (stashInfo && stashInfo.id) {
        this.stashCooldowns.set(stashInfo.id, 45.0);
      }
      this._addPlayerCash(1200, 'STASH CASH BUNDLE');
      this._grantWeaponOrAmmo('mac10', 150);
      this._grantWeaponOrAmmo('python', 18);
      if (this.getBriefcaseUsed() <= this.briefcaseCap - 2) {
        this.briefcase.miami_snow = (this.briefcase.miami_snow || 0) + 1;
        this.briefcase.starfish_dust = (this.briefcase.starfish_dust || 0) + 1;
      }
      this._playSFX('loot_jackpot');
      this._callout(
        'STASH JACKPOT: +$1,200 CASH, MAC-10 (+150 AMMO), COLT PYTHON & 2X CONTRABAND PACKAGES!',
        'STASH FOUND'
      );
    }

    if (typeof onSuccess === 'function') {
      try {
        onSuccess(vehicle || stashInfo || true);
      } catch (_) {}
    }
  }

  // ============================================================================
  // MINI-GAME HTML5 CANVAS RENDERER (COMIC-BOOK GRAND THEFT ARGON STYLE)
  // ============================================================================

  _renderMiniGameCanvas() {
    if (!this.mgCtx || !this.mgCanvas || !this.activeMiniGame) return;
    const ctx = this.mgCtx;
    const w = this.mgCanvas.width;
    const h = this.mgCanvas.height;
    const mg = this.activeMiniGame;

    ctx.clearRect(0, 0, w, h);

    // Retro 80s Sunset Grid Backdrop
    const bgGrad = ctx.createLinearGradient(0, 0, 0, h);
    bgGrad.addColorStop(0, '#140628');
    bgGrad.addColorStop(1, '#070210');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, w, h);

    ctx.strokeStyle = 'rgba(0, 246, 255, 0.12)';
    ctx.lineWidth = 1;
    for (let gx = 0; gx < w; gx += 35) {
      ctx.beginPath();
      ctx.moveTo(gx, 0);
      ctx.lineTo(gx, h);
      ctx.stroke();
    }
    for (let gy = 0; gy < h; gy += 35) {
      ctx.beginPath();
      ctx.moveTo(0, gy);
      ctx.lineTo(w, gy);
      ctx.stroke();
    }

    if (mg.type === 'hotwire') {
      this._drawHotwireCanvas(ctx, w, h, mg);
    } else if (mg.type === 'molotov') {
      this._drawMolotovCanvas(ctx, w, h, mg);
    } else if (mg.type === 'stash') {
      this._drawStashCanvas(ctx, w, h, mg);
    }

    // Alarm / Countdown Bar along bottom of canvas
    const pct = Math.max(0, Math.min(1, mg.timer / mg.maxTimer));
    ctx.fillStyle = '#05020a';
    ctx.fillRect(24, h - 28, w - 48, 16);
    ctx.fillStyle = pct > 0.35 ? '#00f6ff' : '#ff2a9d';
    ctx.fillRect(26, h - 26, (w - 52) * pct, 12);
    ctx.strokeStyle = '#ffe600';
    ctx.lineWidth = 2;
    ctx.strokeRect(24, h - 28, w - 48, 16);

    // Electric Sparks Overlay
    for (const sp of mg.sparks) {
      ctx.fillStyle = sp.color;
      ctx.fillRect(sp.x - 3, sp.y - 3, 6, 6);
    }
  }

  _drawHotwireCanvas(ctx, w, h, mg) {
    // 1. 1986 Italian V12 Leather Dashboard & Steering Column Shroud
    ctx.fillStyle = '#181326';
    ctx.strokeStyle = '#00f6ff';
    ctx.lineWidth = 4;
    ctx.fillRect(95, 34, 510, 278);
    ctx.strokeRect(95, 34, 510, 278);

    // Recessed dark steering column cavity showing copper wiring harness underneath
    ctx.fillStyle = '#0c0814';
    ctx.fillRect(125, 58, 450, 230);
    ctx.strokeStyle = '#ff2a9d';
    ctx.lineWidth = 2;
    ctx.strokeRect(125, 58, 450, 230);

    // Alpine '86 Security Relay Module (top-right of cavity, clear of wire labels)
    ctx.fillStyle = '#221b38';
    ctx.fillRect(418, 66, 148, 40);
    ctx.strokeStyle = '#ffe600';
    ctx.strokeRect(418, 66, 148, 40);
    ctx.fillStyle = '#ffe600';
    ctx.font = 'bold 10px Courier New, monospace';
    ctx.textAlign = 'left';
    ctx.fillText('ALPINE-86 IMMOBILIZER', 425, 82);
    ctx.fillStyle = mg.stage >= 3 ? '#39ff14' : '#ff2a9d';
    ctx.fillText(mg.stage >= 3 ? '● RELAY BYPASSED' : '● ARMED // 12V LOCK', 425, 98);

    // Background braided copper/amber/green loom cables running across cavity
    const bgCables = [
      { y: 145, color: '#b87333' },
      { y: 185, color: '#3a5a40' },
      { y: 245, color: '#9c6644' },
    ];
    for (const bc of bgCables) {
      ctx.strokeStyle = bc.color;
      ctx.lineWidth = 7;
      ctx.beginPath();
      ctx.moveTo(128, bc.y);
      ctx.bezierCurveTo(250, bc.y - 16, 420, bc.y + 16, 572, bc.y);
      ctx.stroke();
    }

    if (mg.stage === 1) {
      // Exposed preview of the Neon-Pink & Electric-Cyan ignition wires beneath the cracked shroud
      for (const wire of mg.data.wires) {
        ctx.lineWidth = 10;
        ctx.strokeStyle = wire.color;
        ctx.beginPath();
        ctx.moveTo(135, wire.y + 18);
        ctx.lineTo(315, wire.y + 18);
        ctx.moveTo(385, wire.y + 18);
        ctx.lineTo(565, wire.y + 18);
        ctx.stroke();

        // Exposed copper strands at the cut gap
        ctx.strokeStyle = '#ffaa33';
        ctx.lineWidth = 3;
        for (let k = -6; k <= 6; k += 4) {
          ctx.beginPath();
          ctx.moveTo(315, wire.y + 18 + k);
          ctx.lineTo(334, wire.y + 18 + k * 1.4);
          ctx.moveTo(385, wire.y + 18 + k);
          ctx.lineTo(366, wire.y + 18 + k * 1.4);
          ctx.stroke();
        }
      }

      // Semi-transparent cracked steering column cover plate held by 4 corner screws
      ctx.fillStyle = 'rgba(38, 28, 62, 0.82)';
      ctx.fillRect(165, 62, 370, 222);
      ctx.strokeStyle = '#00f6ff';
      ctx.lineWidth = 3;
      ctx.strokeRect(165, 62, 370, 222);

      // Diagonal stress crack across the plastic column cover
      ctx.strokeStyle = '#ff2a9d';
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(260, 62);
      ctx.lineTo(340, 155);
      ctx.lineTo(315, 205);
      ctx.lineTo(410, 284);
      ctx.stroke();

      ctx.fillStyle = '#ffe600';
      ctx.font = 'bold 17px Impact, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('STAGE 1: POP ALL 4 STEERING COLUMN SCREWS TO EXPOSE IGNITION LOOM', w / 2, 49);

      for (const s of mg.data.screws) {
        ctx.beginPath();
        ctx.arc(s.x, s.y, 24, 0, Math.PI * 2);
        ctx.fillStyle = s.unscrewed ? '#39ff14' : '#ff2a9d';
        ctx.fill();
        ctx.lineWidth = 3.5;
        ctx.strokeStyle = '#05020a';
        ctx.stroke();

        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(s.x - 10, s.y - 10);
        ctx.lineTo(s.x + 10, s.y + 10);
        ctx.moveTo(s.x + 10, s.y - 10);
        ctx.lineTo(s.x - 10, s.y + 10);
        ctx.stroke();
      }
    } else if (mg.stage === 2) {
      ctx.fillStyle = '#ffe600';
      ctx.font = 'bold 17px Impact, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('STAGE 2: DRAG ACROSS NEON COPPER WIRES TO STRIP & TWIST IGNITION LEADS', w / 2, 49);

      for (const wire of mg.data.wires) {
        const leftTip = 285 + wire.progress * 65;
        const rightTip = 415 - wire.progress * 65;

        // Thick outer PVC insulation with black comic outline
        ctx.lineWidth = 18;
        ctx.strokeStyle = '#05020a';
        ctx.beginPath();
        ctx.moveTo(132, wire.y + 16);
        ctx.lineTo(leftTip - 18, wire.y + 16);
        ctx.moveTo(568, wire.y + 16);
        ctx.lineTo(rightTip + 18, wire.y + 16);
        ctx.stroke();

        ctx.lineWidth = 12;
        ctx.strokeStyle = wire.color;
        ctx.beginPath();
        ctx.moveTo(132, wire.y + 16);
        ctx.lineTo(leftTip - 18, wire.y + 16);
        ctx.moveTo(568, wire.y + 16);
        ctx.lineTo(rightTip + 18, wire.y + 16);
        ctx.stroke();

        // Braided bare copper strands at tips
        ctx.strokeStyle = '#ffae42';
        ctx.lineWidth = 3.5;
        for (let s = -6; s <= 6; s += 4) {
          ctx.beginPath();
          ctx.moveTo(leftTip - 18, wire.y + 16 + s);
          ctx.lineTo(leftTip + 6, wire.y + 16 + s * (1 - wire.progress * 0.7));
          ctx.moveTo(rightTip + 18, wire.y + 16 + s);
          ctx.lineTo(rightTip - 6, wire.y + 16 + s * (1 - wire.progress * 0.7));
          ctx.stroke();
        }

        // Electric arc lightning across the splice gap!
        ctx.strokeStyle = wire.twisted ? '#39ff14' : '#fff75e';
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.moveTo(leftTip, wire.y + 16);
        ctx.lineTo(350, wire.y + 6);
        ctx.lineTo(350, wire.y + 26);
        ctx.lineTo(rightTip, wire.y + 16);
        ctx.stroke();

        // Exposed copper splice node
        ctx.fillStyle = wire.twisted ? '#39ff14' : '#ffe600';
        ctx.beginPath();
        ctx.arc(350, wire.y + 16, 20, 0, Math.PI * 2);
        ctx.fill();
        ctx.lineWidth = 3.5;
        ctx.strokeStyle = '#05020a';
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 13px Courier New, monospace';
        ctx.fillText(
          `${wire.label}: ${Math.round(wire.progress * 100)}% ${wire.twisted ? '[SPLICED!]' : '[DRAG TO TWIST]'}`,
          350,
          wire.y - 14
        );
      }
    } else if (mg.stage === 3) {
      ctx.fillStyle = '#ffe600';
      ctx.font = 'bold 18px Impact, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('STAGE 3: TURN FLATHEAD SCREWDRIVER IN IGNITION BARREL TO FIRE V12!', w / 2, 49);

      // Spliced glowing wires feeding into the starter barrel
      for (const wire of mg.data.wires) {
        ctx.lineWidth = 10;
        ctx.strokeStyle = wire.color;
        ctx.beginPath();
        ctx.moveTo(135, wire.y + 16);
        ctx.lineTo(350, 185);
        ctx.stroke();
      }

      // Ignition Cylinder
      ctx.beginPath();
      ctx.arc(350, 185, 66, 0, Math.PI * 2);
      ctx.fillStyle = '#ffd000';
      ctx.fill();
      ctx.lineWidth = 5;
      ctx.strokeStyle = '#05020a';
      ctx.stroke();

      // Rotating Screwdriver Slot
      ctx.save();
      ctx.translate(350, 185);
      ctx.rotate(mg.data.fuseTurn * Math.PI * 0.75);
      ctx.fillStyle = '#00f6ff';
      ctx.fillRect(-52, -10, 104, 20);
      ctx.strokeRect(-52, -10, 104, 20);
      ctx.restore();

      ctx.fillStyle = '#39ff14';
      ctx.font = 'bold 15px Courier New, monospace';
      ctx.fillText(`STARTER TORQUE: ${Math.round(mg.data.fuseTurn * 100)}%`, 350, 276);
    }
  }

  _drawMolotovCanvas(ctx, w, h, mg) {
    ctx.fillStyle = '#ffe600';
    ctx.font = 'bold 18px Impact, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(
      mg.stage === 1
        ? "STAGE 1: CLICK / HOLD BOTTLES TO PUMP HIGH-OCTANE GAS TO THE GREEN 85% LINE"
        : "STAGE 2: CLICK BOTTLES TO STUFF PAISLEY BANDANA WICKS & FLICK CHROME LIGHTER!",
      w / 2,
      44
    );

    for (let i = 0; i < mg.data.bottles.length; i++) {
      const b = mg.data.bottles[i];
      const bx = b.x;
      const by = 110;
      const bw = 76;
      const bh = 175;

      // Bottle outline
      ctx.fillStyle = 'rgba(255, 255, 255, 0.08)';
      ctx.strokeStyle = b.fill >= 0.82 ? '#39ff14' : '#00f6ff';
      ctx.lineWidth = 4;
      ctx.fillRect(bx - bw / 2, by, bw, bh);
      ctx.strokeRect(bx - bw / 2, by, bw, bh);

      // Bottle neck
      ctx.strokeRect(bx - 16, by - 36, 32, 36);

      // Liquid gasoline fill
      const fillH = Math.round(bh * b.fill);
      const gasGrad = ctx.createLinearGradient(0, by + bh - fillH, 0, by + bh);
      gasGrad.addColorStop(0, '#ff2a9d');
      gasGrad.addColorStop(1, '#ff9e00');
      ctx.fillStyle = gasGrad;
      ctx.fillRect(bx - bw / 2 + 4, by + bh - fillH, bw - 8, fillH);

      // Target 85% green zone line
      const targetY = by + bh * 0.15;
      ctx.strokeStyle = '#39ff14';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(bx - bw / 2 - 8, targetY);
      ctx.lineTo(bx + bw / 2 + 8, targetY);
      ctx.stroke();

      // Bandana Wick
      if (b.wicked) {
        ctx.fillStyle = '#ff2a9d';
        ctx.fillRect(bx - 10, by - 58, 20, 34);
        ctx.strokeStyle = '#ffe600';
        ctx.strokeRect(bx - 10, by - 58, 20, 34);
      }

      ctx.fillStyle = '#ffffff';
      ctx.font = 'bold 13px Courier New, monospace';
      ctx.fillText(
        `BOTTLE #${i + 1}: ${Math.round(b.fill * 100)}% ${b.wicked ? '[WICKED]' : ''}`,
        bx,
        by + bh + 22
      );
    }
  }

  _drawStashCanvas(ctx, w, h, mg) {
    // Container Frame
    ctx.fillStyle = '#14242b';
    ctx.strokeStyle = '#39ff14';
    ctx.lineWidth = 4;
    ctx.fillRect(130, 58, 440, 245);
    ctx.strokeRect(130, 58, 440, 245);

    if (mg.stage === 1 && !mg.data.lidOpen) {
      ctx.fillStyle = mg.data.isBeach ? '#ff2a9d' : '#1b4332';
      ctx.fillRect(140, 68, 420, 225);
      ctx.fillStyle = '#ffe600';
      ctx.font = 'bold 22px Impact, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('STAGE 1: CLICK OR PRESS [SPACE] TO FLIP OPEN HEAVY STASH LID!', w / 2, 185);
      return;
    }

    // Hidden Loot Layer Underneath
    ctx.fillStyle = '#091318';
    ctx.fillRect(145, 72, 410, 215);

    ctx.fillStyle = '#ffe600';
    ctx.font = 'bold 16px Courier New, monospace';
    ctx.textAlign = 'center';
    ctx.fillText('🔫 MAC-10 +150 AMMO   |   🔫 COLT PYTHON', w / 2, 145);
    ctx.fillStyle = '#39ff14';
    ctx.fillText('💵 +$1,200 CASH BUNDLE   |   ❄️ 2X CONTRABAND BRICKS', w / 2, 210);

    // Debris items covering the loot
    for (const d of mg.data.debris) {
      if (d.cleared) continue;
      ctx.beginPath();
      ctx.arc(d.x, d.y, d.r, 0, Math.PI * 2);
      ctx.fillStyle = d.color;
      ctx.fill();
      ctx.lineWidth = 4;
      ctx.strokeStyle = '#05020a';
      ctx.stroke();

      ctx.fillStyle = '#ffffff';
      ctx.font = 'bold 12px Impact, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(d.label, d.x, d.y + 4);
    }
  }

  // ============================================================================
  // 1986 ARGON CITY PAGER / PDA & CONTRABAND ECONOMY MODAL
  // ============================================================================

  // ============================================================================
  // CYBERCELL 2001 RETRO SMARTPHONE UI - NAVIGATION, APPS & SERVICES
  // ============================================================================

  togglePhone(forceState) {
    if (forceState !== undefined) {
      this.phoneOpen = Boolean(forceState);
    } else {
      this.phoneOpen = !this.phoneOpen;
    }
    this.pdaOpen = this.phoneOpen; // keep alias synchronized

    if (this.phoneOpen) {
      this.unreadTipsCount = 0;
      this.notificationsOpen = false; // Always show home screen on entry; notification shade only slides down on click
      if (!this.currentScreen) this.currentScreen = 'home';
      if (this.phoneModalEl) {
        this.phoneModalEl.classList.add('vc-open');
      }
      this._playSFX('ui_open');
      this._renderPhone();
    } else {
      if (this.phoneModalEl) {
        this.phoneModalEl.classList.remove('vc-open');
      }
      this.notificationsOpen = false;
      this._playSFX('ui_close');
    }
  }

  openPhone(screen = 'home') {
    this.currentScreen = screen;
    this.notificationsOpen = false; // Notification shade must NOT auto slide on open
    this.togglePhone(true);
  }

  onRadioStateChanged(station, isPaused) {
    if (this.phoneOpen && (this.currentScreen === 'radio' || this.currentScreen === 'home')) {
      this._renderPhone();
    }
  }

  closePhone() {
    this.togglePhone(false);
  }

  togglePDA(forceState) {
    this.togglePhone(forceState);
  }

  openPDA(tab = 'tips') {
    const tabMap = {
      tips: 'home',
      market: 'trade',
      stash: 'vault',
      rampages: 'rampage'
    };
    this.openPhone(tabMap[tab] || 'home');
  }

  closePDA() {
    this.closePhone();
  }

  openDealerTrade(dealerId = 'lance_croc') {
    this.selectedDealerId = dealerId;
    this.openPhone('trade');
  }

  navigateTo(screen) {
    this.currentScreen = screen;
    this.notificationsOpen = false;
    this._playSFX('ui_tab');
    this._renderPhone();
  }

  toggleNotificationShade(forceState) {
    if (forceState !== undefined) {
      this.notificationsOpen = Boolean(forceState);
    } else {
      this.notificationsOpen = !this.notificationsOpen;
    }
    this._playSFX('ui_tab');
    this._renderPhone();
  }

  openNotificationShade() {
    this.togglePhone(true);
    this.toggleNotificationShade(true);
  }

  addNotification(notif) {
    const item = {
      id: Date.now() + Math.random(),
      type: notif.type || 'info',
      title: notif.title || 'ALERT',
      body: notif.body || notif.text || '',
      time: notif.time || 'JUST NOW',
      color: notif.color || '#00e5ff',
      action: notif.action || null
    };
    this.notifications.unshift(item);
    if (this.notifications.length > 25) {
      this.notifications.pop();
    }
    this.unreadTipsCount = (this.unreadTipsCount || 0) + 1;
    this._playSFX('pager_beep');
    if (this.phoneOpen) {
      this._renderPhone();
    }
  }

  setLiveLocation(district, x, z) {
    if (district) this.liveDistrict = district;
    if (typeof x === 'number') this.livePlayerX = x;
    if (typeof z === 'number') this.livePlayerZ = z;
    if (this.phoneOpen && (this.currentScreen === 'location' || this.currentScreen === 'home')) {
      const locTextEl = document.getElementById('vc-phone-live-district');
      if (locTextEl) locTextEl.textContent = this.liveDistrict;
      const coordsEl = document.getElementById('vc-phone-live-coords');
      if (coordsEl) coordsEl.textContent = `X: ${this.livePlayerX.toFixed(1)} | Z: ${this.livePlayerZ.toFixed(1)}`;
    }
  }

  getBriefcaseUsed() {
    let sum = 0;
    for (const c of COMMODITIES) {
      sum += this.briefcase[c.id] || 0;
    }
    return sum;
  }

  getStashUsed() {
    let sum = 0;
    for (const c of COMMODITIES) {
      sum += this.safehouseStash[c.id] || 0;
    }
    return sum;
  }

  _getCurrentDealer() {
    return DEALERS.find((d) => d.id === this.selectedDealerId) || DEALERS[0];
  }

  // ============================================================================
  // PHONE DOM RENDERING ENGINE
  // ============================================================================

  _renderPhone() {
    if (!this.phoneDisplayEl) return;

    let screenHtml = '';
    switch (this.currentScreen) {
      case 'trade':
        screenHtml = this._renderTradeScreen();
        break;
      case 'vault':
        screenHtml = this._renderVaultScreen();
        break;
      case 'rampage':
        screenHtml = this._renderRampagesScreen();
        break;
      case 'missions':
        screenHtml = this._renderMissionsScreen();
        break;
      case 'radio':
        screenHtml = this._renderRadioScreen();
        break;
      case 'location':
        screenHtml = this._renderLocationScreen();
        break;
      case 'call':
        screenHtml = this._renderCallScreen();
        break;
      case 'settings':
        screenHtml = this._renderSettingsScreen();
        break;
      case 'home':
      default:
        screenHtml = this._renderHomeScreen();
        break;
    }

    const unreadCount = this.notifications.length;
    const statusBarHtml = `
      <button type="button" class="statusbar ${this.notificationsOpen ? 'open' : ''}" id="vc-phone-statusbar" aria-label="Toggle notifications">
        <span>14:37</span>
        <span class="network">${unreadCount > 0 ? `${unreadCount} NOTIFICATIONS` : 'ARGON//NET'}</span>
        <span class="status-icons">
          ${unreadCount > 0 ? '<i></i>' : ''}
          ${renderPhoneIcon('signal', 14)}
          ${renderPhoneIcon('battery', 18)}
        </span>
      </button>
    `;

    const bottomNavHtml = `
      <nav class="bottom-nav">
        <button type="button" class="${this.currentScreen === 'home' ? 'active' : ''}" data-nav="home">
          ${renderPhoneIcon('home', 18)}
          <span>HOME</span>
        </button>
        <button type="button" class="${this.currentScreen === 'call' ? 'active' : ''}" data-nav="call">
          ${renderPhoneIcon('call', 18)}
          <span>CALL</span>
        </button>
        <button type="button" class="${this.currentScreen === 'location' ? 'active' : ''}" data-nav="location">
          ${renderPhoneIcon('map', 18)}
          <span>MAP</span>
        </button>
        <button type="button" class="${this.currentScreen === 'settings' ? 'active' : ''}" data-nav="settings">
          ${renderPhoneIcon('settings', 18)}
          <span>SET</span>
        </button>
      </nav>
    `;

    const shadeHtml = this.notificationsOpen ? this._renderNotificationShade() : '';

    this.phoneDisplayEl.innerHTML = `
      ${statusBarHtml}
      ${screenHtml}
      ${bottomNavHtml}
      ${shadeHtml}
    `;

    this._bindPhoneDOMEvents();
  }

  _renderHeader(title, hasBack = true, hasClose = true) {
    const left = hasBack
      ? `<button type="button" class="icon-button" id="vc-phone-back-btn" aria-label="Back">${renderPhoneIcon('back', 20)}</button>`
      : `<span class="header-mark">A/86</span>`;
    const right = hasClose
      ? `<button type="button" class="icon-button" id="vc-phone-close-btn" aria-label="Close">${renderPhoneIcon('close', 18)}</button>`
      : `<span class="header-spacer"></span>`;
    return `<div class="app-header">${left}<strong>${title}</strong>${right}</div>`;
  }

  _renderHomeScreen() {
    let curStation = null;
    let isRadioPaused = false;
    if (this.audioEngine) {
      curStation = this.audioEngine.getCurrentRadioStation?.() || null;
      isRadioPaused = Boolean(this.audioEngine.isRadioPaused?.());
    }
    const radioSub = curStation
      ? (isRadioPaused ? `${curStation.name} ⏸` : `▶ ${curStation.name}`)
      : 'Wave 103';

    const appTiles = [
      { id: 'trade', name: 'Commodities', sub: 'Trade', icon: 'briefcase', cls: '' },
      { id: 'vault', name: 'Safe house', sub: 'Transfer', icon: 'vault', cls: '' },
      { id: 'rampage', name: 'Rampages', sub: 'Challenges', icon: 'bolt', cls: 'rampages' },
      { id: 'missions', name: 'Missions', sub: 'Active Jobs', icon: 'mission', cls: 'missions' },
      { id: 'radio', name: 'FM Radio', sub: radioSub, icon: 'radio', cls: 'radio' },
      { id: 'location', name: 'Live Location', sub: this.liveDistrict || 'GPS & Map', icon: 'map', cls: 'location' },
      { id: 'call', name: 'Contacts', sub: 'Syndicate', icon: 'call', cls: 'call' },
      { id: 'settings', name: 'Settings', sub: 'System', icon: 'settings', cls: 'settings' }
    ];

    const tilesHtml = appTiles.map((app) => `
      <button type="button" class="app-tile" data-screen="${app.id}">
        <span class="app-icon ${app.cls || app.id}">
          ${renderPhoneIcon(app.icon, 26)}
        </span>
        <strong>${app.name}</strong>
        <small>${app.sub}</small>
      </button>
    `).join('');

    return `
      <div class="screen home-screen">
        ${this._renderHeader('ARGON OS', false, true)}
        <div class="home-location">
          <span><span id="vc-phone-live-district">${this.liveDistrict || 'OCEAN BEACH'}</span> / 86.5</span>
          <b>${appTiles.length} APPS</b>
        </div>
        <div class="app-grid">
          ${tilesHtml}
        </div>
        <div class="ticker">
          <span>MARKET</span>
          <b>MIAMI SNOW</b>
          <em>+5.5% SURGE</em>
        </div>
      </div>
    `;
  }

  _renderTradeScreen() {
    const dealer = this._getCurrentDealer();
    const cash = this._getPlayerCash();
    const usedCase = this.getBriefcaseUsed();
    const usedVault = this.getStashUsed();

    let cardsHtml = '';
    for (const comm of COMMODITIES) {
      const pInfo = (this.marketPrices[dealer.id] && this.marketPrices[dealer.id][comm.id]) || {
        price: comm.basePrice,
        trend: 'normal'
      };
      const owned = this.briefcase[comm.id] || 0;
      const unitPrice = pInfo.price;
      const isSpecial = pInfo.trend === 'firesale' || pInfo.trend === 'surge';
      const badgeText = pInfo.trend === 'firesale' ? 'FIRE SALE -35%' : pInfo.trend === 'surge' ? 'KINGPIN SURGE +45%' : 'STEADY MARKET';

      cardsHtml += `
        <article class="card ${isSpecial ? 'featured' : ''}" style="border-left-color:${comm.color};">
          <div class="card-title">
            <span>
              <small style="color:${isSpecial ? 'var(--pink)' : 'var(--cyan)'};">${badgeText}</small>
              <h2>${comm.icon} ${comm.name}</h2>
            </span>
            <span class="price">$${unitPrice.toLocaleString()}</span>
          </div>
          <div class="sparkline">
            <svg viewBox="0 0 240 40" preserveAspectRatio="none">
              <path d="M0 32 L30 26 L60 30 L90 14 L120 18 L150 8 L180 14 L210 6 L240 10"/>
              <path class="fill" d="M0 32 L30 26 L60 30 L90 14 L120 18 L150 8 L180 14 L210 6 L240 10 V40 H0 Z"/>
            </svg>
            <em>${pInfo.trend === 'firesale' ? '-35%' : '+18%'}</em>
          </div>
          <div class="own">
            <span>OWNED: <b>${owned} units</b></span>
            <span>BASE: <b>$${comm.basePrice.toLocaleString()}</b></span>
          </div>
          <div class="stepper">
            <button type="button" class="vc-trade-step-dec" data-comm="${comm.id}">−</button>
            <b>${this.stepperQty} UNITS</b>
            <button type="button" class="vc-trade-step-inc" data-comm="${comm.id}">+</button>
          </div>
          <div class="actions">
            <button type="button" class="button primary vc-buy-btn" data-comm="${comm.id}">BUY $${(this.stepperQty * unitPrice).toLocaleString()}</button>
            <button type="button" class="button vc-sell-btn" data-comm="${comm.id}">SELL</button>
            <button type="button" class="button vc-max-btn" data-comm="${comm.id}">MAX</button>
          </div>
        </article>
      `;
    }

    const dealerOptions = DEALERS.map((d) => `
      <option value="${d.id}" ${d.id === dealer.id ? 'selected' : ''}>${d.name} (${d.district})</option>
    `).join('');

    return `
      <div class="screen">
        ${this._renderHeader('COMMODITIES')}
        <div class="inventory-strip">
          <span><small>BRIEFCASE</small><b>${usedCase} / ${this.briefcaseCap}</b></span>
          <span><small>VAULT</small><b>${usedVault} / ${this.stashCap}</b></span>
        </div>
        <div class="scroll">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
            <span class="eyebrow">${dealer.name.toUpperCase()} · ${dealer.district.toUpperCase()}</span>
            <span style="color:var(--gold);font:700 9px var(--font-mono);">CASH $${cash.toLocaleString()}</span>
          </div>
          <select id="vc-trade-dealer-select" style="width:100%;height:32px;background:var(--raised);border:1px solid var(--line);color:var(--cyan);font:700 8px var(--font-mono);padding:0 8px;margin-bottom:10px;border-radius:3px;">
            ${dealerOptions}
          </select>
          ${cardsHtml}
        </div>
      </div>
    `;
  }

  _renderVaultScreen() {
    const usedCase = this.getBriefcaseUsed();
    const usedVault = this.getStashUsed();
    const casePercent = Math.min(100, (usedCase / this.briefcaseCap) * 100);
    const vaultPercent = Math.min(100, (usedVault / this.stashCap) * 100);

    let onHandRows = '';
    let inVaultRows = '';
    for (const comm of COMMODITIES) {
      const inCase = this.briefcase[comm.id] || 0;
      const inStash = this.safehouseStash[comm.id] || 0;
      const isSelected = this.selectedVaultComm === comm.id;

      onHandRows += `
        <button type="button" class="item ${isSelected ? 'active' : ''}" data-vault-comm="${comm.id}">
          <span>${comm.icon} ${comm.name}<small>${inCase} units</small></span>
          <b>$${(inCase * comm.basePrice).toLocaleString()}</b>
        </button>
      `;

      inVaultRows += `
        <button type="button" class="item ${isSelected ? 'active' : ''}" data-vault-comm="${comm.id}">
          <span>${comm.icon} ${comm.name}<small>${inStash} units</small></span>
          <b>$${(inStash * comm.basePrice).toLocaleString()}</b>
        </button>
      `;
    }

    const selComm = COMMODITIES.find((c) => c.id === this.selectedVaultComm) || COMMODITIES[0];

    return `
      <div class="screen">
        ${this._renderHeader('SAFE HOUSE')}
        <div class="scroll">
          <div class="section-heading">
            <div>
              <small>STARFISH MANSION (x: -30, z: -8)</small>
              <b>STORAGE LINK</b>
            </div>
            <button type="button" class="secure" id="vc-vault-gps-btn" style="cursor:pointer;background:transparent;">📍 SET GPS</button>
          </div>
          <div class="capacity">
            <span>BRIEFCASE <b>${usedCase}/${this.briefcaseCap}</b></span>
            <i><u style="width:${casePercent}%;"></u></i>
            <span>VAULT <b>${usedVault}/${this.stashCap}</b></span>
          </div>
          <div class="transfer-grid">
            <div>
              <small>ON HAND (CASE)</small>
              ${onHandRows}
            </div>
            <div class="transfer-arrows">
              <span>→</span>
              <span>←</span>
            </div>
            <div>
              <small>IN VAULT</small>
              ${inVaultRows}
            </div>
          </div>
          <div class="move-summary">
            <span>
              <small>SELECTED CONTRABAND</small>
              <b>${selComm.icon} ${selComm.name}</b>
            </span>
            <span>
              <small>QTY</small>
              <b>${this.vaultQty}</b>
            </span>
          </div>
          <div class="actions">
            <button type="button" class="button primary wide" id="vc-vault-deposit-btn">DEPOSIT TO VAULT →</button>
          </div>
          <div class="actions" style="margin-top:6px;">
            <button type="button" class="button wide" id="vc-vault-withdraw-btn">← WITHDRAW TO BRIEFCASE</button>
          </div>
        </div>
      </div>
    `;
  }

  _renderRampagesScreen() {
    let challengesHtml = '';
    let idx = 1;
    for (const key of Object.keys(RAMPAGE_DEFS)) {
      const r = RAMPAGE_DEFS[key];
      const isThisActive = this.activeRampage && this.activeRampage.id === r.id;
      const progress = isThisActive ? this.activeRampage.progress : 0;
      const target = r.targetCount || 20;
      const pct = Math.min(100, (progress / target) * 100);

      challengesHtml += `
        <article class="card" style="border-left-color:${r.color};margin-top:8px;">
          <div class="challenge-top">
            <span class="number">0${idx++}</span>
            <div>
              <small style="color:${r.color};">${isThisActive ? 'ACTIVE NOW' : r.district.toUpperCase()}</small>
              <h2>${r.title}</h2>
              <div style="color:var(--muted);font:7px var(--font-mono);margin-top:2px;">${r.subtitle}</div>
            </div>
          </div>
          <div class="metric">
            <span>TARGET KILLS: <b>${progress} / ${target}</b></span>
            <span>${pct.toFixed(0)}%</span>
          </div>
          <div class="progress">
            <i style="width:${pct}%;background:${r.color};"></i>
          </div>
          <div class="reward">
            <span>REWARD</span>
            <b>+$${r.rewardCash.toLocaleString()} CASH + FULL ARMOR</b>
          </div>
          <div class="actions">
            <button type="button" class="button primary vc-start-rampage-btn" data-id="${r.id}">
              ${renderPhoneIcon('bolt', 14)} START RAMPAGE
            </button>
            <button type="button" class="button vc-rampage-gps-btn" data-x="${r.x}" data-z="${r.z}" data-label="${r.title}">
              ${renderPhoneIcon('pin', 14)} SET GPS
            </button>
          </div>
        </article>
      `;
    }

    const secretsHtml = this._buildSecretsAndAviationGPSHtml();

    return `
      <div class="screen">
        ${this._renderHeader('RAMPAGES')}
        <div class="scroll">
          <div class="section-heading">
            <div>
              <small>1986 ARGON CITY CHALLENGES</small>
              <b>3 ACTIVE SKULLS</b>
            </div>
            <span class="rank" style="color:var(--pink);border:1px solid var(--pink);padding:3px 6px;font:7px var(--font-mono);">
              COMBO 5X: +$5,000
            </span>
          </div>
          ${challengesHtml}
          <div style="margin-top:14px;">
            ${secretsHtml}
          </div>
        </div>
      </div>
    `;
  }

  _renderMissionsScreen() {
    return `
      <div class="screen">
        ${this._renderHeader('MISSIONS')}
        <div class="scroll">
          <span class="eyebrow">CURRENT SYNDICATE BRIEFING</span>
          <article class="mission-hero">
            <div class="mission-map">
              <div class="road r1"></div>
              <div class="road r2"></div>
              <div class="map-pin"><span></span></div>
              <span class="distance">2.4 KM</span>
            </div>
            <div class="mission-copy">
              <small>KEN ROSENBERG / MOB BRIEFING 03</small>
              <h2>Narco Bust</h2>
              <p>Ocean Beach warehouse district near marina.</p>
            </div>
            <div class="objectives">
              <small>MISSION OBJECTIVES</small>
              <span class="done">01 <b>Scout the warehouse perimeter</b></span>
              <span>02 <b>Intercept the contraband shipment</b></span>
              <span>03 <b>Evade 2-star ACPD heat and stash in vault</b></span>
            </div>
            <div class="mission-reward">
              <div>
                <small>PAYOUT</small>
                <b>+$15,000 CASH</b>
              </div>
              <div>
                <small>REPUTATION</small>
                <b>+250 VICE REP</b>
              </div>
            </div>
            <div class="actions">
              <button type="button" class="button primary" id="vc-mission-gps-btn">
                ${renderPhoneIcon('pin', 14)} SET MISSION GPS
              </button>
              <button type="button" class="button" id="vc-mission-accept-btn">ACCEPT BRIEFING</button>
            </div>
          </article>
        </div>
      </div>
    `;
  }

  _renderRadioScreen() {
    let curStation = null;
    let isPaused = false;
    if (this.audioEngine) {
      curStation = this.audioEngine.getCurrentRadioStation?.() || null;
      isPaused = Boolean(this.audioEngine.isRadioPaused?.());
    }
    if (!curStation && typeof RADIO_STATIONS !== 'undefined') {
      curStation = RADIO_STATIONS[0];
    }
    const isOff = curStation && curStation.id === 'off';
    const isPlaying = !isPaused && !isOff;

    let eqBars = '';
    for (let i = 0; i < 14; i++) {
      eqBars += `<span class="radio-eq-bar"></span>`;
    }

    let stationCardsHtml = '';
    const stationsList = (typeof RADIO_STATIONS !== 'undefined' ? RADIO_STATIONS : []);
    for (const st of stationsList) {
      const active = curStation && curStation.id === st.id;
      stationCardsHtml += `
        <div class="radio-station-card ${active ? 'active' : ''}" data-station="${st.id}">
          <div>
            <strong>${st.name}</strong>
            <small>${st.genre || 'Argon Broadcast'}</small>
          </div>
          <span class="freq" style="color:${st.color || 'var(--cyan)'};">${active && isPlaying ? '● ON AIR' : 'FM STEREO'}</span>
        </div>
      `;
    }

    return `
      <div class="screen">
        ${this._renderHeader('FM RADIO')}
        <div class="scroll">
          <div class="radio-hero" style="border-color:${curStation ? curStation.color || 'var(--cyan)' : 'var(--cyan)'};">
            <div class="radio-meta">
              <small>VICE BROADCASTING SYSTEM</small>
              <span class="on-air ${isPlaying ? 'live' : 'off'}">${isPlaying ? '● ON AIR' : 'PAUSED'}</span>
            </div>
            <div class="radio-title">${curStation ? curStation.name : 'WAVE 103'}</div>
            <div class="radio-genre">${curStation ? curStation.genre || '80s Synth-Pop' : 'Vice City Sound'}</div>
            <div class="radio-eq ${isPlaying ? 'playing' : ''}">
              ${eqBars}
            </div>
            <div class="radio-controls">
              <button type="button" class="radio-ctrl-btn" id="vc-radio-prev-btn" aria-label="Previous station">
                ${renderPhoneIcon('prev', 18)}
              </button>
              <button type="button" class="radio-ctrl-btn play" id="vc-radio-play-btn" aria-label="Play/Pause">
                ${renderPhoneIcon(isPlaying ? 'pause' : 'play', 24)}
              </button>
              <button type="button" class="radio-ctrl-btn" id="vc-radio-next-btn" aria-label="Next station">
                ${renderPhoneIcon('next', 18)}
              </button>
            </div>
          </div>
          <label class="range" style="margin-bottom:12px;">
            <span><small>FM TUNER VOLUME</small><b id="vc-radio-vol-val">${this.displaySettings.musicVolume}%</b></span>
            <input type="range" min="0" max="100" value="${this.displaySettings.musicVolume}" id="vc-radio-vol-slider"/>
          </label>
          <span class="eyebrow">ARGON CITY STATIONS</span>
          ${stationCardsHtml}
        </div>
      </div>
    `;
  }

  _renderLocationScreen() {
    const hasWaypoint = Boolean(this.waypoint);
    const dist = hasWaypoint
      ? Math.sqrt(Math.pow(this.waypoint.x - this.livePlayerX, 2) + Math.pow(this.waypoint.z - this.livePlayerZ, 2)).toFixed(0)
      : 0;

    return `
      <div class="screen">
        ${this._renderHeader('LIVE LOCATION')}
        <div class="scroll">
          <div class="loc-hero">
            <small style="color:var(--green);font:7px var(--font-mono);letter-spacing:.15em;">ACTIVE GPS FIX</small>
            <div class="loc-district-name" id="vc-phone-live-district">${this.liveDistrict || 'OCEAN BEACH'}</div>
            <div class="loc-coords" id="vc-phone-live-coords">X: ${this.livePlayerX.toFixed(1)} | Z: ${this.livePlayerZ.toFixed(1)}</div>
            <div class="loc-turf">SECTOR 04 · CARTEL TURF (LOW SURVEILLANCE)</div>
          </div>
          <article class="card" style="margin-top:0;margin-bottom:12px;border-color:var(--cyan);">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <div>
                <small style="color:var(--cyan);font:7px var(--font-mono);">CURRENT WAYPOINT</small>
                <div style="color:white;font:700 12px var(--font-mono);margin-top:2px;">
                  ${hasWaypoint ? this.waypoint.label : 'NO ACTIVE TARGET'}
                </div>
                ${hasWaypoint ? `<div style="color:var(--muted);font:7px var(--font-mono);margin-top:2px;">DISTANCE: ${dist} METERS</div>` : ''}
              </div>
              ${hasWaypoint ? `<button type="button" class="button danger" id="vc-loc-clear-wp-btn">CLEAR</button>` : ''}
            </div>
          </article>
          <button type="button" class="button primary" id="vc-loc-expand-full-map-btn" style="width:100%;height:34px;margin-bottom:12px;font-size:8px;letter-spacing:.12em;">
            EXPAND FULL SATELLITE MAP (M)
          </button>
          <span class="eyebrow">KEY POINTS OF INTEREST</span>
          <div class="poi-card">
            <div>
              <b>🏛️ Starfish Mansion Safehouse</b>
              <small>Vault Storage & Contraband Depot</small>
            </div>
            <button type="button" class="button primary vc-poi-btn" data-x="-30" data-z="-8" data-label="Starfish Mansion">GPS</button>
          </div>
          <div class="poi-card">
            <div>
              <b>🔧 Pay 'n' Spray (Ocean Beach)</b>
              <small>Wipe Heat & Respray Vehicle</small>
            </div>
            <button type="button" class="button primary vc-poi-btn" data-x="18" data-z="-45" data-label="Pay 'n' Spray">GPS</button>
          </div>
          <div class="poi-card">
            <div>
              <b>🔫 Ammu-Nation (Downtown)</b>
              <small>Heavy Weapons & Body Armor</small>
            </div>
            <button type="button" class="button primary vc-poi-btn" data-x="-85" data-z="30" data-label="Ammu-Nation">GPS</button>
          </div>
          <div class="poi-card">
            <div>
              <b>🚤 Argon Port Marina</b>
              <small>Speedboats & Ocean Docks</small>
            </div>
            <button type="button" class="button primary vc-poi-btn" data-x="65" data-z="80" data-label="Port Marina">GPS</button>
          </div>
        </div>
      </div>
    `;
  }

  _renderCallScreen() {
    const contacts = [
      { id: 'rosenberg', name: 'Ken Rosenberg', title: 'Syndicate Attorney', note: 'Office near Washington Beach', clip: 'dispatch_boat' },
      { id: 'cortez', name: 'Colonel Juan Cortez', title: 'Luxury Yacht Captain', note: 'Offshore luxury assignments', clip: 'dj_wave_intro' },
      { id: 'avery', name: 'Avery Carrington', title: 'Real Estate Developer', note: 'Downtown building expansion', clip: 'dj_flash_intro' },
      { id: 'umberto', name: 'Umberto Robina', title: 'Los Cabrones Boss', note: 'Little Havana street defense', clip: 'dispatch_boat' }
    ];

    const cardsHtml = contacts.map((c) => `
      <div class="card" style="margin-top:8px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <div>
            <small style="color:var(--gold);font:7px var(--font-mono);">${c.title.toUpperCase()}</small>
            <h2 style="font-size:14px;margin:2px 0;">${c.name}</h2>
            <div style="color:var(--muted);font:7px var(--font-mono);">${c.note}</div>
          </div>
          <button type="button" class="button primary vc-contact-call-btn" data-name="${c.name}" data-clip="${c.clip}">
            ${renderPhoneIcon('call', 14)} CALL
          </button>
        </div>
      </div>
    `).join('');

    return `
      <div class="screen">
        ${this._renderHeader('CONTACTS')}
        <div class="scroll">
          <span class="eyebrow">ENCRYPTED SPEED DIAL</span>
          ${cardsHtml}
        </div>
      </div>
    `;
  }

  _renderSettingsScreen() {
    return `
      <div class="screen">
        ${this._renderHeader('SETTINGS')}
        <div class="scroll settings">
          <section>
            <div class="settings-title">
              <span>01</span>
              <b>AUDIO OUTPUT</b>
            </div>
            <label class="range">
              <span><small>MASTER VOLUME</small><b>${this.displaySettings.masterVolume}%</b></span>
              <input type="range" min="0" max="100" value="${this.displaySettings.masterVolume}" id="vc-set-master-vol"/>
            </label>
            <label class="range">
              <span><small>FM RADIO MUSIC</small><b>${this.displaySettings.musicVolume}%</b></span>
              <input type="range" min="0" max="100" value="${this.displaySettings.musicVolume}" id="vc-set-music-vol"/>
            </label>
            <label class="range">
              <span><small>SOUND EFFECTS (SFX)</small><b>${this.displaySettings.sfxVolume}%</b></span>
              <input type="range" min="0" max="100" value="${this.displaySettings.sfxVolume}" id="vc-set-sfx-vol"/>
            </label>
          </section>
          <section>
            <div class="settings-title">
              <span>02</span>
              <b>DISPLAY & SHADERS</b>
            </div>
            <div class="setting-row">
              <div>
                <b>CEL SHADING</b>
                <small>High contrast comic ink outlines</small>
              </div>
              <button type="button" class="toggle ${this.displaySettings.celShading ? 'on' : ''}" id="vc-set-cel-toggle">
                <i></i>
              </button>
            </div>
            <div class="setting-row">
              <div>
                <b>RETRO SCANLINES</b>
                <small>CyberCell OLED raster effect</small>
              </div>
              <button type="button" class="toggle ${this.displaySettings.scanlines ? 'on' : ''}" id="vc-set-scanlines-toggle">
                <i></i>
              </button>
            </div>
          </section>
          <section>
            <div class="settings-title">
              <span>03</span>
              <b>CONTROLS CHEAT SHEET</b>
            </div>
            <div style="color:var(--muted);font:7px/1.8 var(--font-mono);margin-top:6px;">
              <div>WASD · Move / Steer</div>
              <div>SHIFT · Sprint Foot</div>
              <div>SPACE · Handbrake / Jump / Attack</div>
              <div>P / ESC · Toggle CyberCell Phone</div>
              <div>E · Enter Vehicle / Interact</div>
              <div>Q / E · Cycle Arsenal</div>
              <div>R · Cycle FM Radio Station</div>
            </div>
          </section>
        </div>
      </div>
    `;
  }

  _renderNotificationShade() {
    const filter = this.activeNotificationTab || 'all';
    let filtered = this.notifications;
    if (filter !== 'all') {
      filtered = this.notifications.filter((n) => n.type === filter);
    }

    const cardsHtml = filtered.map((n) => `
      <article class="message-card ${n.type}">
        <div class="message-meta">
          <span>${n.type.toUpperCase()}</span>
          <span>${n.time}</span>
        </div>
        <h2>${n.title}</h2>
        <p>${n.body}</p>
        <div style="display:flex;justify-content:flex-end;gap:6px;">
          ${n.type === 'market' ? `<button type="button" class="button vc-shade-nav-btn" data-screen="trade">VIEW MARKET</button>` : ''}
          ${n.type === 'alert' ? `<button type="button" class="button vc-shade-nav-btn" data-screen="location">OPEN MAP</button>` : ''}
          <button type="button" class="button danger vc-shade-dismiss-btn" data-id="${n.id}">DISMISS</button>
        </div>
      </article>
    `).join('');

    return `
      <div class="notification-shade">
        <div class="shade-handle" id="vc-shade-handle" title="Click or slide up to close" role="button" tabindex="0"></div>
        <div class="shade-heading">
          <div>
            <small>ARGON NOTIFICATION SYSTEM</small>
            <b>SHADE DRAWER</b>
          </div>
          <div style="display:flex;align-items:center;gap:6px;">
            <button type="button" class="button" id="vc-shade-close-btn" style="height:24px;padding:0 8px;font-size:7px;letter-spacing:.08em;">▲ CLOSE</button>
            <button type="button" class="button danger" id="vc-shade-clear-all-btn" style="height:24px;padding:0 8px;font-size:7px;">DISMISS ALL</button>
          </div>
        </div>
        <div class="quick-controls">
          <button type="button" id="vc-shade-qc-radio">
            ${renderPhoneIcon('radio', 16)}
            <span>FM RADIO</span>
          </button>
          <button type="button" id="vc-shade-qc-mute">
            ${renderPhoneIcon('volume', 16)}
            <span>MUTE SFX</span>
          </button>
          <button type="button" id="vc-shade-qc-gps">
            ${renderPhoneIcon('pin', 16)}
            <span>CLEAR GPS</span>
          </button>
        </div>
        <div class="message-tabs">
          <button type="button" class="${filter === 'all' ? 'active' : ''}" data-filter="all">ALL</button>
          <button type="button" class="${filter === 'market' ? 'active' : ''}" data-filter="market">MARKET</button>
          <button type="button" class="${filter === 'alert' ? 'active' : ''}" data-filter="alert">HEAT</button>
          <button type="button" class="${filter === 'system' ? 'active' : ''}" data-filter="system">SYSTEM</button>
        </div>
        <div class="shade-messages">
          ${cardsHtml.length ? cardsHtml : '<div style="text-align:center;padding:24px;color:var(--muted);font:8px var(--font-mono);">NO NOTIFICATIONS</div>'}
        </div>
      </div>
    `;
  }

  _bindPhoneDOMEvents() {
    if (typeof document === 'undefined' || !this.phoneDisplayEl) return;

    // Status bar toggle
    const statusbarBtn = document.getElementById('vc-phone-statusbar');
    if (statusbarBtn) {
      statusbarBtn.addEventListener('click', () => {
        this.toggleNotificationShade();
      });
    }

    // Header Back & Close
    const backBtn = document.getElementById('vc-phone-back-btn');
    if (backBtn) {
      backBtn.addEventListener('click', () => {
        if (this.notificationsOpen) {
          this.notificationsOpen = false;
          this._playSFX('ui_tab');
          this._renderPhone();
        } else {
          this.navigateTo('home');
        }
      });
    }
    const closeBtn = document.getElementById('vc-phone-close-btn');
    if (closeBtn) {
      closeBtn.addEventListener('click', () => {
        this.closePhone();
      });
    }

    // Bottom Navigation
    this.phoneDisplayEl.querySelectorAll('.bottom-nav button').forEach((btn) => {
      btn.addEventListener('click', () => {
        const nav = btn.getAttribute('data-nav');
        if (nav) this.navigateTo(nav);
      });
    });

    // Home screen tiles
    this.phoneDisplayEl.querySelectorAll('.app-tile').forEach((btn) => {
      btn.addEventListener('click', () => {
        const sc = btn.getAttribute('data-screen');
        if (sc) this.navigateTo(sc);
      });
    });

    // Commodities screen steppers, actions, dealer select
    const dealerSelect = document.getElementById('vc-trade-dealer-select');
    if (dealerSelect) {
      dealerSelect.addEventListener('change', (e) => {
        this.selectedDealerId = e.target.value;
        this._renderPhone();
      });
    }
    this.phoneDisplayEl.querySelectorAll('.vc-trade-step-dec').forEach((btn) => {
      btn.addEventListener('click', () => {
        this.stepperQty = Math.max(1, this.stepperQty - 1);
        this._renderPhone();
      });
    });
    this.phoneDisplayEl.querySelectorAll('.vc-trade-step-inc').forEach((btn) => {
      btn.addEventListener('click', () => {
        this.stepperQty = Math.min(50, this.stepperQty + 1);
        this._renderPhone();
      });
    });
    this.phoneDisplayEl.querySelectorAll('.vc-buy-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const commId = btn.getAttribute('data-comm');
        const dealer = this._getCurrentDealer();
        this._executeContrabandTrade(dealer, commId, 'buy', this.stepperQty);
      });
    });
    this.phoneDisplayEl.querySelectorAll('.vc-sell-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const commId = btn.getAttribute('data-comm');
        const dealer = this._getCurrentDealer();
        this._executeContrabandTrade(dealer, commId, 'sell', this.stepperQty);
      });
    });
    this.phoneDisplayEl.querySelectorAll('.vc-max-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const commId = btn.getAttribute('data-comm');
        const dealer = this._getCurrentDealer();
        this._executeContrabandTrade(dealer, commId, 'buymax', 999);
      });
    });

    // Vault transfer selection & buttons
    this.phoneDisplayEl.querySelectorAll('[data-vault-comm]').forEach((btn) => {
      btn.addEventListener('click', () => {
        this.selectedVaultComm = btn.getAttribute('data-vault-comm');
        this._renderPhone();
      });
    });
    const depositBtn = document.getElementById('vc-vault-deposit-btn');
    if (depositBtn) {
      depositBtn.addEventListener('click', () => {
        this._executeVaultTransfer('to_vault', this.selectedVaultComm, this.vaultQty);
      });
    }
    const withdrawBtn = document.getElementById('vc-vault-withdraw-btn');
    if (withdrawBtn) {
      withdrawBtn.addEventListener('click', () => {
        this._executeVaultTransfer('to_case', this.selectedVaultComm, this.vaultQty);
      });
    }
    const vaultGpsBtn = document.getElementById('vc-vault-gps-btn');
    if (vaultGpsBtn) {
      vaultGpsBtn.addEventListener('click', () => {
        this.setWaypoint(-30, -8, 'STARFISH MANSION SAFEHOUSE', '#ffd60a');
        this.closePhone();
      });
    }

    // Rampages launch & GPS
    this.phoneDisplayEl.querySelectorAll('.vc-start-rampage-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const rId = btn.getAttribute('data-id');
        this.closePhone();
        this.startRampage(rId);
      });
    });
    this.phoneDisplayEl.querySelectorAll('.vc-rampage-gps-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const x = parseFloat(btn.getAttribute('data-x'));
        const z = parseFloat(btn.getAttribute('data-z'));
        const label = btn.getAttribute('data-label');
        this.setWaypoint(x, z, `RAMPAGE: ${label}`, '#ff006e');
        this.closePhone();
      });
    });
    this.phoneDisplayEl.querySelectorAll('.vc-gps-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const x = parseFloat(btn.getAttribute('data-x'));
        const z = parseFloat(btn.getAttribute('data-z'));
        const label = btn.getAttribute('data-label') || 'SECRET TARGET';
        const color = btn.getAttribute('data-color') || '#39ff14';
        this.setWaypoint(x, z, label, color);
        this.closePhone();
      });
    });

    // Missions buttons
    const missionGpsBtn = document.getElementById('vc-mission-gps-btn');
    if (missionGpsBtn) {
      missionGpsBtn.addEventListener('click', () => {
        this.setWaypoint(25, -24, 'MISSION: NARCO BUST', '#ffd60a');
        this.closePhone();
      });
    }
    const missionAcceptBtn = document.getElementById('vc-mission-accept-btn');
    if (missionAcceptBtn) {
      missionAcceptBtn.addEventListener('click', () => {
        this._callout('MISSION ACCEPTED: NARCO BUST', 'KEN ROSENBERG', '#ffd60a');
        this.setWaypoint(25, -24, 'MISSION: NARCO BUST', '#ffd60a');
        this.closePhone();
      });
    }

    // Radio controls
    const radioPrev = document.getElementById('vc-radio-prev-btn');
    if (radioPrev) {
      radioPrev.addEventListener('click', () => {
        if (this.audioEngine) {
          this.audioEngine.cycleRadioStation?.(-1);
          this._renderPhone();
        }
      });
    }
    const radioNext = document.getElementById('vc-radio-next-btn');
    if (radioNext) {
      radioNext.addEventListener('click', () => {
        if (this.audioEngine) {
          this.audioEngine.cycleRadioStation?.(1);
          this._renderPhone();
        }
      });
    }
    const radioPlay = document.getElementById('vc-radio-play-btn');
    if (radioPlay) {
      radioPlay.addEventListener('click', () => {
        if (this.audioEngine) {
          this.audioEngine.toggleRadioPlayPause?.();
          this._renderPhone();
        }
      });
    }
    this.phoneDisplayEl.querySelectorAll('[data-station]').forEach((card) => {
      card.addEventListener('click', () => {
        const stId = card.getAttribute('data-station');
        if (this.audioEngine && stId) {
          this.audioEngine.setRadioStation?.(stId);
          this._renderPhone();
        }
      });
    });
    const radioVolSlider = document.getElementById('vc-radio-vol-slider');
    if (radioVolSlider) {
      radioVolSlider.addEventListener('input', (e) => {
        const val = parseInt(e.target.value, 10);
        this.displaySettings.musicVolume = val;
        const disp = document.getElementById('vc-radio-vol-val');
        if (disp) disp.textContent = `${val}%`;
        if (this.audioEngine) {
          this.audioEngine.setMusicVolume?.(val / 100);
        }
      });
    }

    // Location POI buttons & clear waypoint
    this.phoneDisplayEl.querySelectorAll('.vc-poi-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const x = parseFloat(btn.getAttribute('data-x'));
        const z = parseFloat(btn.getAttribute('data-z'));
        const label = btn.getAttribute('data-label') || 'POI';
        this.setWaypoint(x, z, label, '#38f28c');
        this.closePhone();
      });
    });
    const clearWpBtn = document.getElementById('vc-loc-clear-wp-btn');
    if (clearWpBtn) {
      clearWpBtn.addEventListener('click', () => {
        this.clearWaypoint();
        this._renderPhone();
      });
    }
    const expandMapBtn = document.getElementById('vc-loc-expand-full-map-btn');
    if (expandMapBtn) {
      expandMapBtn.addEventListener('click', () => {
        this.closePhone();
        if (typeof this.callbacks.onOpenFullMap === 'function') {
          this.callbacks.onOpenFullMap();
        }
      });
    }

    // Call screen buttons
    this.phoneDisplayEl.querySelectorAll('.vc-contact-call-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const name = btn.getAttribute('data-name');
        const clip = btn.getAttribute('data-clip');
        this._playSFX('pager_beep');
        if (clip) this._playVoice(clip);
        this._callout(`CALL CONNECTED: ${name.toUpperCase()}`, 'ENCRYPTED LINE', '#ffd60a');
      });
    });

    // Settings Sliders & Toggles
    const celToggle = document.getElementById('vc-set-cel-toggle');
    if (celToggle) {
      celToggle.addEventListener('click', () => {
        this.displaySettings.celShading = !this.displaySettings.celShading;
        if (typeof this.world.setCelShading === 'function') {
          this.world.setCelShading(this.displaySettings.celShading);
        }
        this._renderPhone();
      });
    }
    const scanToggle = document.getElementById('vc-set-scanlines-toggle');
    if (scanToggle) {
      scanToggle.addEventListener('click', () => {
        this.displaySettings.scanlines = !this.displaySettings.scanlines;
        this._renderPhone();
      });
    }

    // Notification shade handle & close button
    const shadeHandle = document.getElementById('vc-shade-handle');
    if (shadeHandle) {
      shadeHandle.addEventListener('click', () => {
        this.notificationsOpen = false;
        this._playSFX('ui_tab');
        this._renderPhone();
      });
    }
    const shadeCloseBtn = document.getElementById('vc-shade-close-btn');
    if (shadeCloseBtn) {
      shadeCloseBtn.addEventListener('click', () => {
        this.notificationsOpen = false;
        this._playSFX('ui_tab');
        this._renderPhone();
      });
    }

    // Notification shade tabs & actions
    this.phoneDisplayEl.querySelectorAll('.message-tabs button').forEach((btn) => {
      btn.addEventListener('click', () => {
        this.activeNotificationTab = btn.getAttribute('data-filter') || 'all';
        this._renderPhone();
      });
    });
    const clearAllBtn = document.getElementById('vc-shade-clear-all-btn');
    if (clearAllBtn) {
      clearAllBtn.addEventListener('click', () => {
        this.notifications = [];
        this._renderPhone();
      });
    }
    this.phoneDisplayEl.querySelectorAll('.vc-shade-dismiss-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const id = parseFloat(btn.getAttribute('data-id'));
        this.notifications = this.notifications.filter((n) => n.id !== id);
        this._renderPhone();
      });
    });
    this.phoneDisplayEl.querySelectorAll('.vc-shade-nav-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const sc = btn.getAttribute('data-screen');
        this.navigateTo(sc);
      });
    });
    const qcRadio = document.getElementById('vc-shade-qc-radio');
    if (qcRadio) {
      qcRadio.addEventListener('click', () => {
        if (this.audioEngine) {
          this.audioEngine.toggleRadioPlayPause?.();
          this._renderPhone();
        }
      });
    }
    const qcMute = document.getElementById('vc-shade-qc-mute');
    if (qcMute) {
      qcMute.addEventListener('click', () => {
        if (this.audioEngine) {
          const cur = this.audioEngine.muted || false;
          this.audioEngine.setMuted?.(!cur);
          this._callout(!cur ? 'AUDIO MUTED' : 'AUDIO UNMUTED', 'SETTINGS');
        }
      });
    }
    const qcGps = document.getElementById('vc-shade-qc-gps');
    if (qcGps) {
      qcGps.addEventListener('click', () => {
        this.clearWaypoint();
        this._renderPhone();
      });
    }
  }

  _executeContrabandTrade(dealer, commId, action, reqQty = 1) {
    const comm = COMMODITIES.find((c) => c.id === commId);
    if (!comm) return;
    const pInfo = (this.marketPrices[dealer.id] && this.marketPrices[dealer.id][commId]) || {
      price: comm.basePrice
    };
    const unitPrice = pInfo.price;
    const cash = this._getPlayerCash();
    const freeSpace = Math.max(0, this.briefcaseCap - this.getBriefcaseUsed());
    const owned = this.briefcase[commId] || 0;

    let tradedUnits = 0;
    if (action === 'buy' || action === 'buymax') {
      const affordable = Math.floor(cash / unitPrice);
      const qty = action === 'buy' ? Math.min(reqQty, freeSpace, affordable) : Math.min(freeSpace, affordable);
      if (qty <= 0) {
        this._playSFX('ui_error');
        this._callout(
          freeSpace <= 0 ? 'BRIEFCASE FULL (50/50)! STORE IN VAULT OR SELL.' : 'INSUFFICIENT CASH FOR TRADE!',
          'CYBERCELL TRADE'
        );
        return;
      }
      const totalCost = qty * unitPrice;
      this.briefcase[commId] = owned + qty;
      this.netProfit -= totalCost;
      this._addPlayerCash(-totalCost, `BOUGHT ${qty}x ${comm.name}`);
      tradedUnits = qty;
      this._playSFX('cash_register');
      this._callout(`BOUGHT ${qty}x ${comm.name} @ $${unitPrice.toLocaleString()} (-$${totalCost.toLocaleString()})`, dealer.name);
    } else if (action === 'sell' || action === 'sellall') {
      const qty = action === 'sell' ? Math.min(reqQty, owned) : owned;
      if (qty <= 0) {
        this._playSFX('ui_error');
        return;
      }
      const totalRevenue = qty * unitPrice;
      this.briefcase[commId] = owned - qty;
      this.netProfit += totalRevenue;
      this._addPlayerCash(totalRevenue, `SOLD ${qty}x ${comm.name}`);
      tradedUnits = qty;
      this._playSFX('cash_register');
      this._callout(`SOLD ${qty}x ${comm.name} @ $${unitPrice.toLocaleString()} (+$${totalRevenue.toLocaleString()})`, dealer.name);
    }

    // ACPD Undercover Sting check in high surveillance turf
    if (tradedUnits >= 3 && Math.random() < dealer.surveillance * 0.45) {
      this._triggerPoliceWanted(2, '2-STAR ACPD UNDERCOVER STING!');
      this.addNotification({
        type: 'alert',
        title: 'ACPD AMBUSH!',
        body: `Undercover Vice detectives ambushed your deal at ${dealer.name.toUpperCase()}! 2-Star heat triggered.`,
        time: 'JUST NOW'
      });
    }

    this._renderPhone();
  }

  _executeVaultTransfer(dir, commId, reqQty = 1) {
    const inCase = this.briefcase[commId] || 0;
    const inVault = this.safehouseStash[commId] || 0;
    const vaultFree = Math.max(0, this.stashCap - this.getStashUsed());
    const caseFree = Math.max(0, this.briefcaseCap - this.getBriefcaseUsed());

    if (dir === 'to_vault') {
      const qty = Math.min(reqQty, inCase, vaultFree);
      if (qty > 0) {
        this.briefcase[commId] -= qty;
        this.safehouseStash[commId] += qty;
        this._playSFX('stash_transfer');
        this._callout(`STORED ${qty}x IN STARFISH VAULT`, 'SAFEHOUSE');
      } else {
        this._playSFX('ui_error');
      }
    } else {
      const qty = Math.min(reqQty, inVault, caseFree);
      if (qty > 0) {
        this.safehouseStash[commId] -= qty;
        this.briefcase[commId] += qty;
        this._playSFX('stash_transfer');
        this._callout(`WITHDREW ${qty}x TO BRIEFCASE`, 'SAFEHOUSE');
      } else {
        this._playSFX('ui_error');
      }
    }
    this._renderPhone();
  }

  _buildSecretsAndAviationGPSHtml() {
    let aviationButtonsHtml = '';
    const targets = (typeof AVIATION_GPS_TARGETS !== 'undefined' ? AVIATION_GPS_TARGETS : []);
    for (const tgt of targets) {
      aviationButtonsHtml += `
        <button type="button" class="button vc-gps-btn" data-x="${tgt.x}" data-z="${tgt.z}" data-label="${tgt.label}" data-color="${tgt.color}" style="font-size:7px;padding:4px 6px;">
          📍 ${tgt.label}
        </button>
      `;
    }

    let tikiButtonsHtml = '';
    for (const tiki of this.tikiPackages) {
      const collected = tiki.collected;
      tikiButtonsHtml += `
        <button type="button" class="button vc-gps-btn" data-x="${tiki.x}" data-z="${tiki.z}" data-label="${tiki.label}" data-color="#00f6ff" style="font-size:7px;padding:4px 6px;opacity:${collected ? '0.4' : '1.0'};">
          ${collected ? '✓' : '📍'} ${tiki.label}
        </button>
      `;
    }

    return `
      <div style="margin-top:10px;padding:10px;background:var(--panel);border:1px solid var(--line);border-radius:4px;">
        <small style="color:var(--cyan);font:700 7px var(--font-mono);display:block;margin-bottom:6px;">
          SECRET AVIATION & FLIGHT RADAR GPS
        </small>
        <div style="display:flex;flex-wrap:wrap;gap:4px;">
          ${aviationButtonsHtml}
        </div>
        <small style="color:var(--gold);font:700 7px var(--font-mono);display:block;margin:10px 0 6px;">
          HIDDEN JADE TIKIS (${this.tikiCollectedCount}/10 COLLECTED)
        </small>
        <div style="display:flex;flex-wrap:wrap;gap:4px;">
          ${tikiButtonsHtml}
        </div>
      </div>
    `;
  }

  startRampage(rampageId = 'neon_arcade_blitz') {
    const def = RAMPAGE_DEFS[rampageId] || RAMPAGE_DEFS.neon_arcade_blitz;
    this.activeRampage = {
      id: def.id,
      title: def.title,
      subtitle: def.subtitle,
      progress: 0,
      target: def.target,
      timeLeft: def.duration,
      duration: def.duration,
      rewardCash: def.rewardCash,
      color: def.color,
      acceptsTypes: def.acceptsTypes
    };
    this.comboChain = 1;
    this.comboTimer = this.comboMaxWindow;

    // Grant challenge weapon + ammo so player can immediately engage targets
    if (def.weaponGrant) {
      this._grantWeaponOrAmmo(def.weaponGrant, 99);
    }

    this._playSFX('rampage_start');
    this._callout(`💀 RAMPAGE STARTED: ${def.title} — ${def.subtitle}`, 'RAMPAGE');
    this._updateRampageDOM();
    return this.activeRampage;
  }

  recordRampageProgress(type = 'any', amount = 1) {
    // Advance Grand Theft Argon Combo Chain Multiplier on any kill / wreck
    this.comboChain = Math.min(6, (this.comboChain || 0) + 1);
    this.comboTimer = this.comboMaxWindow;
    if (this.comboChain > this.bestComboChain) {
      this.bestComboChain = this.comboChain;
    }

    const comboBonus = this.comboChain * 75;
    this._addPlayerCash(comboBonus, this.getComboLabel());

    if (this.activeRampage) {
      this.activeRampage.progress = Math.min(
        this.activeRampage.target,
        this.activeRampage.progress + Math.max(1, amount)
      );
      if (this.activeRampage.progress >= this.activeRampage.target) {
        this._completeActiveRampage();
      }
    }

    this._updateRampageDOM();
  }

  // Convenience aliases for combatSystem / vehicleSystem hooks
  onEnemyKilled(weaponId = 'any') {
    this.recordRampageProgress(weaponId, 1);
  }

  onVehicleDestroyed(isPolice = false) {
    this.recordRampageProgress(isPolice ? 'police_vehicle' : 'vehicle', 1);
  }

  getComboLabel() {
    if (this.comboChain <= 0 || this.comboTimer <= 0) return '';
    return COMBO_LABELS[Math.min(COMBO_LABELS.length - 1, this.comboChain)];
  }

  _completeActiveRampage() {
    if (!this.activeRampage) return;
    const r = this.activeRampage;
    this.activeRampage = null;

    this._addPlayerCash(r.rewardCash, `RAMPAGE PASSED: ${r.title}`);
    // Restore player full health & armor
    const ps = this.lastPlayerState;
    if (ps) {
      if (typeof ps.health === 'number') ps.health = ps.maxHealth || 100;
      if (typeof ps.armor === 'number') ps.armor = ps.maxArmor || 100;
    }

    this._playSFX('rampage_complete');
    this._callout(
      `🏆 RAMPAGE PASSED: ${r.title}! +$${r.rewardCash.toLocaleString()} BONUS & FULL HEALTH/ARMOR RESTORED!`,
      'VICE KINGPIN'
    );
    this._updateRampageDOM();
  }

  _updateRampageDOM() {
    if (this.rampageBannerEl) {
      if (this.activeRampage) {
        const r = this.activeRampage;
        this.rampageBannerEl.style.display = 'flex';
        this.rampageBannerEl.innerHTML = `
          <div style="font-size:20px;color:#ffe600;letter-spacing:1.2px;">
            💀 ${r.title}: ${r.progress} / ${r.target}   |   ⏱️ ${r.timeLeft.toFixed(1)}s
          </div>
          <div style="font-family:'Courier New',monospace;font-size:12px;color:#00f6ff;">
            ${r.subtitle}
          </div>
        `;
      } else {
        this.rampageBannerEl.style.display = 'none';
      }
    }

    if (this.comboPopupEl) {
      if (this.activeRampage && this.comboChain >= 2 && this.comboTimer > 0) {
        this.comboPopupEl.style.display = 'block';
        this.comboPopupEl.textContent = `${this.getComboLabel()} (${this.comboTimer.toFixed(1)}s)`;
      } else {
        this.comboPopupEl.style.display = 'none';
      }
    }
  }

  // ============================================================================
  // PROXIMITY CONTEXTUAL TRIGGERS & MAIN UPDATE LOOP
  // ============================================================================

  _triggerNearbyContext() {
    const ctx = this.nearbyContext;
    if (!ctx) return;
    this.interactCooldown = 1.0;

    if (ctx.type === 'molotov_station') {
      this.startMolotovMiniGame();
    } else if (ctx.type === 'dealer') {
      this.openDealerTrade(ctx.dealerData);
    } else if (ctx.type === 'safehouse_stash') {
      this.openPDA('stash');
    } else if (ctx.type === 'dumpster' || ctx.type === 'beach_stash') {
      this.startStashMiniGame(ctx.stashData);
    } else if (ctx.type === 'rampage') {
      this.startRampage(ctx.rampageDef.id);
    }
  }

  update(dt, playerState, inputState) {
    const safeDt = Math.min(0.1, Math.max(0.001, dt || 0.016));
    if (playerState) this.lastPlayerState = playerState;
    if (this.interactCooldown > 0) this.interactCooldown = Math.max(0, this.interactCooldown - safeDt);

    // 1. Update Market Cycle every 75 seconds
    this.marketCycleTimer += safeDt;
    if (this.marketCycleTimer >= 75.0) {
      this.marketCycleTimer = 0;
      this._generateMarketCycle(this.marketCycleIndex + 1);
    }

    // 2. Update Active Mini-Game Canvas & Timer
    if (this.activeMiniGame) {
      const mg = this.activeMiniGame;
      mg.timer = Math.max(0, mg.timer - safeDt);

      // Update spark particles
      for (let i = mg.sparks.length - 1; i >= 0; i--) {
        const sp = mg.sparks[i];
        sp.x += sp.vx * safeDt;
        sp.y += sp.vy * safeDt;
        sp.life -= safeDt;
        if (sp.life <= 0) mg.sparks.splice(i, 1);
      }

      if (mg.timer <= 0) {
        if (mg.type === 'hotwire') {
          this._triggerPoliceWanted(1, 'HOTWIRE CAR ALARM TRIGGERED 1-STAR ACPD DISPATCH!');
          this._callout('🚨 CAR ALARM SOUNDED! 1-STAR ACPD DISPATCH ALERTED!', 'ACPD DISPATCH');
        }
        // Complete or close gracefully so player is never soft-locked
        this._finishMiniGameSuccess();
        return;
      }

      this._syncMiniGameHeader();
      this._renderMiniGameCanvas();
    }

    // 3. Update Stash Cooldowns
    for (const [id, cd] of this.stashCooldowns.entries()) {
      if (cd <= safeDt) this.stashCooldowns.delete(id);
      else this.stashCooldowns.set(id, cd - safeDt);
    }

    // 4. Update Combo Chain & Active Rampage Timer
    if (this.comboTimer > 0) {
      this.comboTimer = Math.max(0, this.comboTimer - safeDt);
      if (this.comboTimer <= 0) this.comboChain = 0;
    }

    if (this.activeRampage) {
      this.activeRampage.timeLeft = Math.max(0, this.activeRampage.timeLeft - safeDt);
      if (this.activeRampage.timeLeft <= 0) {
        const failedTitle = this.activeRampage.title;
        this.activeRampage = null;
        this._callout(`⏱️ RAMPAGE TIME EXPIRED: ${failedTitle}`, 'RAMPAGE');
      }
    }
    this._updateRampageDOM();

    // 5. Animate 3D World Markers & Check Player Proximity
    const px =
      (playerState && (playerState.x ?? (playerState.position && playerState.position.x))) ?? 0;
    const py =
      (playerState && (playerState.y ?? (playerState.position && playerState.position.y))) ?? 0;
    const pz =
      (playerState && (playerState.z ?? (playerState.position && playerState.position.z))) ?? 0;

    // Update current district estimate
    if (px > 18) {
      this.activeDistrict = pz >= 0 ? 'Ocean Beach' : 'Washington Beach';
    } else if (px > -36) {
      this.activeDistrict = 'Starfish Island';
    } else {
      this.activeDistrict = pz < 0 ? 'Little Haiti' : 'Little Havana';
    }

    const timeNow = (typeof performance !== 'undefined' ? performance.now() : Date.now()) * 0.001;
    let closestMarker = null;
    let closestDist = Infinity;

    for (const m of this.worldMarkers) {
      if (m.spinner) {
        m.spinner.rotation.y += safeDt * 2.4;
        m.spinner.position.y = 1.65 + Math.sin(timeNow * 3.2 + m.x) * 0.18;
      }
      if (m.ring) {
        const pulse = 1.0 + Math.sin(timeNow * 4.0 + m.z) * 0.08;
        m.ring.scale.set(pulse, pulse, 1);
      }

      const dist = Math.hypot(px - m.x, pz - m.z);
      if (dist <= m.radius && dist < closestDist) {
        if ((m.type === 'dumpster' || m.type === 'beach_stash') && this.stashCooldowns.has(m.id)) {
          continue;
        }
        closestDist = dist;
        closestMarker = m;
      }
    }

    // 6. Animate & Check Proximity for 10 Collectible 3D Jade Tiki Statues (Hidden Packages)
    if (this.tikiPackages && this.tikiPackages.length > 0) {
      for (const tiki of this.tikiPackages) {
        if (tiki.collected) continue;
        if (tiki.spinner) {
          tiki.spinner.rotation.y += safeDt * 2.6;
          tiki.spinner.position.y = 1.45 + Math.sin(timeNow * 3.5 + tiki.x) * 0.20;
        }
        if (tiki.ring) {
          const tPulse = 1.0 + Math.sin(timeNow * 4.2 + tiki.z) * 0.10;
          tiki.ring.scale.set(tPulse, tPulse, 1);
        }

        const tikiDist = Math.hypot(px - tiki.x, pz - tiki.z);
        if (tikiDist <= 4.2) {
          tiki.collected = true;
          if (tiki.mesh) tiki.mesh.visible = false;
          this.tikiCollectedCount++;

          // Grant +$2,500 cash, +50 MAC-10 ammo, and +25 Armor
          this._addPlayerCash(playerState, 2500, 'HIDDEN TIKI PACKAGE');
          this._grantWeaponOrAmmo('mac10', 50);
          if (playerState && typeof playerState.armor === 'number') {
            playerState.armor = Math.min(playerState.maxArmor || 100, playerState.armor + 25);
          }
          if (this.combatSystem && typeof this.combatSystem.armor === 'number') {
            this.combatSystem.armor = Math.min(
              this.combatSystem.maxArmor || 100,
              this.combatSystem.armor + 25
            );
          }

          this.callbacks.onCallout?.(
            `HIDDEN TIKI ${this.tikiCollectedCount}/10 FOUND!`,
            `${tiki.name.toUpperCase()} • +$2,500`,
            '#39ff14'
          );
          this.callbacks.onPlaySFX?.('cash');
          if (this.pdaOpen) {
            this._renderPDAContent();
          }
        }
      }
    }

    // 7. Check Easter Egg & Landmark Proximity Discoveries
    this._checkEasterEggDiscoveries(playerState);

    // Update 3D Neon GPS Waypoint Arrow above player
    if (this.waypoint && this.waypointArrowMesh) {
      const dx = this.waypoint.x - px;
      const dz = this.waypoint.z - pz;
      const wpDist = Math.hypot(dx, dz);
      if (wpDist < 4.5) {
        this.clearWaypoint();
      } else {
        this.waypointArrowMesh.visible = true;
        this.waypointArrowMesh.position.set(px, py + 3.1, pz);
        this.waypointArrowMesh.rotation.y = Math.atan2(dx, dz);
      }
    }

    // Update Contextual Proximity Banner
    this.nearbyContext = closestMarker;
    if (this.ctxPromptEl) {
      if (closestMarker && !this.isModalOpen()) {
        let actionLabel = '[E] INTERACT';
        if (closestMarker.type === 'molotov_station') {
          actionLabel = "⛽ [E] PUMP HIGH-OCTANE MOLOTOVS AT ARGON GAS '86";
        } else if (closestMarker.type === 'dealer') {
          actionLabel = `💼 [E] TRADE CONTRABAND WITH ${closestMarker.label.toUpperCase()}`;
        } else if (closestMarker.type === 'safehouse_stash') {
          actionLabel = '🏛️ [E] OPEN STARFISH MANSION VAULT STASH';
        } else if (closestMarker.type === 'dumpster' || closestMarker.type === 'beach_stash') {
          actionLabel = `🗑️ [E] RUMMAGE ${closestMarker.label.toUpperCase()}`;
        } else if (closestMarker.type === 'rampage') {
          actionLabel = `💀 [E] START ${closestMarker.label.toUpperCase()}`;
        }
        this.ctxPromptEl.style.display = 'flex';
        this.ctxPromptEl.textContent = actionLabel;

        // Also check inputState.interact if passed by main loop
        if (
          inputState &&
          (inputState.interact || inputState.use || inputState.action) &&
          this.interactCooldown <= 0
        ) {
          this._triggerNearbyContext();
        }
      } else {
        this.ctxPromptEl.style.display = 'none';
      }
    }
  }

  // ============================================================================
  // HUD & RADAR MINIMAP STATE EXPORT
  // ============================================================================

  getInteractableMarkers() {
    const baseMarkers = this.worldMarkers.map((m) => ({
      id: m.id,
      type: m.type,
      label: m.label,
      x: m.x,
      z: m.z,
      color: m.color
    }));

    const tikiMarkers = (this.tikiPackages || [])
      .filter((t) => !t.collected)
      .map((t) => ({
        id: t.id,
        type: 'tiki',
        label: `HIDDEN TIKI: ${t.name}`,
        x: t.x,
        z: t.z,
        color: '#39ff14'
      }));

    return baseMarkers.concat(tikiMarkers);
  }

  getEconomyHUDState() {
    return {
      unreadTipsCount: this.unreadTipsCount,
      activeDistrict: this.activeDistrict,
      briefcaseUsed: this.getBriefcaseUsed(),
      briefcaseCap: this.briefcaseCap,
      stashUsed: this.getStashUsed(),
      stashCap: this.stashCap,
      netProfit: this.netProfit,
      tikiCollected: this.tikiCollectedCount,
      tikiTotal: 10,
      easterEggsFound: this.discoveredEggsCount,
      activeRampage: this.activeRampage
        ? {
            id: this.activeRampage.id,
            title: this.activeRampage.title,
            subtitle: this.activeRampage.subtitle,
            progress: this.activeRampage.progress,
            target: this.activeRampage.target,
            timeLeft: this.activeRampage.timeLeft,
            duration: this.activeRampage.duration
          }
        : null,
      comboChain: this.comboChain,
      comboLabel: this.getComboLabel(),
      comboTimer: this.comboTimer,
      waypoint: this.waypoint ? { ...this.waypoint } : null
    };
  }
}