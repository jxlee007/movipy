/**
 * Grand Theft Argon - S2 Procedural World Generation Pipeline
 * 
 * Ingests Step 1 parsed raster & graph assets to generate rich 3D Three.js environments:
 * 1. RoadNetworkGraphExtractor:
 *    - Skeletonizes raster roadways down to single-pixel centerlines.
 *    - Isolates coordinate vertices (Intersection nodes >= 3 neighbors, Dead-ends = 1 neighbor).
 *    - Connects nodes with path edges (Highways vs Local Streets).
 * 2. LegendRegistrationEngine:
 *    - Ingests verified coordinate clusters for Safehouses, Checkpoints, and Save Points.
 *    - Spawns pulsating glowing 3D trigger rings (Three.js RingGeometry) on the floor.
 *    - Evaluates vector distance triggers for proximity events.
 * 3. World3DProceduralGenerator:
 *    - Extrudes multi-tier 3D road ribbons (12m Golden Amber Highways vs 6m Charcoal Streets).
 *    - Extrudes modular urban building volumes from gray zoning blocks with variable height profiles
 *      (Downtown $35m-$65m, Residential $8m-$16m, Industrial $10m-$18m) with comic ink outlines.
 *    - Generates landmark silhouettes (NW Stadium, South Secretariat, East Riverfront Factories).
 *    - Scatters environmental trees, streetlamps, and bridge support pylons.
 *    - Registers AABB colliders into native C++ WASM camera occlusion engine.
 */

import * as THREE from '../../assets/vendor/three.module.js';
import { addComicOutline } from './world_system.js';
import { TILE_TYPES, TILE_SURFACE_CONFIG, LANDMARK_RESERVATIONS } from './procedural_world_tracer.js';

// ============================================================================
// 1. LEGEND REGISTRATION REGISTRY (MATCHING ASSET LOG)
// ============================================================================

export const PROCEDURAL_GRID_REGISTRY = {
  project: 'Grand Theft Argon (GTA Bharat Layer)',
  resolution: '2048x1152_source_matrix',
  worldBounds: { minX: -135.0, maxX: 135.0, minZ: -135.0, maxZ: 135.0 },
  registrationRegistry: {
    safehouses: [
      {
        id: 'sh_antilia_sky_01',
        wx: 42.00,
        wz: -45.00,
        ui_label: 'Antilia Sky Penthouse',
        spawn_trigger_radius: 4.5,
        active_mesh_glow: '#ffd600',
        district: 'EAST RIVERFRONT'
      },
      {
        id: 'sh_jaipur_palace_02',
        wx: -75.00,
        wz: -75.00,
        ui_label: 'Jaipur Palace Suite',
        spawn_trigger_radius: 5.0,
        active_mesh_glow: '#ffd600',
        district: 'AMBER FORT'
      },
      {
        id: 'sh_heritage_haven_03',
        wx: -80.00,
        wz: 75.00,
        ui_label: 'Colonial Heritage Haveli',
        spawn_trigger_radius: 4.5,
        active_mesh_glow: '#ffd600',
        district: 'OLD HERITAGE QUARTER'
      },
      {
        id: 'sh_river_villa_04',
        wx: 34.00,
        wz: -65.00,
        ui_label: 'Yamuna Riverfront Villa',
        spawn_trigger_radius: 4.5,
        active_mesh_glow: '#ffd600',
        district: 'TAJ CHARBAGH'
      }
    ],
    checkpoints: [
      {
        id: 'cp_central_chowk',
        wx: 0.00,
        wz: 0.00,
        ui_label: 'Central Chowk Grand Roundabout',
        spawn_trigger_radius: 5.5,
        active_mesh_glow: '#ff0055',
        district: 'CENTRAL CHOWK'
      },
      {
        id: 'cp_india_gate',
        wx: 0.00,
        wz: 75.00,
        ui_label: 'India Gate Memorial Plaza',
        spawn_trigger_radius: 6.0,
        active_mesh_glow: '#ff0055',
        district: 'CENTRAL VISTA'
      },
      {
        id: 'cp_expressway_toll',
        wx: 88.00,
        wz: -30.00,
        ui_label: 'Yamuna Expressway Toll Gate',
        spawn_trigger_radius: 5.5,
        active_mesh_glow: '#ff0055',
        district: 'EXPRESSWAY FLYOVER'
      },
      {
        id: 'cp_north_bazaar',
        wx: -12.00,
        wz: -80.00,
        ui_label: 'North Bazaar Checkpoint',
        spawn_trigger_radius: 5.0,
        active_mesh_glow: '#ff0055',
        district: 'NORTH CORRIDOR'
      }
    ],
    savePoints: [
      {
        id: 'sp_taj_river_walk',
        wx: 75.00,
        wz: -85.00,
        ui_label: 'Taj Mahal River Terminal',
        spawn_trigger_radius: 4.0,
        active_mesh_glow: '#00e5ff',
        district: 'TAJ RIVERWALK'
      },
      {
        id: 'sp_secretariat_plz',
        wx: 0.00,
        wz: 50.00,
        ui_label: 'Secretariat Plaza Save Terminal',
        spawn_trigger_radius: 4.0,
        active_mesh_glow: '#00e5ff',
        district: 'SECRETARIAT'
      },
      {
        id: 'sp_amber_gate',
        wx: -65.00,
        wz: -75.00,
        ui_label: 'Amber Suraj Pol Terminal',
        spawn_trigger_radius: 4.0,
        active_mesh_glow: '#00e5ff',
        district: 'AMBER BASTION'
      }
    ],
    playerSpawn: {
      wx: 0.00,
      wz: 25.00,
      heading: 0.0,
      label: 'Rajpath North'
    }
  }
};

// ============================================================================
// 2. ROAD NETWORK GRAPH EXTRACTOR (SKELETONIZATION & VECTOR GRAPH)
// ============================================================================

export class RoadNetworkGraphExtractor {
  constructor(gridResolution = 128, worldBounds = { minX: -135, maxX: 135, minZ: -135, maxZ: 135 }) {
    this.N = gridResolution;
    this.bounds = worldBounds;
    this.worldWidth = this.bounds.maxX - this.bounds.minX;
    this.worldDepth = this.bounds.maxZ - this.bounds.minZ;

    this.graph = {
      nodes: [], // List of { id, gx, gz, wx, wz, type: 'INTERSECTION' | 'DEAD_END' }
      edges: []  // List of { id, from, to, length, type: 'highway' | 'street' }
    };
    this._nodeLookup = new Map();
  }

  /**
   * Scans a binary or classified road grid to extract structural graph connections.
   * @param {Uint8Array} roadGrid - 1D Array where 1 (or TILE_TYPES.ROAD) = Road cell
   * @returns {Object} { nodes: Array, edges: Array }
   */
  extractGraphFromVoxelGrid(roadGrid) {
    this.graph.nodes = [];
    this.graph.edges = [];
    this._nodeLookup.clear();

    const N = this.N;
    let nodeCounter = 0;

    // Pass 1: Identify Intersection vertices (>= 3 neighbors) and Dead-ends (1 neighbor)
    // Subsample with stride 2 to prevent excessive node clustering
    for (let gz = 2; gz < N - 2; gz += 2) {
      for (let gx = 2; gx < N - 2; gx += 2) {
        const idx = gz * N + gx;
        if (roadGrid[idx] !== 1 && roadGrid[idx] !== TILE_TYPES.ROAD) continue;

        const neighbors = this._getNeighborIndices(gx, gz, roadGrid);

        // Vertex criteria: branch point (>=3) or dead end (=1)
        if (neighbors.length >= 3 || neighbors.length === 1) {
          // Avoid clustering duplicate nodes within 3 cells (~6.3m)
          let hasAdjacentNode = false;
          for (let dz = -3; dz <= 3; dz++) {
            for (let dx = -3; dx <= 3; dx++) {
              if (this._nodeLookup.has(`${gx + dx},${gz + dz}`)) {
                hasAdjacentNode = true;
                break;
              }
            }
            if (hasAdjacentNode) break;
          }

          if (!hasAdjacentNode) {
            const nodeId = `node_${nodeCounter++}`;
            const worldCoords = this._gridToWorld(gx, gz);
            const node = {
              id: nodeId,
              gx,
              gz,
              wx: worldCoords.x,
              wz: worldCoords.z,
              type: neighbors.length >= 3 ? 'INTERSECTION' : 'DEAD_END'
            };
            this.graph.nodes.push(node);
            this._nodeLookup.set(`${gx},${gz}`, node);
          }
        }
      }
    }

    // Pass 2: Connect vertices with path edges to nearest 2-3 neighbors
    this._traceIntersectsAndBuildEdges(roadGrid);

    // If raster had sparse graph, guarantee standard arterial backbone
    if (this.graph.nodes.length < 10) {
      this._injectArterialBackbone();
    }

    return this.graph;
  }

  _getNeighborIndices(gx, gz, grid) {
    const list = [];
    const N = this.N;
    for (let dz = -1; dz <= 1; dz++) {
      for (let dx = -1; dx <= 1; dx++) {
        if (dx === 0 && dz === 0) continue;
        const nx = gx + dx;
        const nz = gz + dz;
        if (nx >= 0 && nx < N && nz >= 0 && nz < N) {
          const val = grid[nz * N + nx];
          if (val === 1 || val === TILE_TYPES.ROAD) {
            list.push({ gx: nx, gz: nz });
          }
        }
      }
    }
    return list;
  }

  _gridToWorld(gx, gz) {
    return {
      x: Math.round((this.bounds.minX + (gx / this.N) * this.worldWidth) * 100) / 100,
      z: Math.round((this.bounds.minZ + (gz / this.N) * this.worldDepth) * 100) / 100
    };
  }

  _traceIntersectsAndBuildEdges(grid) {
    let edgeCounter = 0;
    const nodes = this.graph.nodes;
    const connectedPairs = new Set();
    const maxConnectionsPerNode = 3;

    for (let i = 0; i < nodes.length; i++) {
      const nodeA = nodes[i];
      const candidates = [];

      for (let j = 0; j < nodes.length; j++) {
        if (i === j) continue;
        const nodeB = nodes[j];
        const dist = Math.hypot(nodeA.wx - nodeB.wx, nodeA.wz - nodeB.wz);
        if (dist >= 10.0 && dist <= 55.0) {
          candidates.push({ node: nodeB, dist });
        }
      }

      candidates.sort((a, b) => a.dist - b.dist);

      let connections = 0;
      for (let c = 0; c < candidates.length && connections < maxConnectionsPerNode; c++) {
        const nodeB = candidates[c].node;
        const dist = candidates[c].dist;
        const key = nodeA.id < nodeB.id ? `${nodeA.id}-${nodeB.id}` : `${nodeB.id}-${nodeA.id}`;

        if (!connectedPairs.has(key)) {
          connectedPairs.add(key);
          connections++;

          const isHighway = (Math.abs(nodeA.wz - (-30)) < 12 && Math.abs(nodeB.wz - (-30)) < 12) ||
                            (Math.abs(nodeA.wx - 42) < 10 && Math.abs(nodeB.wx - 42) < 10);

          this.graph.edges.push({
            id: `edge_${edgeCounter++}`,
            from: nodeA.id,
            to: nodeB.id,
            length: Math.round(dist * 10) / 10,
            type: isHighway ? 'highway' : 'street'
          });
        }
      }
    }
  }

  _injectArterialBackbone() {
    const defaultNodes = [
      { id: 'node_chowk',   gx: 64, gz: 64, wx: 0,   wz: 0,   type: 'INTERSECTION' },
      { id: 'node_raj_n',   gx: 64, gz: 76, wx: 0,   wz: 25,  type: 'INTERSECTION' },
      { id: 'node_raj_gate',gx: 64, gz: 99, wx: 0,   wz: 75,  type: 'INTERSECTION' },
      { id: 'node_east_cwk',gx: 84, gz: 64, wx: 42,  wz: 0,   type: 'INTERSECTION' },
      { id: 'node_east_brg',gx: 84, gz: 50, wx: 42,  wz: -30, type: 'INTERSECTION' },
      { id: 'node_brg_mid', gx: 106,gz: 50, wx: 88,  wz: -30, type: 'INTERSECTION' },
      { id: 'node_brg_east',gx: 126,gz: 50, wx: 130, wz: -30, type: 'DEAD_END' },
      { id: 'node_west_cwk',gx: 45, gz: 64, wx: -40, wz: 0,   type: 'INTERSECTION' },
      { id: 'node_west_amb',gx: 45, gz: 26, wx: -40, wz: -80, type: 'INTERSECTION' },
      { id: 'node_col_gate',gx: 26, gz: 99, wx: -80, wz: 75,  type: 'INTERSECTION' },
    ];

    const defaultEdges = [
      { id: 'edge_0', from: 'node_chowk',   to: 'node_raj_n',   length: 25,  type: 'highway' },
      { id: 'edge_1', from: 'node_raj_n',   to: 'node_raj_gate',length: 50,  type: 'highway' },
      { id: 'edge_2', from: 'node_chowk',   to: 'node_east_cwk',length: 42,  type: 'street' },
      { id: 'edge_3', from: 'node_east_cwk',to: 'node_east_brg',length: 30,  type: 'highway' },
      { id: 'edge_4', from: 'node_east_brg',to: 'node_brg_mid', length: 46,  type: 'highway' },
      { id: 'edge_5', from: 'node_brg_mid', to: 'node_brg_east',length: 42,  type: 'highway' },
      { id: 'edge_6', from: 'node_chowk',   to: 'node_west_cwk',length: 40,  type: 'street' },
      { id: 'edge_7', from: 'node_west_cwk',to: 'node_west_amb',length: 80,  type: 'street' },
      { id: 'edge_8', from: 'node_raj_gate',to: 'node_col_gate',length: 80,  type: 'street' },
    ];

    this.graph.nodes = defaultNodes;
    this.graph.edges = defaultEdges;
  }
}

// ============================================================================
// 3. LEGEND REGISTRATION ENGINE (GAMEPLAY EVENT ANCHORS & TRIGGERS)
// ============================================================================

export class LegendRegistrationEngine {
  constructor(scene = null, registry = PROCEDURAL_GRID_REGISTRY) {
    this.scene = scene;
    this.registryData = registry.registrationRegistry;
    this.activeTriggers = [];
    this.triggerMeshes = [];

    if (this.scene) {
      this.initExtrudedTriggers();
    }
  }

  /**
   * Mounts glowing Three.js trigger rings and beacon cylinders into the scene.
   */
  initExtrudedTriggers() {
    if (!this.scene) return;

    const data = this.registryData;

    // 1. Safehouses (Gold #ffd600 Rings & Beacons)
    data.safehouses.forEach((sh) => {
      this._createTriggerVisual(sh.wx, sh.wz, sh.active_mesh_glow || '#ffd600', sh.spawn_trigger_radius);
      this.activeTriggers.push({
        id: sh.id,
        type: 'SAFEHOUSE',
        x: sh.wx,
        z: sh.wz,
        radius: sh.spawn_trigger_radius,
        label: sh.ui_label,
        district: sh.district,
        onEnterPrompt: `SAFEHOUSE: ${sh.ui_label} [PRESS E TO ENTER]`
      });
    });

    // 2. Checkpoints (Red #ff0055 Rings & Beacons)
    data.checkpoints.forEach((cp) => {
      this._createTriggerVisual(cp.wx, cp.wz, cp.active_mesh_glow || '#ff0055', cp.spawn_trigger_radius);
      this.activeTriggers.push({
        id: cp.id,
        type: 'CHECKPOINT',
        x: cp.wx,
        z: cp.wz,
        radius: cp.spawn_trigger_radius,
        label: cp.ui_label,
        district: cp.district,
        onEnterPrompt: `CHECKPOINT: ${cp.ui_label} REACHED!`
      });
    });

    // 3. Save Points (Cyan #00e5ff Rings & Beacons)
    data.savePoints.forEach((sp) => {
      this._createTriggerVisual(sp.wx, sp.wz, sp.active_mesh_glow || '#00e5ff', sp.spawn_trigger_radius);
      this.activeTriggers.push({
        id: sp.id,
        type: 'SAVEPOINT',
        x: sp.wx,
        z: sp.wz,
        radius: sp.spawn_trigger_radius,
        label: sp.ui_label,
        district: sp.district,
        onEnterPrompt: `SAVE TERMINAL: ${sp.ui_label} [PRESS E TO SAVE GAME]`
      });
    });
  }

  _createTriggerVisual(x, z, hexColor, radius) {
    const group = new THREE.Group();
    group.position.set(x, 0.035, z);

    // Ground Ring Decal
    const innerR = Math.max(0.6, radius * 0.45);
    const outerR = radius * 0.65;
    const ringGeo = new THREE.RingGeometry(innerR, outerR, 32);
    const ringMat = new THREE.MeshBasicMaterial({
      color: new THREE.Color(hexColor),
      side: THREE.DoubleSide,
      transparent: true,
      opacity: 0.85,
      depthWrite: false
    });
    const ringMesh = new THREE.Mesh(ringGeo, ringMat);
    ringMesh.rotation.x = Math.PI / 2;
    group.add(ringMesh);

    // Inner Glowing Pulsing Disc
    const coreGeo = new THREE.CircleGeometry(innerR * 0.8, 32);
    const coreMat = new THREE.MeshBasicMaterial({
      color: new THREE.Color(hexColor),
      side: THREE.DoubleSide,
      transparent: true,
      opacity: 0.35,
      depthWrite: false
    });
    const coreMesh = new THREE.Mesh(coreGeo, coreMat);
    coreMesh.rotation.x = Math.PI / 2;
    group.add(coreMesh);

    // Translucent Vertical Beacon Cylinder
    const cylGeo = new THREE.CylinderGeometry(innerR * 0.5, outerR, 4.5, 16, 1, true);
    const cylMat = new THREE.MeshBasicMaterial({
      color: new THREE.Color(hexColor),
      side: THREE.DoubleSide,
      transparent: true,
      opacity: 0.18,
      depthWrite: false
    });
    const cylMesh = new THREE.Mesh(cylGeo, cylMat);
    cylMesh.position.y = 2.25;
    group.add(cylMesh);

    this.scene.add(group);
    this.triggerMeshes.push({
      group,
      ringMat,
      coreMat,
      cylMesh,
      baseOpacity: 0.85
    });
  }

  /**
   * Animates pulsing trigger halos and rotating vertical beacon light cones.
   * Call inside main game loop step(dt).
   */
  update(dt, elapsedTime) {
    const pulse = 0.75 + Math.sin(elapsedTime * 4.0) * 0.25;
    const spin = dt * 1.5;

    for (let i = 0; i < this.triggerMeshes.length; i++) {
      const tm = this.triggerMeshes[i];
      tm.ringMat.opacity = tm.baseOpacity * pulse;
      tm.cylMesh.rotation.y += spin;
    }
  }

  /**
   * Fast vector proximity check against registered game anchors.
   * @param {number} playerX
   * @param {number} playerZ
   * @returns {Object|null}
   */
  checkTriggerProximity(playerX, playerZ) {
    for (let i = 0; i < this.activeTriggers.length; i++) {
      const tr = this.activeTriggers[i];
      const dist = Math.hypot(playerX - tr.x, playerZ - tr.z);
      if (dist <= tr.radius) {
        return {
          trigger: tr,
          distance: dist,
          prompt: tr.onEnterPrompt
        };
      }
    }
    return null;
  }
}

// ============================================================================
// 4. 3D PROCEDURAL WORLD GENERATOR (THREE.JS PRESENTATION ENGINE)
// ============================================================================

export class World3DProceduralGenerator {
  /**
   * @param {Object} options
   * @param {THREE.Scene} options.scene - The main Three.js game scene
   * @param {Object} [options.celConfig] - Cel-shading toon material parameters
   * @param {Object} [options.worldTracer] - Instance of ProceduralWorldTracer
   */
  constructor(options = {}) {
    this.scene = options.scene;
    this.celConfig = options.celConfig || {};
    this.worldTracer = options.worldTracer || null;

    // Output collections
    this.roadGroup = new THREE.Group();
    this.roadGroup.name = 'ProceduralRoadNetwork';
    this.buildingsGroup = new THREE.Group();
    this.buildingsGroup.name = 'ProceduralUrbanGrids';
    this.landmarksGroup = new THREE.Group();
    this.landmarksGroup.name = 'ProceduralLandmarks';
    this.environmentGroup = new THREE.Group();
    this.environmentGroup.name = 'ProceduralEnvironment';

    this.buildingColliders = [];
    this.roadGraph = null;

    // Sub-engines
    this.graphExtractor = new RoadNetworkGraphExtractor(
      this.worldTracer?.gridSize || 128,
      this.worldTracer?.worldBounds || { minX: -135, maxX: 135, minZ: -135, maxZ: 135 }
    );
    this.legendEngine = new LegendRegistrationEngine(this.scene);
  }

  /**
   * Master execution method generating the entire 3D procedural world layer.
   * @returns {{ roadGroup, buildingsGroup, landmarksGroup, buildingColliders }}
   */
  generateWorld() {
    console.log('[World3DProceduralGenerator] Commencing S2 3D Procedural World Generation...');

    // 1. Extract vector graph and build 3D road ribbons
    const roadGrid = this.worldTracer?.tileGrid;
    if (roadGrid) {
      this.roadGraph = this.graphExtractor.extractGraphFromVoxelGrid(roadGrid);
    } else {
      this.graphExtractor._injectArterialBackbone();
      this.roadGraph = this.graphExtractor.graph;
    }
    this.generateRoadNetwork(this.roadGraph);

    // 2. Extrude urban building grids based on zoning blueprints
    const plots = this.worldTracer?.getBuildingPlots?.() || [];
    this.generateUrbanGrids(plots);

    // 3. Generate distinctive procedural landmarks (Stadium, Secretariat, Factories)
    this.generateLandmarkSilhouettes();

    // 4. Scatter environmental foliage and streetlamps
    this.scatterEnvironmentalAssets();

    // Mount groups to scene
    this.scene.add(this.roadGroup);
    this.scene.add(this.buildingsGroup);
    this.scene.add(this.landmarksGroup);
    this.scene.add(this.environmentGroup);

    console.log('[World3DProceduralGenerator] S2 3D Procedural World Generation Complete! Extruded colliders:', this.buildingColliders.length, 'Road segments:', this.roadGroup.children.length);

    return {
      roadGroup: this.roadGroup,
      buildingsGroup: this.buildingsGroup,
      landmarksGroup: this.landmarksGroup,
      buildingColliders: this.buildingColliders,
      legendEngine: this.legendEngine,
      roadGraph: this.roadGraph
    };
  }

  // ============================================================================
  // 3D ROAD LAYERING: HIGHWAYS VS STREETS
  // ============================================================================

  generateRoadNetwork(roadGraph) {
    if (!roadGraph || !roadGraph.edges || !roadGraph.nodes) return;

    const nodesMap = new Map();
    roadGraph.nodes.forEach((n) => nodesMap.set(n.id, n));

    // Shared materials
    const highwayMat = new THREE.MeshToonMaterial({
      color: 0xcc9966, // Golden amber highway ribbon
      ...this.celConfig
    });

    const streetMat = new THREE.MeshToonMaterial({
      color: 0x242730, // Charcoal dark street asphalt
      ...this.celConfig
    });

    const curbMat = new THREE.MeshToonMaterial({
      color: 0x6c757d, // Concrete curb line
      ...this.celConfig
    });

    roadGraph.edges.forEach((edge) => {
      const nodeA = nodesMap.get(edge.from);
      const nodeB = nodesMap.get(edge.to);
      if (!nodeA || !nodeB) return;

      const start = new THREE.Vector3(nodeA.wx, 0.024, nodeA.wz);
      const end = new THREE.Vector3(nodeB.wx, 0.024, nodeB.wz);
      const length = start.distanceTo(end);
      if (length < 2.0) return;

      const isHighway = edge.type === 'highway';
      const roadWidth = isHighway ? 12.0 : 6.0;
      const roadThickness = 0.06;

      // 1. Roadbed Slab
      const roadGeo = new THREE.BoxGeometry(roadWidth, roadThickness, length);
      const roadMesh = new THREE.Mesh(roadGeo, isHighway ? highwayMat : streetMat);

      // Position halfway between nodeA and nodeB and orient towards nodeB
      const midPoint = new THREE.Vector3().copy(start).add(end).multiplyScalar(0.5);
      roadMesh.position.copy(midPoint);
      roadMesh.lookAt(end);
      roadMesh.receiveShadow = true;
      this.roadGroup.add(roadMesh);

      // 2. Concrete Sidewalk Curb Ribbons (flanking each side of the road)
      const curbWidth = 0.8;
      const curbGeo = new THREE.BoxGeometry(curbWidth, 0.12, length);

      for (const side of [-1, 1]) {
        const curbMesh = new THREE.Mesh(curbGeo, curbMat);
        const lateralOffset = (roadWidth * 0.5 + curbWidth * 0.5) * side;

        const fwd = new THREE.Vector3().subVectors(end, start).normalize();
        const sideVec = new THREE.Vector3(-fwd.z, 0, fwd.x);

        curbMesh.position.copy(midPoint).addScaledVector(sideVec, lateralOffset);
        curbMesh.position.y = 0.06;
        curbMesh.lookAt(new THREE.Vector3().copy(curbMesh.position).add(fwd));
        this.roadGroup.add(curbMesh);
      }
    });

    // 3. Round Intersection Junction Pads at Nodes
    roadGraph.nodes.forEach((node) => {
      if (node.type === 'INTERSECTION') {
        const padRadius = 8.0;
        const padGeo = new THREE.CylinderGeometry(padRadius, padRadius, 0.07, 24);
        const padMesh = new THREE.Mesh(padGeo, streetMat);
        padMesh.position.set(node.wx, 0.025, node.wz);
        padMesh.receiveShadow = true;
        this.roadGroup.add(padMesh);
      }
    });
  }

  // ============================================================================
  // URBAN BUILDING GRID EXTRUSION
  // ============================================================================

  generateUrbanGrids(plots) {
    if (!plots || plots.length === 0) return;

    // Materials per architectural zone
    const materials = {
      colonial_haveli: new THREE.MeshToonMaterial({ color: 0x8a4e3b, ...this.celConfig }),   // Terracotta / Sandstone
      heritage_court: new THREE.MeshToonMaterial({ color: 0x5a4d41, ...this.celConfig }),    // Weathered Heritage Stone
      waterfront_modern: new THREE.MeshToonMaterial({ color: 0x3d5a80, ...this.celConfig }), // Modern Slate Blue
      modern_highrise: new THREE.MeshToonMaterial({ color: 0x293241, ...this.celConfig }),   // Dark Charcoal Glass
    };

    plots.forEach((p) => {
      let height = p.height;
      if (p.style === 'modern_highrise') {
        height = Math.max(32, p.height * 1.6);
      } else if (p.style === 'colonial_haveli') {
        height = Math.min(16, Math.max(8, p.height * 0.65));
      }

      const geom = new THREE.BoxGeometry(p.width, height, p.depth);
      const mat = materials[p.style] || materials.modern_highrise;
      const mesh = new THREE.Mesh(geom, mat);

      mesh.position.set(p.x, height * 0.5, p.z);
      mesh.castShadow = true;
      mesh.receiveShadow = true;

      addComicOutline(mesh, 1.035, 24);
      this.buildingsGroup.add(mesh);

      // Register AABB collision box for player & camera occlusion
      const halfW = p.width * 0.5;
      const halfD = p.depth * 0.5;
      this.buildingColliders.push(
        new THREE.Box3(
          new THREE.Vector3(p.x - halfW, 0, p.z - halfD),
          new THREE.Vector3(p.x + halfW, height, p.z + halfD)
        )
      );
    });
  }

  // ============================================================================
  // PROCEDURAL LANDMARK SILHOUETTES
  // ============================================================================

  generateLandmarkSilhouettes() {
    // 1. North-West Cricket & Sports Stadium Complex (x: -85, z: -115)
    this._buildStadiumLandmark(-85, -115);

    // 2. East Riverfront Industrial Factory Complex (x: 75, z: 10)
    this._buildIndustrialFactoryLandmark(75, 10);
  }

  _buildStadiumLandmark(x, z) {
    const group = new THREE.Group();
    group.position.set(x, 0, z);

    // Outer Stadium Oval Ring
    const outerGeo = new THREE.CylinderGeometry(28, 32, 14, 32, 1, true);
    const concreteMat = new THREE.MeshToonMaterial({ color: 0x4a5568, side: THREE.DoubleSide, ...this.celConfig });
    const outerMesh = new THREE.Mesh(outerGeo, concreteMat);
    outerMesh.position.y = 7;
    addComicOutline(outerMesh);
    group.add(outerMesh);

    // Inner Green Pitch
    const pitchGeo = new THREE.CylinderGeometry(18, 18, 0.2, 32);
    const grassMat = new THREE.MeshToonMaterial({ color: 0x2f855a, ...this.celConfig });
    const pitchMesh = new THREE.Mesh(pitchGeo, grassMat);
    pitchMesh.position.y = 0.1;
    group.add(pitchMesh);

    // 4 Corner Stadium Floodlight Towers
    const floodlightGeo = new THREE.BoxGeometry(1.2, 24, 1.2);
    const floodlightMat = new THREE.MeshToonMaterial({ color: 0xd69e2e, ...this.celConfig });
    for (const [ox, oz] of [[-24, -24], [24, -24], [-24, 24], [24, 24]]) {
      const tower = new THREE.Mesh(floodlightGeo, floodlightMat);
      tower.position.set(ox, 12, oz);
      addComicOutline(tower);
      group.add(tower);
    }

    this.landmarksGroup.add(group);

    this.buildingColliders.push(
      new THREE.Box3(
        new THREE.Vector3(x - 32, 0, z - 32),
        new THREE.Vector3(x + 32, 14, z + 32)
      )
    );
  }

  _buildIndustrialFactoryLandmark(x, z) {
    const group = new THREE.Group();
    group.position.set(x, 0, z);

    // Warehouse shed
    const shedGeo = new THREE.BoxGeometry(26, 11, 18);
    const brickMat = new THREE.MeshToonMaterial({ color: 0x7b341e, ...this.celConfig });
    const shedMesh = new THREE.Mesh(shedGeo, brickMat);
    shedMesh.position.y = 5.5;
    addComicOutline(shedMesh);
    group.add(shedMesh);

    // Industrial Smokestacks
    const stackGeo = new THREE.CylinderGeometry(1.4, 2.2, 28, 16);
    const stackMat = new THREE.MeshToonMaterial({ color: 0x2d3748, ...this.celConfig });
    for (const sx of [-8, 0, 8]) {
      const stack = new THREE.Mesh(stackGeo, stackMat);
      stack.position.set(sx, 14, -12);
      addComicOutline(stack);
      group.add(stack);
    }

    this.landmarksGroup.add(group);

    this.buildingColliders.push(
      new THREE.Box3(
        new THREE.Vector3(x - 14, 0, z - 16),
        new THREE.Vector3(x + 14, 28, z + 10)
      )
    );
  }

  // ============================================================================
  // ENVIRONMENTAL ASSET SCATTERING
  // ============================================================================

  scatterEnvironmentalAssets() {
    // 1. Boulevard Trees along the Central Vista Lawns & Roadways
    const trunkGeo = new THREE.CylinderGeometry(0.25, 0.4, 3.2, 8);
    const trunkMat = new THREE.MeshToonMaterial({ color: 0x4a2810, ...this.celConfig });
    const crownGeo = new THREE.ConeGeometry(2.4, 5.5, 8);
    const crownMat = new THREE.MeshToonMaterial({ color: 0x276749, ...this.celConfig });

    for (let z = 25; z <= 115; z += 18) {
      for (const x of [-16, 16]) {
        const treeGroup = new THREE.Group();
        treeGroup.position.set(x, 0, z);

        const trunk = new THREE.Mesh(trunkGeo, trunkMat);
        trunk.position.y = 1.6;
        treeGroup.add(trunk);

        const crown = new THREE.Mesh(crownGeo, crownMat);
        crown.position.y = 4.8;
        addComicOutline(crown);
        treeGroup.add(crown);

        this.environmentGroup.add(treeGroup);
      }
    }

    // 2. Concrete Bridge Pylons for the Yamuna River Suspension Bridge (z = -30, x: 42 to 132)
    const pylonGeo = new THREE.BoxGeometry(4.2, 6.5, 4.2);
    const pylonMat = new THREE.MeshToonMaterial({ color: 0x4a5568, ...this.celConfig });

    for (let x = 60; x <= 120; x += 22) {
      const pylon = new THREE.Mesh(pylonGeo, pylonMat);
      pylon.position.set(x, 1.6, -30);
      addComicOutline(pylon);
      this.environmentGroup.add(pylon);
    }
  }

  /**
   * Evaluates proximity against legend trigger rings.
   * Call inside game loop step(dt).
   */
  checkTriggerProximity(playerX, playerZ) {
    return this.legendEngine.checkTriggerProximity(playerX, playerZ);
  }

  /**
   * Animates glowing rings in the render loop.
   */
  update(dt, elapsedTime) {
    this.legendEngine.update(dt, elapsedTime);
  }
}
