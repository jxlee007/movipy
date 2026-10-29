const fs = require('fs');

const content = `/**
 * GTA Bharat - Map Coordinates, Geography & A* Road Network Router
 * 
 * Provides:
 * 1. Expanded 16:9 World Bounds ([-800, 800] x [-450, 450], 1600m x 900m) matching blueprint image.
 * 2. World <-> UV <-> Map pixel projective coordinate transformations.
 * 3. Topological Road Network graph & A* street routing across all city districts.
 */

// ============================================================================
// 1. CANONICAL 16:9 WORLD BOUNDS & PROJECTION HELPERS
// ============================================================================

export const WORLD_BOUNDS = {
  minX: -800.0,
  maxX: 800.0,
  minZ: -450.0,
  maxZ: 450.0,
  get width() {
    return this.maxX - this.minX; // 1600m
  },
  get depth() {
    return this.maxZ - this.minZ; // 900m (16:9 aspect ratio matching blueprint images)
  }
};

export function getWorldBounds() {
  return WORLD_BOUNDS;
}

export function worldToUV(x, z, bounds = WORLD_BOUNDS) {
  const u = (x - bounds.minX) / (bounds.maxX - bounds.minX);
  const v = (z - bounds.minZ) / (bounds.maxZ - bounds.minZ);
  return {
    u: Math.max(0, Math.min(1, u)),
    v: Math.max(0, Math.min(1, v))
  };
}

export function uvToWorld(u, v, bounds = WORLD_BOUNDS) {
  return {
    x: bounds.minX + u * (bounds.maxX - bounds.minX),
    z: bounds.minZ + v * (bounds.maxZ - bounds.minZ)
  };
}

export function worldToMapPixel(x, z, canvasWidth, canvasHeight, bounds = WORLD_BOUNDS) {
  const { u, v } = worldToUV(x, z, bounds);
  return {
    x: u * canvasWidth,
    y: v * canvasHeight,
    px: u * canvasWidth,
    py: v * canvasHeight
  };
}

export function mapPixelToWorld(px, py, canvasWidth, canvasHeight, bounds = WORLD_BOUNDS) {
  const u = px / Math.max(1, canvasWidth);
  const v = py / Math.max(1, canvasHeight);
  return uvToWorld(u, v, bounds);
}

/**
 * Used by gta_minimap_hud.js to crop the exact rotating patch of gta_bharat_map.jpg
 * around the player's current 3D position.
 */
export function getMinimapUVWindow(playerX, playerZ, radarRangeMeters = 180.0, bounds = WORLD_BOUNDS) {
  const center = worldToUV(playerX, playerZ, bounds);
  const radiusU = radarRangeMeters / bounds.width;
  const radiusV = radarRangeMeters / bounds.depth;
  return {
    centerU: center.u,
    centerV: center.v,
    radiusU,
    radiusV
  };
}

// ============================================================================
// 2. GTA BHARAT ROAD NETWORK TOPOLOGY (SCALED TO 1600m x 900m)
// ============================================================================

export const ROAD_NODES = [
  // --- Central Vista & Rajpath Axis (x = 0, y = 0.024) ---
  { id: 'cv_n120',      x: 0,     y: 0.024, z: -320, label: 'North Gate' },
  { id: 'cv_n80',       x: 0,     y: 0.024, z: -210, label: 'North Vista' },
  { id: 'cv_n40',       x: 0,     y: 0.024, z: -105, label: 'Bazaar Approach' },
  { id: 'cv_chowk',     x: 0,     y: 0.028, z: 0,    label: 'Central Chowk Plaza' },
  { id: 'chowk_n',      x: 0,     y: 0.028, z: -38,  label: 'Chowk North Ring' },
  { id: 'chowk_s',      x: 0,     y: 0.028, z: 38,   label: 'Chowk South Ring' },
  { id: 'chowk_w',      x: -38,   y: 0.028, z: 0,    label: 'Chowk West Ring' },
  { id: 'chowk_e',      x: 38,    y: 0.028, z: 0,    label: 'Chowk East Ring' },
  { id: 'cv_p25',       x: 0,     y: 0.024, z: 70,   label: 'Rajpath North' },
  { id: 'cv_p50',       x: 0,     y: 0.024, z: 140,  label: 'Secretariat Plaza' },
  { id: 'cv_gate',      x: 0,     y: 0.024, z: 210,  label: 'India Gate' },
  { id: 'cv_p100',      x: 0,     y: 0.024, z: 280,  label: 'Memorial Boulevard' },
  { id: 'cv_p125',      x: 0,     y: 0.024, z: 350,  label: 'South Vista Gate' },

  // --- East Riverfront Avenue (x = 260) & Yamuna Expressway Flyover ---
  { id: 'ea_n120',      x: 260,   y: 0.024, z: -320, label: 'Riverfront North' },
  { id: 'ea_taj',       x: 260,   y: 0.024, z: -220, label: 'Taj West Cross' },
  { id: 'ea_antilia',   x: 260,   y: 0.024, z: -120, label: 'Antilia Tower' },
  { id: 'ea_ramp',      x: 180,   y: 0.024, z: -80,  label: 'Expressway Approach Ramp' },
  { id: 'ea_bridge',    x: 260,   y: 3.22,  z: -80,  isHighway: true, label: 'Expressway Interchange' },
  { id: 'ea_chowk',     x: 260,   y: 0.024, z: 0,    label: 'East Chowk Link' },
  { id: 'ea_p45',       x: 260,   y: 0.024, z: 120,  label: 'South Block Wing' },
  { id: 'ea_p75',       x: 260,   y: 0.024, z: 210,  label: 'East Vista Cross' },
  { id: 'ea_p120',      x: 260,   y: 0.024, z: 320,  label: 'Riverfront South' },

  // --- Eastern River Expressway Suspension Bridge Deck (crossing diagonal river) ---
  { id: 'br_mid',       x: 390,   y: 3.22,  z: -80,  isHighway: true, label: 'River Bridge Pylon' },
  { id: 'br_east',      x: 520,   y: 3.22,  z: -80,  isHighway: true, label: 'East Bridge Pier' },

  // --- Taj Mahal Complex & Riverbank Promenade ---
  { id: 'taj_north',    x: 420,   y: 0.024, z: -320, label: 'Yamuna Riverbank' },
  { id: 'taj_gate',     x: 420,   y: 2.20,  z: -220, label: 'Taj Mahal Promenade' },
  { id: 'taj_gardens',  x: 420,   y: 0.024, z: -140, label: 'Charbagh Gardens' },

  // --- Inner West Corridor (x = -240) ---
  { id: 'wh_n120',      x: -240,  y: 0.024, z: -320, label: 'Royal Bypass North' },
  { id: 'wh_n80',       x: -240,  y: 0.024, z: -210, label: 'Palace Cross' },
  { id: 'wh_n45',       x: -240,  y: 0.024, z: -120, label: 'Royal Avenue' },
  { id: 'wh_chowk',     x: -240,  y: 0.024, z: 0,    label: 'West Chowk Link' },
  { id: 'wh_p25',       x: -240,  y: 0.024, z: 70,   label: 'Heritage North' },
  { id: 'wh_p50',       x: -240,  y: 0.024, z: 140,  label: 'North Block Wing' },
  { id: 'wh_p75',       x: -240,  y: 0.024, z: 210,  label: 'Heritage East' },
  { id: 'wh_p120',      x: -240,  y: 0.024, z: 320,  label: 'Heritage South' },

  // --- Amber Fort Serpentine Hill Ascent ---
  { id: 'amb_base',     x: -240,  y: 0.024, z: -210, label: 'Amber Mountain Base' },
  { id: 'amb_gate',     x: -420,  y: 2.05,  z: -200, label: 'Amber Suraj Pol Gate' },

  // --- Colonial Heritage Quarter / Fort District (x = -480) ---
  { id: 'col_n120',     x: -480,  y: 0.024, z: -320, label: 'Amber Ridge North' },
  { id: 'col_jaipur',   x: -480,  y: 2.05,  z: -200, label: 'Jaipur Palace Court' },
  { id: 'col_n45',      x: -480,  y: 0.024, z: -120, label: 'Palace West' },
  { id: 'col_w0',       x: -480,  y: 0.024, z: 0,    label: 'Fort West Link' },
  { id: 'col_p30',      x: -480,  y: 0.024, z: 80,   label: 'Old Mint Street' },
  { id: 'col_clock',    x: -480,  y: 0.024, z: 210,  label: 'Victoria Clock Tower' },
  { id: 'col_p115',     x: -480,  y: 0.024, z: 310,  label: 'Colonial Docks' },

  // --- Outer Heritage Perimeter (x = -650) ---
  { id: 'cfw_n75',      x: -650,  y: 2.05,  z: -200, label: 'Amber Bastion West' },
  { id: 'cfw_p30',      x: -650,  y: 0.024, z: 80,   label: 'Fort Seawall North' },
  { id: 'cfw_clock',    x: -650,  y: 0.024, z: 210,  label: 'Customs House' },
  { id: 'cfw_p115',     x: -650,  y: 0.024, z: 310,  label: 'Fort Seawall South' }
];

export const ROAD_EDGES = [
  // Central Vista vertical axis through Chowk Roundabout
  ['cv_n120', 'cv_n80'], ['cv_n80', 'cv_n40'], ['cv_n40', 'chowk_n'],
  ['chowk_n', 'chowk_w'], ['chowk_w', 'chowk_s'], ['chowk_s', 'chowk_e'], ['chowk_e', 'chowk_n'],
  ['chowk_n', 'cv_chowk'], ['chowk_s', 'cv_chowk'], ['chowk_w', 'cv_chowk'], ['chowk_e', 'cv_chowk'],
  ['chowk_s', 'cv_p25'], ['cv_p25', 'cv_p50'], ['cv_p50', 'cv_gate'],
  ['cv_gate', 'cv_p100'], ['cv_p100', 'cv_p125'],

  // East Riverfront Avenue vertical axis
  ['ea_n120', 'ea_taj'], ['ea_taj', 'ea_antilia'], ['ea_antilia', 'ea_ramp'],
  ['ea_ramp', 'ea_bridge'], ['ea_antilia', 'ea_chowk'],
  ['ea_chowk', 'ea_p45'], ['ea_p45', 'ea_p75'], ['ea_p75', 'ea_p120'],

  // Yamuna Expressway Elevated Bridge (IsHighway = true)
  ['ea_bridge', 'br_mid'], ['br_mid', 'br_east'],

  // Taj Mahal & Riverbank connections
  ['ea_n120', 'taj_north'], ['ea_taj', 'taj_gate'], ['taj_north', 'taj_gate'],
  ['taj_gate', 'taj_gardens'], ['taj_gardens', 'ea_antilia'],

  // Inner West Corridor vertical axis
  ['wh_n120', 'wh_n80'], ['wh_n80', 'wh_n45'], ['wh_n45', 'wh_chowk'],
  ['wh_chowk', 'chowk_w'], ['wh_chowk', 'wh_p25'], ['wh_p25', 'wh_p50'],
  ['wh_p50', 'wh_p75'], ['wh_p75', 'wh_p120'],

  // Amber Fort Serpentine Hill Ascent
  ['wh_n80', 'amb_base'], ['amb_base', 'amb_gate'], ['amb_gate', 'col_jaipur'],

  // Colonial Fort Corridor vertical axis
  ['col_n120', 'col_jaipur'], ['col_jaipur', 'col_n45'], ['col_n45', 'col_w0'],
  ['col_w0', 'col_p30'], ['col_p30', 'col_clock'], ['col_clock', 'col_p115'],

  // Outer Fort West vertical axis
  ['cfw_n75', 'col_jaipur'],
  ['cfw_p30', 'cfw_clock'], ['cfw_clock', 'cfw_p115'],

  // --- Horizontal Cross Streets & District Connectors ---
  // North Ring Link
  ['col_n120', 'wh_n120'], ['wh_n120', 'cv_n120'], ['cv_n120', 'ea_n120'],

  // Jaipur Palace to Taj West Link
  ['col_jaipur', 'wh_n80'], ['wh_n80', 'cv_n80'], ['cv_n80', 'ea_taj'],

  // Antilia / Palace Mid-Cross
  ['col_n45', 'wh_n45'], ['wh_n45', 'cv_n40'], ['cv_n40', 'ea_antilia'],

  // Central Chowk East-West Grand Cross
  ['col_w0', 'wh_chowk'], ['wh_chowk', 'chowk_w'], ['chowk_e', 'ea_chowk'],

  // Secretariat & North/South Block Cross
  ['col_p30', 'wh_p25'], ['cfw_p30', 'col_p30'],
  ['wh_p50', 'cv_p50'], ['cv_p50', 'ea_p45'],

  // India Gate & Victoria Clock Tower Grand Promenade
  ['cfw_clock', 'col_clock'], ['col_clock', 'wh_p75'],
  ['wh_p75', 'cv_gate'], ['cv_gate', 'ea_p75'],

  // South Ring Link
  ['cfw_p115', 'col_p115'], ['col_p115', 'wh_p120'],
  ['wh_p120', 'cv_p125'], ['cv_p125', 'ea_p120']
];

// Build adjacency lookup map with highway speed weighting
const ADJACENCY = new Map();
for (const n of ROAD_NODES) {
  ADJACENCY.set(n.id, []);
}
for (const [u, v] of ROAD_EDGES) {
  const nodeU = ROAD_NODES.find((n) => n.id === u);
  const nodeV = ROAD_NODES.find((n) => n.id === v);
  if (nodeU && nodeV) {
    const dist = Math.hypot(nodeU.x - nodeV.x, (nodeU.y || 0.02) - (nodeV.y || 0.02), nodeU.z - nodeV.z);
    const isHw = Boolean(nodeU.isHighway && nodeV.isHighway);
    const cost = isHw ? dist * 0.55 : dist; // San Andreas Highway preference
    ADJACENCY.get(u).push({ id: v, dist, cost, isHighway: isHw });
    ADJACENCY.get(v).push({ id: u, dist, cost, isHighway: isHw });
  }
}

export function findNearestRoadNode(x, z) {
  let closest = ROAD_NODES[0];
  let minD = Infinity;
  for (let i = 0; i < ROAD_NODES.length; i++) {
    const n = ROAD_NODES[i];
    const d = Math.hypot(n.x - x, n.z - z);
    if (d < minD) {
      minD = d;
      closest = n;
    }
  }
  return closest;
}

/**
 * Computes an A* shortest path across the GTA Bharat street network.
 * Returns an array of world waypoints [{x, z}, ...] from start to target.
 */
export function calculateGpsRoute(startX, startZ, targetX, targetZ) {
  const startNode = findNearestRoadNode(startX, startZ);
  const targetNode = findNearestRoadNode(targetX, targetZ);

  if (startNode.id === targetNode.id) {
    return [
      { x: startX, z: startZ },
      { x: startNode.x, z: startNode.z },
      { x: targetX, z: targetZ }
    ];
  }

  const openSet = new Set([startNode.id]);
  const cameFrom = new Map();
  const gScore = new Map();
  const fScore = new Map();

  for (const n of ROAD_NODES) {
    gScore.set(n.id, Infinity);
    fScore.set(n.id, Infinity);
  }

  gScore.set(startNode.id, 0);
  fScore.set(startNode.id, Math.hypot(startNode.x - targetNode.x, startNode.z - targetNode.z));

  while (openSet.size > 0) {
    let currentId = null;
    let lowestF = Infinity;
    for (const id of openSet) {
      const f = fScore.get(id);
      if (f < lowestF) {
        lowestF = f;
        currentId = id;
      }
    }

    if (currentId === targetNode.id) {
      const path = [];
      let curr = currentId;
      while (curr) {
        const node = ROAD_NODES.find((n) => n.id === curr);
        if (node) path.unshift({ x: node.x, z: node.z });
        curr = cameFrom.get(curr);
      }
      return [
        { x: startX, z: startZ },
        ...path,
        { x: targetX, z: targetZ }
      ];
    }

    openSet.delete(currentId);
    const neighbors = ADJACENCY.get(currentId) || [];

    for (const edge of neighbors) {
      const tentativeG = gScore.get(currentId) + edge.dist;
      if (tentativeG < gScore.get(edge.id)) {
        cameFrom.set(edge.id, currentId);
        gScore.set(edge.id, tentativeG);
        const neighborNode = ROAD_NODES.find((n) => n.id === edge.id);
        const h = Math.hypot(neighborNode.x - targetNode.x, neighborNode.z - targetNode.z);
        fScore.set(edge.id, tentativeG + h);
        openSet.add(edge.id);
      }
    }
  }

  return [
    { x: startX, z: startZ },
    { x: targetX, z: targetZ }
  ];
}

// ============================================================================
// 3. COORDINATE TRANSFORMATIONS (WORLD <-> FULL MAP CANVAS)
// ============================================================================

export class WorldMapCoordinates {
  constructor() {
    this.viewWidth = 800;
    this.viewHeight = 600;
    this.panX = 0; // World center X offset
    this.panZ = 0; // World center Z offset
    this.zoom = 1.0;
    this.baseScale = 0.55; // 1 meter = 0.55 pixels at zoom 1.0 (fits 1600m in ~880px)
  }

  updateViewport(width, height) {
    this.viewWidth = width;
    this.viewHeight = height;
  }

  setPan(worldX, worldZ) {
    this.panX = worldX;
    this.panZ = worldZ;
  }

  setZoom(zoomVal) {
    this.zoom = Math.max(0.15, Math.min(8.0, zoomVal));
  }

  /**
   * Converts world coordinates (x, z) to canvas screen pixels (px, py).
   */
  worldToCanvas(wx, wz) {
    const scale = this.baseScale * this.zoom;
    const cx = this.viewWidth * 0.5;
    const cy = this.viewHeight * 0.5;

    const px = cx + (wx - this.panX) * scale;
    const py = cy + (wz - this.panZ) * scale;
    return { x: px, y: py };
  }

  /**
   * Converts canvas screen pixels (px, py) to world coordinates (wx, wz).
   */
  canvasToWorld(px, py) {
    const scale = this.baseScale * this.zoom;
    const cx = this.viewWidth * 0.5;
    const cy = this.viewHeight * 0.5;

    const wx = this.panX + (px - cx) / scale;
    const wz = this.panZ + (py - cy) / scale;
    return { x: wx, z: wz };
  }

  /**
   * Zoom centered at a specific canvas screen point (anchorX, anchorY).
   */
  zoomAtCanvasPoint(factor, anchorX, anchorY) {
    const worldBefore = this.canvasToWorld(anchorX, anchorY);
    this.setZoom(this.zoom * factor);
    const worldAfter = this.canvasToWorld(anchorX, anchorY);

    this.panX += worldBefore.x - worldAfter.x;
    this.panZ += worldBefore.z - worldAfter.z;
  }
}
`;

fs.writeFileSync('web_play/src/ui/map_coords.js', content, 'utf8');
console.log('Successfully wrote web_play/src/ui/map_coords.js');
