/**
 * Grand Theft Argon - Procedural World Tracer & Level Generator
 * 
 * Implements a Hybrid Voxel-to-Raster Pipeline & Procedural Image-to-Tile Tracing System.
 * 
 * Replaces static hardcoded terrain with an autonomous cellular grid (128x128 or 256x256)
 * parsed directly from the reference blueprint image (/assets/images/gta_bharat_map.jpg).
 * 
 * Core Capabilities:
 * 1. Offscreen Pixel Analysis: Hidden 2D canvas sampling via ctx.getImageData().
 * 2. Color-to-Tile Classification: Fast HSV/RGB classification into typed array (Uint8Array).
 * 3. Topological Road & Environment Connectivity: Contiguous road corridors, river channels, and parks.
 * 4. Procedural Building Plot Generation: Automated footprint detection for 3D extrusion.
 * 5. Telemetry & Physics Hooking: Sub-microsecond surface queries getTileAtWorldSpace(x, z).
 * 6. High-Performance Debug Canvas: Live visual 2D raster debug renderer.
 */

// ============================================================================
// 1. TILE TYPE ENUMERATION & SURFACE CONFIGURATION
// ============================================================================

export const TILE_TYPES = {
  EMPTY: 0,
  ROAD: 1,             // Asphalt highway & surface street network
  GRASSLAND: 2,        // Parks, gardens & lawns
  RIVER: 3,            // Water bodies (Yamuna river, reflecting basins)
  BUILDING_ZONE: 4,    // Urban building blocks & structural footprints
  SAND_TERRAIN: 5,     // Open terrain & desert sandstone base
  PLAZA_COURTYARD: 6,  // Paved courtyards (Central Vista, Amber Fort courtyard)
};

export const TILE_SURFACE_CONFIG = {
  [TILE_TYPES.ROAD]: {
    typeName: 'ROAD',
    friction: 1.0,
    isWater: false,
    isRoad: true,
    maxSpeedMultiplier: 1.0,
    soundMaterial: 'asphalt',
    debugColor: '#ffb732', // Golden Amber
  },
  [TILE_TYPES.GRASSLAND]: {
    typeName: 'GRASSLAND',
    friction: 0.62,
    isWater: false,
    isRoad: false,
    maxSpeedMultiplier: 0.85,
    soundMaterial: 'grass',
    debugColor: '#43aa8b', // Emerald Green
  },
  [TILE_TYPES.RIVER]: {
    typeName: 'RIVER',
    friction: 0.12,
    isWater: true,
    isRoad: false,
    maxSpeedMultiplier: 0.35,
    soundMaterial: 'water',
    debugColor: '#00b4d8', // Deep Cyan Water
  },
  [TILE_TYPES.BUILDING_ZONE]: {
    typeName: 'BUILDING_ZONE',
    friction: 0.95,
    isWater: false,
    isRoad: false,
    maxSpeedMultiplier: 0.90,
    soundMaterial: 'concrete',
    debugColor: '#e63946', // Brick Red
  },
  [TILE_TYPES.SAND_TERRAIN]: {
    typeName: 'SAND_TERRAIN',
    friction: 0.78,
    isWater: false,
    isRoad: false,
    maxSpeedMultiplier: 0.90,
    soundMaterial: 'sand',
    debugColor: '#e9c46a', // Sand Tan
  },
  [TILE_TYPES.PLAZA_COURTYARD]: {
    typeName: 'PLAZA_COURTYARD',
    friction: 0.95,
    isWater: false,
    isRoad: false,
    maxSpeedMultiplier: 0.95,
    soundMaterial: 'concrete',
    debugColor: '#a8dadc', // Light Sandstone
  },
  [TILE_TYPES.EMPTY]: {
    typeName: 'EMPTY',
    friction: 0.80,
    isWater: false,
    isRoad: false,
    maxSpeedMultiplier: 0.80,
    soundMaterial: 'sand',
    debugColor: '#1d3557', // Dark Slate
  },
};

// Key Landmark Exclusion Zones (to preserve handcrafted architecture)
export const LANDMARK_RESERVATIONS = [
  { id: 'chowk',        x: 0,    z: 0,   radius: 20, label: 'Central Chowk' },
  { id: 'india_gate',   x: 0,    z: 75,  radius: 32, label: 'India Gate Plaza' },
  { id: 'taj_mahal',    x: 75,   z: -85, radius: 34, label: 'Taj Mahal Charbagh' },
  { id: 'amber_fort',   x: -80,  z: -75, radius: 32, label: 'Amber Fort' },
  { id: 'antilia',      x: 42,   z: -45, radius: 22, label: 'Antilia Tower' },
  { id: 'river_bridge', x: 88,   z: -30, radius: 24, label: 'Expressway Suspension Bridge' },
];

export class ProceduralWorldTracer {
  /**
   * @param {Object} options
   * @param {number} [options.gridResolution=128] - Resolution of voxel cellular grid (128 or 256)
   * @param {Object} [options.worldBounds] - Physical world bounds { minX: -135, maxX: 135, minZ: -135, maxZ: 135 }
   * @param {string|HTMLImageElement} [options.imageSource] - Optional image URL or Image element
   */
  constructor(options = {}) {
    this.options = options;
    this.gridResolution = options.gridResolution || 128;
    this.gridSize = this.gridResolution;
    this.totalCells = this.gridSize * this.gridSize;

    // Physical World Bounds (GTA Bharat 270m x 270m)
    this.worldBounds = options.worldBounds || {
      minX: -135,
      maxX: 135,
      minZ: -135,
      maxZ: 135,
    };
    this.worldWidth = this.worldBounds.maxX - this.worldBounds.minX; // 270
    this.worldDepth = this.worldBounds.maxZ - this.worldBounds.minZ; // 270
    this.cellSizeX = this.worldWidth / this.gridSize;               // ~2.11m
    this.cellSizeZ = this.worldDepth / this.gridSize;               // ~2.11m

    // Contiguous Uint8Array typed array buffers (Cache-coherent & Zero GC churn)
    this.tileGrid = new Uint8Array(this.totalCells);
    this.elevationGrid = new Uint8Array(this.totalCells);
    this.roadDistanceGrid = new Uint8Array(this.totalCells); // Distance in cells to nearest road

    // Extracted procedural entities
    this.roadCorridors = [];
    this.buildingPlots = [];
    this.isReady = false;

    // Offscreen Canvas for pixel sampling
    this._offscreenCanvas = null;
    this._offscreenCtx = null;
    this._rawImageData = null;

    if (options.imageSource) {
      this.loadAndTrace(options.imageSource);
    }
  }

  // ============================================================================
  // 1. OFFSCREEN PIXEL SAMPLING & ASYNCHRONOUS BLUEPRINT LOADING
  // ============================================================================

  /**
   * Loads the map blueprint and traces the entire cellular grid.
   * @param {string|HTMLImageElement} source
   * @returns {Promise<boolean>}
   */
  async loadAndTrace(source) {
    if (typeof Image === 'undefined') {
      // In non-browser / headless test environment
      this._buildProceduralFallbackGrid();
      this.isReady = true;
      return true;
    }

    try {
      const img = await this._resolveImageElement(source);
      this._sampleImagePixels(img);
      this._classifyAllPixels();
      this._computeRoadDistanceField();
      this._extractBuildingPlots();
      this.isReady = true;
      return true;
    } catch (err) {
      console.warn('[ProceduralWorldTracer] Image loading failed, falling back to procedural grid:', err);
      this._buildProceduralFallbackGrid();
      this.isReady = true;
      return false;
    }
  }

  _resolveImageElement(source) {
    return new Promise((resolve, reject) => {
      if (source instanceof Image) {
        if (source.complete && source.naturalWidth > 0) {
          resolve(source);
        } else {
          source.addEventListener('load', () => resolve(source));
          source.addEventListener('error', (e) => reject(e));
        }
        return;
      }

      const img = new Image();
      img.src = typeof source === 'string' ? source : '/assets/images/gta_bharat_map.jpg';
      img.onload = () => resolve(img);
      img.onerror = (e) => reject(e);
    });
  }

  _sampleImagePixels(img) {
    const N = this.gridSize;
    if (!this._offscreenCanvas && typeof document !== 'undefined') {
      this._offscreenCanvas = document.createElement('canvas');
      this._offscreenCanvas.width = N;
      this._offscreenCanvas.height = N;
      this._offscreenCtx = this._offscreenCanvas.getContext('2d', { willReadFrequently: true });
    }

    if (this._offscreenCtx) {
      this._offscreenCtx.drawImage(img, 0, 0, N, N);
      this._rawImageData = this._offscreenCtx.getImageData(0, 0, N, N).data;
    }
  }

  // ============================================================================
  // 2. COLOR-TO-TILE CLASSIFICATION
  // ============================================================================

  /**
   * Scans all raw RGBA pixels from offscreen canvas and populates this.tileGrid.
   */
  _classifyAllPixels() {
    if (!this._rawImageData) {
      this._buildProceduralFallbackGrid();
      return;
    }

    const data = this._rawImageData;
    const N = this.gridSize;

    for (let gz = 0; gz < N; gz++) {
      for (let gx = 0; gx < N; gx++) {
        const pIdx = (gz * N + gx) * 4;
        const r = data[pIdx];
        const g = data[pIdx + 1];
        const b = data[pIdx + 2];
        const a = data[pIdx + 3];

        const tileType = this.classifyColor(r, g, b, a, gx, gz);
        this.tileGrid[gz * N + gx] = tileType;
      }
    }

    // Apply morphological smoothing pass to close narrow road gaps
    this._smoothRoadNetwork();
  }

  /**
   * Fast, analytical RGB/HSV classifier.
   * Maps pixel colors to TILE_TYPES with extreme fidelity to the GTA Bharat map blueprint.
   */
  classifyColor(r, g, b, a, gx = 0, gz = 0) {
    if (a < 120) return TILE_TYPES.EMPTY;

    // Calculate HSV metrics
    const max = Math.max(r, g, b);
    const min = Math.min(r, g, b);
    const chroma = max - min;
    const v = max;
    const s = max > 0 ? chroma / max : 0;

    let h = 0;
    if (chroma > 0) {
      if (max === r) {
        h = (((g - b) / chroma) % 6) * 60;
      } else if (max === g) {
        h = (((b - r) / chroma) + 2) * 60;
      } else {
        h = (((r - g) / chroma) + 4) * 60;
      }
      if (h < 0) h += 360;
    }

    // --- 1. WATER & RIVER (Yamuna Channel & Reflecting Basins) ---
    // Deep slate blue/teal water channel (eastern quadrant or plaza basins)
    const isWaterHue = (h >= 170 && h <= 235 && s >= 0.16 && v >= 40);
    const isWaterRgb = (b > r + 14 && b >= 55 && g > r);
    if (isWaterHue || isWaterRgb) {
      return TILE_TYPES.RIVER;
    }

    // --- 2. HIGHWAYS & PRIMARY ARTERIAL ROADS (Gold / Amber Yellow) ---
    // Golden road ribbons with dark borders
    const isHighwayYellow = (h >= 28 && h <= 58 && s >= 0.28 && v >= 115);
    const isGoldRgb = (r >= 155 && g >= 115 && b <= 125 && r > g && g > b + 25);
    if (isHighwayYellow || isGoldRgb) {
      return TILE_TYPES.ROAD;
    }

    // --- 3. SURFACE STREETS (Dark Charcoal / Asphalt) ---
    // Dark grey street lines & alley networks
    if (v < 85 && s < 0.26) {
      return TILE_TYPES.ROAD;
    }

    // --- 4. GRASSLANDS, PARKS & CHARBAGH GARDENS ---
    // Olive, forest green lawns & trees
    const isGreenHue = (h >= 62 && h <= 165 && s >= 0.14 && g >= 52);
    const isGreenRgb = (g > r + 8 && g > b + 6);
    if (isGreenHue || isGreenRgb) {
      return TILE_TYPES.GRASSLAND;
    }

    // --- 5. URBAN BUILDING BLOCKS & STRUCTURES ---
    // Medium slate grey / stone building footprints inside the grid
    if (v >= 85 && v <= 165 && s < 0.20 && chroma < 24) {
      return TILE_TYPES.BUILDING_ZONE;
    }

    // --- 6. PLAZAS, REFLECTING COURTYARDS & MONUMENT PAVEMENTS ---
    // Light sandstone / light cream paved areas (Central Vista / Amber courtyard)
    if (v >= 175 && s < 0.24 && r >= 165 && g >= 160) {
      return TILE_TYPES.PLAZA_COURTYARD;
    }

    // --- 7. OPEN GROUND / WARM SAND TERRAIN BASE ---
    // Warm tan / desert sand background
    if (h >= 24 && h <= 52 && s >= 0.14 && v >= 140) {
      return TILE_TYPES.SAND_TERRAIN;
    }

    // Default to Sand Terrain base
    return TILE_TYPES.SAND_TERRAIN;
  }

  _smoothRoadNetwork() {
    const N = this.gridSize;
    const tempGrid = new Uint8Array(this.tileGrid);

    // If an isolated non-road pixel is sandwiched between road tiles horizontally or vertically, connect it
    for (let gz = 1; gz < N - 1; gz++) {
      for (let gx = 1; gx < N - 1; gx++) {
        const idx = gz * N + gx;
        if (tempGrid[idx] !== TILE_TYPES.ROAD && tempGrid[idx] !== TILE_TYPES.RIVER) {
          const left = tempGrid[idx - 1] === TILE_TYPES.ROAD;
          const right = tempGrid[idx + 1] === TILE_TYPES.ROAD;
          const up = tempGrid[idx - N] === TILE_TYPES.ROAD;
          const down = tempGrid[idx + N] === TILE_TYPES.ROAD;

          if ((left && right) || (up && down)) {
            this.tileGrid[idx] = TILE_TYPES.ROAD;
          }
        }
      }
    }
  }

  // ============================================================================
  // 3. ROAD DISTANCE FIELD & BUILDING PLOT EXTRACTION
  // ============================================================================

  /**
   * Computes a Manhattan distance field from all road cells (capped at 16 cells).
   * Enables O(1) road adjacency queries for procedural building generation.
   */
  _computeRoadDistanceField() {
    const N = this.gridSize;
    this.roadDistanceGrid.fill(255);

    const queue = [];

    // Initialize with all road cells
    for (let gz = 0; gz < N; gz++) {
      for (let gx = 0; gx < N; gx++) {
        const idx = gz * N + gx;
        if (this.tileGrid[idx] === TILE_TYPES.ROAD) {
          this.roadDistanceGrid[idx] = 0;
          queue.push((gz << 16) | gx);
        }
      }
    }

    let head = 0;
    const neighbors = [
      [-1, 0], [1, 0], [0, -1], [0, 1]
    ];

    while (head < queue.length) {
      const packed = queue[head++];
      const gz = packed >> 16;
      const gx = packed & 0xFFFF;
      const currentDist = this.roadDistanceGrid[gz * N + gx];

      if (currentDist >= 8) continue; // Only propagate up to 8 cells (~16m)

      for (let i = 0; i < neighbors.length; i++) {
        const [dx, dz] = neighbors[i];
        const nx = gx + dx;
        const nz = gz + dz;

        if (nx >= 0 && nx < N && nz >= 0 && nz < N) {
          const nIdx = nz * N + nx;
          if (this.roadDistanceGrid[nIdx] > currentDist + 1) {
            this.roadDistanceGrid[nIdx] = currentDist + 1;
            queue.push((nz << 16) | nx);
          }
        }
      }
    }
  }

  /**
   * Extracts procedural 3D building generation plots:
   * Finds structural zones (TILE_BUILDING_ZONE or open terrain directly 1-3 cells from roads).
   */
  _extractBuildingPlots() {
    this.buildingPlots = [];
    const N = this.gridSize;
    const visited = new Uint8Array(this.totalCells);

    for (let gz = 2; gz < N - 2; gz++) {
      for (let gx = 2; gx < N - 2; gx++) {
        const idx = gz * N + gx;
        if (visited[idx]) continue;

        const tile = this.tileGrid[idx];
        const roadDist = this.roadDistanceGrid[idx];

        // Valid building candidate:
        // 1. Explicit BUILDING_ZONE, OR
        // 2. SAND_TERRAIN / GRASSLAND directly 1-2 cells from a road
        const isCandidate = (tile === TILE_TYPES.BUILDING_ZONE) ||
                            ((tile === TILE_TYPES.SAND_TERRAIN || tile === TILE_TYPES.GRASSLAND) && roadDist >= 1 && roadDist <= 2);

        if (!isCandidate) continue;

        const worldPos = this.gridToWorld(gx, gz);

        // Check if inside any landmark reservation zone
        if (this._isInsideLandmarkZone(worldPos.x, worldPos.z)) {
          continue;
        }

        // Check if too close to water
        if (this._isNearWater(gx, gz, 2)) {
          continue;
        }

        // Determine building dimensions based on cluster size
        const plotWidth = this.cellSizeX * (1.2 + ((gx * 7 + gz * 11) % 3) * 0.4);
        const plotDepth = this.cellSizeZ * (1.2 + ((gx * 13 + gz * 5) % 3) * 0.4);
        const plotHeight = 9.0 + ((gx * 17 + gz * 23) % 7) * 3.2; // 9m to 28m

        // Assign architectural style
        let style = 'modern_highrise';
        if (worldPos.x < -40 && worldPos.z < 0) {
          style = 'colonial_haveli'; // North-West / Fort Quarter
        } else if (worldPos.x < 0 && worldPos.z > 20) {
          style = 'heritage_court'; // South-West Heritage Quarter
        } else if (worldPos.x > 30) {
          style = 'waterfront_modern'; // East Riverfront Avenue
        }

        this.buildingPlots.push({
          gx,
          gz,
          x: worldPos.x,
          z: worldPos.z,
          width: Math.round(plotWidth * 10) / 10,
          depth: Math.round(plotDepth * 10) / 10,
          height: Math.round(plotHeight * 10) / 10,
          style,
        });

        // Mark local footprint as visited to prevent overlapping buildings
        for (let bz = Math.max(0, gz - 1); bz <= Math.min(N - 1, gz + 1); bz++) {
          for (let bx = Math.max(0, gx - 1); bx <= Math.min(N - 1, gx + 1); bx++) {
            visited[bz * N + bx] = 1;
          }
        }
      }
    }
  }

  _isInsideLandmarkZone(wx, wz) {
    for (let i = 0; i < LANDMARK_RESERVATIONS.length; i++) {
      const zone = LANDMARK_RESERVATIONS[i];
      const dx = wx - zone.x;
      const dz = wz - zone.z;
      if (dx * dx + dz * dz <= zone.radius * zone.radius) {
        return true;
      }
    }
    return false;
  }

  _isNearWater(gx, gz, searchDist = 2) {
    const N = this.gridSize;
    for (let dz = -searchDist; dz <= searchDist; dz++) {
      for (let dx = -searchDist; dx <= searchDist; dx++) {
        const nx = gx + dx;
        const nz = gz + dz;
        if (nx >= 0 && nx < N && nz >= 0 && nz < N) {
          if (this.tileGrid[nz * N + nx] === TILE_TYPES.RIVER) {
            return true;
          }
        }
      }
    }
    return false;
  }

  // ============================================================================
  // 4. COORDINATE PROJECTION: WORLD <-> GRID
  // ============================================================================

  /**
   * Converts world coordinates (wx, wz) to grid coordinates (gx, gz).
   * @param {number} wx - World X
   * @param {number} wz - World Z
   * @returns {{ gx: number, gz: number, index: number }}
   */
  worldToGrid(wx, wz) {
    const N = this.gridSize;
    const u = (wx - this.worldBounds.minX) / this.worldWidth;
    const v = (wz - this.worldBounds.minZ) / this.worldDepth;

    const gx = Math.max(0, Math.min(N - 1, Math.floor(u * N)));
    const gz = Math.max(0, Math.min(N - 1, Math.floor(v * N)));
    const index = gz * N + gx;

    return { gx, gz, index };
  }

  /**
   * Converts grid coordinates (gx, gz) to center world coordinates (wx, wz).
   * @param {number} gx - Grid cell X
   * @param {number} gz - Grid cell Z
   * @returns {{ x: number, z: number }}
   */
  gridToWorld(gx, gz) {
    const N = this.gridSize;
    const wx = this.worldBounds.minX + ((gx + 0.5) / N) * this.worldWidth;
    const wz = this.worldBounds.minZ + ((gz + 0.5) / N) * this.worldDepth;
    return { x: wx, z: wz };
  }

  // ============================================================================
  // 5. SUB-MICROSECOND TELEMETRY & SURFACE PHYSICS QUERIES
  // ============================================================================

  /**
   * Returns the tile type enum at the given world space coordinate.
   * @param {number} wx - World X
   * @param {number} wz - World Z
   * @returns {number} Tile type enum (TILE_TYPES.*)
   */
  getTileAtWorldSpace(wx, wz) {
    if (wx < this.worldBounds.minX || wx > this.worldBounds.maxX ||
        wz < this.worldBounds.minZ || wz > this.worldBounds.maxZ) {
      return TILE_TYPES.EMPTY;
    }

    const { index } = this.worldToGrid(wx, wz);
    return this.tileGrid[index];
  }

  /**
   * Returns the full physical surface properties at the given world coordinate.
   * @param {number} wx - World X
   * @param {number} wz - World Z
   * @returns {Object} Physical properties (friction, isWater, isRoad, soundMaterial, etc.)
   */
  getSurfacePropertiesAt(wx, wz) {
    const tile = this.getTileAtWorldSpace(wx, wz);
    return TILE_SURFACE_CONFIG[tile] || TILE_SURFACE_CONFIG[TILE_TYPES.EMPTY];
  }

  /**
   * Returns whether water is present at the given world coordinate.
   * @param {number} wx - World X
   * @param {number} wz - World Z
   * @returns {boolean}
   */
  isWaterAt(wx, wz) {
    return this.getTileAtWorldSpace(wx, wz) === TILE_TYPES.RIVER;
  }

  /**
   * Returns whether a paved road is present at the given world coordinate.
   * @param {number} wx - World X
   * @param {number} wz - World Z
   * @returns {boolean}
   */
  isRoadAt(wx, wz) {
    return this.getTileAtWorldSpace(wx, wz) === TILE_TYPES.ROAD;
  }

  /**
   * Returns surface ground friction (e.g. 1.0 on asphalt, 0.62 on grass, 0.12 on water).
   * @param {number} wx - World X
   * @param {number} wz - World Z
   * @returns {number}
   */
  getGroundFriction(wx, wz) {
    const props = this.getSurfacePropertiesAt(wx, wz);
    return props.friction;
  }

  /**
   * Returns the list of extracted building generation plots.
   * @returns {Array<Object>}
   */
  getBuildingPlots() {
    return this.buildingPlots;
  }

  // ============================================================================
  // 6. PROCEDURAL FALLBACK GRID (FOR HEADLESS / OFFLINE ENVIRONMENTS)
  // ============================================================================

  /**
   * Synthesizes an analytical grid when image decoding is not available.
   * Strictly aligns with the GTA Bharat layout:
   * - Central Chowk roundabout (0, 0)
   * - Rajpath Central Vista ceremonial axis (x: -18..18, z: 15..125)
   * - Yamuna river (x: 68..135, z: -135..20)
   * - Amber Fort courtyard (x: -125..-45, z: -125..-45)
   * - Taj Mahal charbagh (x: 48..64, z: -125..-45)
   */
  _buildProceduralFallbackGrid() {
    const N = this.gridSize;

    // Fill with default sand terrain
    this.tileGrid.fill(TILE_TYPES.SAND_TERRAIN);

    for (let gz = 0; gz < N; gz++) {
      for (let gx = 0; gx < N; gx++) {
        const { x, z } = this.gridToWorld(gx, gz);
        const idx = gz * N + gx;

        // 1. Yamuna River Channel (x: 68..135, z: -135..20)
        if (x >= 68 && x <= 135 && z >= -135 && z <= 20) {
          this.tileGrid[idx] = TILE_TYPES.RIVER;
          continue;
        }

        // 2. Central Vista Axis & Lawns
        if (x >= -18 && x <= 18 && z >= 15 && z <= 125) {
          // Central Rajpath Road
          if (Math.abs(x) <= 4.5) {
            this.tileGrid[idx] = TILE_TYPES.ROAD;
          } else if (Math.abs(x) >= 10 && Math.abs(x) <= 14) {
            this.tileGrid[idx] = TILE_TYPES.RIVER; // Reflecting canal
          } else {
            this.tileGrid[idx] = TILE_TYPES.GRASSLAND; // Formal lawns
          }
          continue;
        }

        // 3. Central Chowk Roundabout (x: -18..18, z: -18..18)
        const distFromChowk = Math.hypot(x, z);
        if (distFromChowk <= 18) {
          if (distFromChowk >= 12 && distFromChowk <= 18) {
            this.tileGrid[idx] = TILE_TYPES.ROAD;
          } else {
            this.tileGrid[idx] = TILE_TYPES.PLAZA_COURTYARD;
          }
          continue;
        }

        // 4. Primary Vertical Arteries
        // Central Axis (x = 0)
        if (Math.abs(x) <= 5.5 && (z < 15 || z > 125)) {
          this.tileGrid[idx] = TILE_TYPES.ROAD;
          continue;
        }

        // East Riverfront Avenue (x = 42)
        if (Math.abs(x - 42) <= 5.5) {
          this.tileGrid[idx] = TILE_TYPES.ROAD;
          continue;
        }

        // Inner West Corridor (x = -40)
        if (Math.abs(x - (-40)) <= 5.5) {
          this.tileGrid[idx] = TILE_TYPES.ROAD;
          continue;
        }

        // Outer West Corridor (x = -80)
        if (Math.abs(x - (-80)) <= 5.5) {
          this.tileGrid[idx] = TILE_TYPES.ROAD;
          continue;
        }

        // 5. Primary Horizontal Cross Arteries
        // North Cross (z = -120)
        if (Math.abs(z - (-120)) <= 5.5 && x >= -80 && x <= 75) {
          this.tileGrid[idx] = TILE_TYPES.ROAD;
          continue;
        }

        // River Expressway & Bridge (z = -30, x: -40 to 135)
        if (Math.abs(z - (-30)) <= 6.5 && x >= -40 && x <= 135) {
          this.tileGrid[idx] = TILE_TYPES.ROAD;
          continue;
        }

        // Victoria Promenade (z = 75, x: -115 to 45)
        if (Math.abs(z - 75) <= 5.5 && x >= -115 && x <= 45) {
          this.tileGrid[idx] = TILE_TYPES.ROAD;
          continue;
        }

        // 6. Parks & Heritage Quarters
        // Taj Mahal Charbagh (x: 48..64, z: -125..-45)
        if (x >= 48 && x <= 64 && z >= -125 && z <= -45) {
          this.tileGrid[idx] = TILE_TYPES.GRASSLAND;
          continue;
        }

        // Amber Fort Courtyard (x: -125..-45, z: -125..-45)
        if (x >= -125 && x <= -45 && z >= -125 && z <= -45) {
          this.tileGrid[idx] = TILE_TYPES.PLAZA_COURTYARD;
          continue;
        }

        // Colonial Quarter Building Zone (x: -120..-35, z: 20..120)
        if (x >= -120 && x <= -35 && z >= 20 && z <= 120) {
          this.tileGrid[idx] = TILE_TYPES.BUILDING_ZONE;
          continue;
        }
      }
    }

    this._computeRoadDistanceField();
    this._extractBuildingPlots();
  }

  // ============================================================================
  // 7. 2D RASTER DEBUG CANVAS RENDERER
  // ============================================================================

  /**
   * Renders the traced cellular grid onto an HTML5 Canvas for live inspection.
   * @param {HTMLCanvasElement} targetCanvas
   * @param {number} [scale=3] - Pixel scale per grid cell
   * @param {Object} [options] - Optional render flags (showBuildings, showRoads)
   */
  renderDebugCanvas(targetCanvas, scale = 3, options = {}) {
    if (!targetCanvas) return;
    const ctx = targetCanvas.getContext('2d');
    if (!ctx) return;

    const N = this.gridSize;
    targetCanvas.width = N * scale;
    targetCanvas.height = N * scale;

    ctx.clearRect(0, 0, targetCanvas.width, targetCanvas.height);

    // 1. Draw cellular tiles
    for (let gz = 0; gz < N; gz++) {
      for (let gx = 0; gx < N; gx++) {
        const tile = this.tileGrid[gz * N + gx];
        const cfg = TILE_SURFACE_CONFIG[tile] || TILE_SURFACE_CONFIG[TILE_TYPES.EMPTY];
        ctx.fillStyle = cfg.debugColor;
        ctx.fillRect(gx * scale, gz * scale, scale, scale);
      }
    }

    // 2. Draw extracted building plots as outlined boxes
    if (options.showBuildings !== false) {
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 1;
      for (let i = 0; i < this.buildingPlots.length; i++) {
        const p = this.buildingPlots[i];
        ctx.strokeRect(p.gx * scale, p.gz * scale, scale, scale);
      }
    }

    // 3. Draw key landmark reservations
    ctx.strokeStyle = '#ff00ff';
    ctx.lineWidth = 2;
    for (let i = 0; i < LANDMARK_RESERVATIONS.length; i++) {
      const z = LANDMARK_RESERVATIONS[i];
      const g = this.worldToGrid(z.x, z.z);
      const radCells = (z.radius / this.worldWidth) * N;
      ctx.beginPath();
      ctx.arc(g.gx * scale, g.gz * scale, radCells * scale, 0, Math.PI * 2);
      ctx.stroke();
    }
  }
}
