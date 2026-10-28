/**
 * GTA Bharat - Map Coordinates, Geography & A* Road Network Router
 * 
 * Provides:
 * 1. World <-> Map projective coordinate transformations for the Bharat Diorama.
 * 2. Topological Road Network graph & A* street routing for pulsing neon-cyan GPS ribbons.
 * 3. Connecting Central Chowk, India Gate & Central Vista, Taj Mahal Riverfront, Antilia,
 *    Jaipur Palace & Amber Fort, Old Heritage Colonial Quarter, and River Expressway Bridge.
 */

// ============================================================================
// 1. GTA BHARAT ROAD NETWORK TOPOLOGY (INTERSECTIONS & EDGES)
// ============================================================================

export const ROAD_NODES = [
  // --- Central Vista & Rajpath Axis (x = 0, y = 0.024) ---
  { id: 'cv_n120',      x: 0,    y: 0.024, z: -120, label: 'North Gate' },
  { id: 'cv_n80',       x: 0,    y: 0.024, z: -80,  label: 'North Vista' },
  { id: 'cv_n40',       x: 0,    y: 0.024, z: -40,  label: 'Bazaar Approach' },
  { id: 'cv_chowk',     x: 0,    y: 0.028, z: 0,    label: 'Central Chowk Plaza' },
  { id: 'chowk_n',      x: 0,    y: 0.028, z: -18,  label: 'Chowk North Ring' },
  { id: 'chowk_s',      x: 0,    y: 0.028, z: 18,   label: 'Chowk South Ring' },
  { id: 'chowk_w',      x: -18,  y: 0.028, z: 0,    label: 'Chowk West Ring' },
  { id: 'chowk_e',      x: 18,   y: 0.028, z: 0,    label: 'Chowk East Ring' },
  { id: 'cv_p25',       x: 0,    y: 0.024, z: 25,   label: 'Rajpath North' },
  { id: 'cv_p50',       x: 0,    y: 0.024, z: 50,   label: 'Secretariat Plaza' },
  { id: 'cv_gate',      x: 0,    y: 0.024, z: 75,   label: 'India Gate' },
  { id: 'cv_p100',      x: 0,    y: 0.024, z: 100,  label: 'Memorial Boulevard' },
  { id: 'cv_p125',      x: 0,    y: 0.024, z: 125,  label: 'South Vista Gate' },

  // --- East Riverfront Avenue (x = 42) & Yamuna Expressway Flyover ---
  { id: 'ea_n120',      x: 42,   y: 0.024, z: -120, label: 'Riverfront North' },
  { id: 'ea_taj',       x: 42,   y: 0.024, z: -85,  label: 'Taj West Cross' },
  { id: 'ea_antilia',   x: 42,   y: 0.024, z: -45,  label: 'Antilia Tower' },
  { id: 'ea_ramp',      x: 24,   y: 0.024, z: -30,  label: 'Expressway Approach Ramp' },
  { id: 'ea_bridge',    x: 42,   y: 3.22,  z: -30,  isHighway: true, label: 'Expressway Interchange' },
  { id: 'ea_chowk',     x: 42,   y: 0.024, z: 0,    label: 'East Chowk Link' },
  { id: 'ea_p45',       x: 42,   y: 0.024, z: 45,   label: 'South Block Wing' },
  { id: 'ea_p75',       x: 42,   y: 0.024, z: 75,   label: 'East Vista Cross' },
  { id: 'ea_p120',      x: 42,   y: 0.024, z: 120,  label: 'Riverfront South' },

  // --- Eastern River Expressway Suspension Bridge Deck (y = 3.22m, IsHighway = true) ---
  { id: 'br_mid',       x: 88,   y: 3.22,  z: -30,  isHighway: true, label: 'River Bridge Pylon' },
  { id: 'br_east',      x: 130,  y: 3.22,  z: -30,  isHighway: true, label: 'East Bridge Pier' },

  // --- Taj Mahal Complex & Riverbank Promenade (x = 75) ---
  { id: 'taj_north',    x: 75,   y: 0.024, z: -120, label: 'Yamuna Riverbank' },
  { id: 'taj_gate',     x: 75,   y: 2.20,  z: -85,  label: 'Taj Mahal Promenade' },
  { id: 'taj_gardens',  x: 75,   y: 0.024, z: -55,  label: 'Charbagh Gardens' },

  // --- Inner West Corridor (x = -40) ---
  { id: 'wh_n120',      x: -40,  y: 0.024, z: -120, label: 'Royal Bypass North' },
  { id: 'wh_n80',       x: -40,  y: 0.024, z: -80,  label: 'Palace Cross' },
  { id: 'wh_n45',       x: -40,  y: 0.024, z: -45,  label: 'Royal Avenue' },
  { id: 'wh_chowk',     x: -40,  y: 0.024, z: 0,    label: 'West Chowk Link' },
  { id: 'wh_p25',       x: -40,  y: 0.024, z: 25,   label: 'Heritage North' },
  { id: 'wh_p50',       x: -40,  y: 0.024, z: 50,   label: 'North Block Wing' },
  { id: 'wh_p75',       x: -40,  y: 0.024, z: 75,   label: 'Heritage East' },
  { id: 'wh_p120',      x: -40,  y: 0.024, z: 120,  label: 'Heritage South' },

  // --- Amber Fort Serpentine Hill Ascent (y = 0.02 -> 2.05m) ---
  { id: 'amb_base',     x: -40,  y: 0.024, z: -80,  label: 'Amber Mountain Base' },
  { id: 'amb_gate',     x: -65,  y: 2.05,  z: -75,  label: 'Amber Suraj Pol Gate' },

  // --- Colonial Heritage Quarter / Fort District (x = -80) ---
  { id: 'col_n120',     x: -80,  y: 0.024, z: -120, label: 'Amber Ridge North' },
  { id: 'col_jaipur',   x: -80,  y: 2.05,  z: -75,  label: 'Jaipur Palace Court' },
  { id: 'col_n45',      x: -80,  y: 0.024, z: -45,  label: 'Palace West' },
  { id: 'col_w0',       x: -80,  y: 0.024, z: 0,    label: 'Fort West Link' },
  { id: 'col_p30',      x: -80,  y: 0.024, z: 30,   label: 'Old Mint Street' },
  { id: 'col_clock',    x: -80,  y: 0.024, z: 75,   label: 'Victoria Clock Tower' },
  { id: 'col_p115',     x: -80,  y: 0.024, z: 115,  label: 'Colonial Docks' },

  // --- Outer Heritage Perimeter (x = -115) ---
  { id: 'cfw_n75',      x: -115, y: 2.05,  z: -75,  label: 'Amber Bastion West' },
  { id: 'cfw_p30',      x: -115, y: 0.024, z: 30,   label: 'Fort Seawall North' },
  { id: 'cfw_clock',    x: -115, y: 0.024, z: 75,   label: 'Customs House' },
  { id: 'cfw_p115',     x: -115, y: 0.024, z: 115,  label: 'Fort Seawall South' }
];

// Edges connecting intersections across Bharat Diorama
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
  // North Ring Link (z = -120)
  ['col_n120', 'wh_n120'], ['wh_n120', 'cv_n120'], ['cv_n120', 'ea_n120'],

  // Jaipur Palace to Taj West Link (z ≈ -80)
  ['col_jaipur', 'wh_n80'], ['wh_n80', 'cv_n80'], ['cv_n80', 'ea_taj'],

  // Antilia / Palace Mid-Cross (z = -45)
  ['col_n45', 'wh_n45'], ['wh_n45', 'cv_n40'], ['cv_n40', 'ea_antilia'],

  // Central Chowk East-West Grand Cross (z = 0)
  ['col_w0', 'wh_chowk'], ['wh_chowk', 'chowk_w'], ['chowk_e', 'ea_chowk'],

  // Secretariat & North/South Block Cross (z = 45 / 50)
  ['col_p30', 'wh_p25'], ['cfw_p30', 'col_p30'],
  ['wh_p50', 'cv_p50'], ['cv_p50', 'ea_p45'],

  // India Gate & Victoria Clock Tower Grand Promenade (z = 75)
  ['cfw_clock', 'col_clock'], ['col_clock', 'wh_p75'],
  ['wh_p75', 'cv_gate'], ['cv_gate', 'ea_p75'],

  // South Ring Link (z = 115 / 125)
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
// 2. COORDINATE TRANSFORMATIONS (WORLD <-> FULL MAP CANVAS)
// ============================================================================

export class WorldMapCoordinates {
  constructor() {
    this.viewWidth = 800;
    this.viewHeight = 600;
    this.panX = 0; // World center X offset
    this.panZ = 0; // World center Z offset
    this.zoom = 1.0;
    this.baseScale = 1.85; // 1 meter = 1.85 pixels at zoom 1.0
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
    this.zoom = Math.max(0.3, Math.min(6.0, zoomVal));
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
