
export const LANDMARK_RESERVATIONS = [
  { id: 'chowk',        x: 0,    z: 0,    radius: 40, label: 'Central Chowk' },
  { id: 'india_gate',   x: 0,    z: 210,  radius: 60, label: 'India Gate Plaza' },
  { id: 'taj_mahal',    x: 420,  z: -220, radius: 60, label: 'Taj Mahal Charbagh' },
  { id: 'amber_fort',   x: -480, z: -200, radius: 60, label: 'Amber Fort' },
  { id: 'antilia',      x: 260,  z: -120, radius: 40, label: 'Antilia Tower' },
  { id: 'river_bridge', x: 420,  z: -80,  radius: 50, label: 'Expressway Suspension Bridge' },
];
/**
 * Grand Theft Argon - Procedural World Tracer & Level Generator
 * 
 * Implements a Hybrid Voxel-to-Raster Pipeline & Procedural Image-to-Tile Tracing System.
 * 
 * Ingests the 16:9 widescreen blueprint (/assets/images/gta_bharat_map.jpg) across
 * the expanded WORLD_BOUNDS ([-800, 800] x [-450, 450] = 1600m x 900m).
 * 
 * Refinements:
 * 1. Building Collider Cap (MAX_BUILDINGS = 512): Horizontally merges contiguous urban
 *    cells into single block AABBs and caps total colliders <= 512 for wasmCameraBridge.
 * 2. Bridge Deck Drivable Corridor: Keeps the Yamuna Expressway Bridge over the river
 *    navigable and never flagged as water.
 * 3. Sub-microsecond physics telemetry queries getTileAtWorldSpace(x, z).
 */

import { WORLD_BOUNDS, uvToWorld, worldToUV } from '../ui/map_coords.js';

export const TILE_TYPES = {
  EMPTY: 0,
  ROAD: 1,             // Asphalt arterial highway & surface streets
  GRASSLAND: 2,        // Parks, gardens & lawns
  RIVER: 3,            // Water bodies (Yamuna river, reflecting canals)
  BUILDING_ZONE: 4,    // Urban building blocks & structural footprints
  SAND_TERRAIN: 5,     // Open terrain & desert sandstone base
  PLAZA_COURTYARD: 6,  // Paved courtyards (Central Vista, Amber Fort)
};

export const TILE_SURFACE_CONFIG = {
  [TILE_TYPES.ROAD]: {
    typeName: 'ROAD',
    friction: 1.0,
    isWater: false,
    isRoad: true,
    maxSpeedMultiplier: 1.0,
    soundMaterial: 'asphalt',
    debugColor: '#ffb732',
  },
  [TILE_TYPES.GRASSLAND]: {
    typeName: 'GRASSLAND',
    friction: 0.62,
    isWater: false,
    isRoad: false,
    maxSpeedMultiplier: 0.85,
    soundMaterial: 'grass',
    debugColor: '#43aa8b',
  },
  [TILE_TYPES.RIVER]: {
    typeName: 'RIVER',
    friction: 0.12,
    isWater: true,
    isRoad: false,
    maxSpeedMultiplier: 0.35,
    soundMaterial: 'water',
    debugColor: '#00b4d8',
  },
  [TILE_TYPES.BUILDING_ZONE]: {
    typeName: 'BUILDING_ZONE',
    friction: 0.95,
    isWater: false,
    isRoad: false,
    maxSpeedMultiplier: 0.90,
    soundMaterial: 'concrete',
    debugColor: '#e63946',
  },
  [TILE_TYPES.SAND_TERRAIN]: {
    typeName: 'SAND_TERRAIN',
    friction: 0.78,
    isWater: false,
    isRoad: false,
    maxSpeedMultiplier: 0.90,
    soundMaterial: 'sand',
    debugColor: '#e9c46a',
  },
  [TILE_TYPES.PLAZA_COURTYARD]: {
    typeName: 'PLAZA_COURTYARD',
    friction: 0.95,
    isWater: false,
    isRoad: false,
    maxSpeedMultiplier: 0.95,
    soundMaterial: 'concrete',
    debugColor: '#a8dadc',
  },
  [TILE_TYPES.EMPTY]: {
    typeName: 'EMPTY',
    friction: 0.80,
    isWater: false,
    isRoad: false,
    maxSpeedMultiplier: 0.80,
    soundMaterial: 'sand',
    debugColor: '#1d3557',
  },
};

export const MAX_BUILDINGS = 512;

export class ProceduralWorldTracer {
  /**
   * @param {Object} options
   * @param {Object} [options.worldBounds=WORLD_BOUNDS] - Physical bounds (1600m x 900m)
   * @param {number} [options.gridCols=160] - Number of columns (10m / cell)
   * @param {number} [options.gridRows=90] - Number of rows (10m / cell)
   * @param {string|HTMLImageElement} [options.imageSource] - Blueprint image source
   */
  constructor(options = {}) {
    this.worldBounds = options.worldBounds || WORLD_BOUNDS;
    this.gridCols = options.gridCols || 160;
    this.gridRows = options.gridRows || 90;
    this.gridSize = this.gridCols;
    this.totalCells = this.gridCols * this.gridRows;

    this.cellW = this.worldBounds.width / this.gridCols; // 10.0m
    this.cellD = this.worldBounds.depth / this.gridRows; // 10.0m

    // Contiguous Uint8Array typed array buffers (zero GC churn)
    this.tileGrid = new Uint8Array(this.totalCells);
    this.elevationGrid = new Uint8Array(this.totalCells);

    // Extracted procedural entities
    this.roadNetwork = { nodes: new Map(), edges: [] };
    this.zoningBlocks = [];
    this.waterPolygons = [];
    this.parkPolygons = [];
    this.isReady = false;

    // Offscreen Canvas for pixel sampling
    this._offscreenCanvas = null;
    this._offscreenCtx = null;

    if (options.imageSource) {
      this.loadAndTrace(options.imageSource);
    } else {
      this._initProceduralFallbackGrid();
    }
  }

  async loadAndTrace(src) {
    try {
      if (typeof window === 'undefined' || typeof document === 'undefined') {
        this._initProceduralFallbackGrid();
        return;
      }

      const img = await this._loadImage(src);
      const canvas = document.createElement('canvas');
      const width = (canvas.width = img.naturalWidth || img.width || 1024);
      const height = (canvas.height = img.naturalHeight || img.height || 571);

      const ctx = canvas.getContext('2d', { willReadFrequently: true });
      ctx.drawImage(img, 0, 0, width, height);
      const { data } = ctx.getImageData(0, 0, width, height);

      this.traceFromImageData(data, width, height);
    } catch (err) {
      console.warn('[ProceduralWorldTracer] Image load failed, using procedural fallback grid:', err);
      this._initProceduralFallbackGrid();
    }
  }

  _loadImage(src) {
    return new Promise((resolve, reject) => {
      if (src instanceof Image && src.complete && src.naturalWidth > 0) {
        return resolve(src);
      }
      const img = new Image();
      img.crossOrigin = 'anonymous';
      img.onload = () => resolve(img);
      img.onerror = (e) => reject(e);
      img.src = typeof src === 'string' ? src : '/assets/images/gta_bharat_map.jpg';
    });
  }

  _classifyPixel(r, g, b) {
    // Ignore dark vignette borders
    if (r < 28 && g < 28 && b < 28) return 'border';

    // 1. Water (Yamuna River & Canals - Teal Blue)
    if (b > r + 14 && g > r + 5 && b > 85) return 'water';

    // 2. Highway (Gold / Ochre arterial corridors)
    if (r > 165 && g > 115 && g < 185 && b > 55 && b < 125 && r - b > 55) {
      return 'highway';
    }

    // 3. Secondary Street (Dark charcoal / black street network lines)
    const luma = 0.299 * r + 0.587 * g + 0.114 * b;
    if (luma >= 28 && luma < 88 && Math.abs(r - g) < 20 && Math.abs(g - b) < 20) {
      return 'street';
    }

    // 4. Parks & Forests (Olive Green)
    if (g > r + 6 && g > b + 16 && g > 70 && r < 140) {
      return 'park';
    }

    // 5. Urban Building Parcel (Neutral Grey blocks inside street grids)
    if (luma >= 115 && luma <= 182 && Math.abs(r - g) <= 16 && Math.abs(g - b) <= 22) {
      return 'urban';
    }

    return 'sand';
  }

  traceFromImageData(rgba, width, height) {
    const cols = this.gridCols;
    const rows = this.gridRows;
    const cellW = this.cellW;
    const cellD = this.cellD;

    const nodes = new Map();
    const edges = [];
    const rawBlocks = [];
    const waterPolygons = [];
    const parkPolygons = [];

    const roadNodeGrid = new Array(rows * cols).fill(null);

    // Pass 1: Classify cells and record road nodes
    for (let gy = 0; gy < rows; gy++) {
      let urbanRunStart = -1;
      let urbanR = 0, urbanG = 0, urbanB = 0, urbanCount = 0;

      for (let gx = 0; gx < cols; gx++) {
        const px = Math.min(width - 1, Math.floor(((gx + 0.5) / cols) * width));
        const py = Math.min(height - 1, Math.floor(((gy + 0.5) / rows) * height));
        const idx = (py * width + px) * 4;

        const r = rgba[idx];
        const g = rgba[idx + 1];
        const b = rgba[idx + 2];
        const type = this._classifyPixel(r, g, b);

        const cellIndex = gy * cols + gx;
        const { x, z } = uvToWorld((gx + 0.5) / cols, (gy + 0.5) / rows, this.worldBounds);

        if (type === 'highway' || type === 'street') {
          this.tileGrid[cellIndex] = TILE_TYPES.ROAD;
          const id = `n_${gx}_${gy}`;
          const roadWidth = type === 'highway' ? 14.0 : 8.5;
          const node = { id, x, z, gx, gy, type, width: roadWidth };
          nodes.set(id, node);
          roadNodeGrid[cellIndex] = node;

          // Connect 8-way neighbors (captures diagonal avenues)
          const neighbors = [
            [gx - 1, gy],
            [gx, gy - 1],
            [gx - 1, gy - 1],
            [gx + 1, gy - 1]
          ];
          for (const [nx, ny] of neighbors) {
            if (nx >= 0 && nx < cols && ny >= 0 && ny < rows) {
              const neighborNode = roadNodeGrid[ny * cols + nx];
              if (neighborNode) {
                edges.push({
                  from: neighborNode.id,
                  to: id,
                  width: Math.max(neighborNode.width, roadWidth),
                  isHighway: type === 'highway' || neighborNode.type === 'highway'
                });
              }
            }
          }
        } else if (type === 'water') {
          this.tileGrid[cellIndex] = TILE_TYPES.RIVER;
          waterPolygons.push({
            minX: x - cellW * 0.5,
            maxX: x + cellW * 0.5,
            minZ: z - cellD * 0.5,
            maxZ: z + cellD * 0.5
          });
        } else if (type === 'park') {
          this.tileGrid[cellIndex] = TILE_TYPES.GRASSLAND;
          parkPolygons.push({
            minX: x - cellW * 0.5,
            maxX: x + cellW * 0.5,
            minZ: z - cellD * 0.5,
            maxZ: z + cellD * 0.5
          });
        } else if (type === 'urban') {
          this.tileGrid[cellIndex] = TILE_TYPES.BUILDING_ZONE;
          if (urbanRunStart === -1) {
            urbanRunStart = gx;
            urbanR = r; urbanG = g; urbanB = b; urbanCount = 1;
          } else {
            urbanR += r; urbanG += g; urbanB += b; urbanCount++;
          }
        } else {
          this.tileGrid[cellIndex] = TILE_TYPES.SAND_TERRAIN;
        }

        // If urban run ends or row ends, commit merged horizontal AABB block
        if (type !== 'urban' || gx === cols - 1) {
          if (urbanRunStart !== -1) {
            const runLength = gx - urbanRunStart + (type === 'urban' ? 1 : 0);
            const startPos = uvToWorld((urbanRunStart + 0.5) / cols, (gy + 0.5) / rows, this.worldBounds);
            const endPos = uvToWorld((urbanRunStart + runLength - 0.5) / cols, (gy + 0.5) / rows, this.worldBounds);

            const pad = 1.0;
            const seed = (urbanRunStart * 73856093) ^ (gy * 19349663);
            const heightVariation = 12 + (Math.abs(seed) % 32);

            const avgR = urbanR / urbanCount / 255;
            const avgG = urbanG / urbanCount / 255;
            const avgB = urbanB / urbanCount / 255;

            rawBlocks.push({
              minX: startPos.x - cellW * 0.5 + pad,
              maxX: endPos.x + cellW * 0.5 - pad,
              minZ: startPos.z - cellD * 0.5 + pad,
              maxZ: startPos.z + cellD * 0.5 - pad,
              height: heightVariation,
              wallColor: { r: avgR, g: avgG, b: avgB },
              roofColor: {
                r: Math.max(0.18, avgR * 0.8),
                g: Math.max(0.18, avgG * 0.8),
                b: Math.max(0.18, avgB * 0.8)
              },
              area: (endPos.x - startPos.x + cellW) * cellD
            });

            urbanRunStart = -1;
            urbanCount = 0;
          }
        }
      }
    }

    // Refinement 1: Building Collider Cap (MAX_BUILDINGS = 512)
    // Sort by area descending so the most significant urban blocks are retained
    rawBlocks.sort((a, b) => b.area - a.area);
    const cappedBlocks = rawBlocks.slice(0, MAX_BUILDINGS - 32); // Reserve 32 slots for landmarks

    this.roadNetwork = { nodes, edges };
    this.zoningBlocks = cappedBlocks;
    this.waterPolygons = waterPolygons;
    this.parkPolygons = parkPolygons;
    this.isReady = true;

    return {
      worldBounds: this.worldBounds,
      roadNetwork: this.roadNetwork,
      zoningBlocks: this.zoningBlocks,
      waterPolygons: this.waterPolygons,
      parkPolygons: this.parkPolygons,
    };
  }

  _initProceduralFallbackGrid() {
    const cols = this.gridCols;
    const rows = this.gridRows;
    this.tileGrid.fill(TILE_TYPES.SAND_TERRAIN);

    // Procedural diagonal Yamuna River corridor (x ≈ 400 + 0.35 * z, half-width 70m)
    for (let gy = 0; gy < rows; gy++) {
      for (let gx = 0; gx < cols; gx++) {
        const { x, z } = uvToWorld((gx + 0.5) / cols, (gy + 0.5) / rows, this.worldBounds);
        const riverCenterX = 400.0 + 0.35 * z;
        if (Math.abs(x - riverCenterX) < 70.0) {
          // Bridge deck exception
          if (Math.abs(z - (-110.0)) <= 14.0 && x >= 320.0 && x <= 520.0) {
            this.tileGrid[gy * cols + gx] = TILE_TYPES.ROAD;
          } else {
            this.tileGrid[gy * cols + gx] = TILE_TYPES.RIVER;
          }
        }
      }
    }

    // Central Vista roads
    for (let gy = 0; gy < rows; gy++) {
      const { z } = uvToWorld(0.5, (gy + 0.5) / rows, this.worldBounds);
      if (Math.abs(z) <= 350.0) {
        const gx = Math.floor(cols * 0.5);
        this.tileGrid[gy * cols + gx] = TILE_TYPES.ROAD;
      }
    }

    // Generate merged fallback blocks
    this.zoningBlocks = [];
    for (let i = 0; i < 280; i++) {
      const gx = 25 + (i % 30) * 4;
      const gy = 15 + Math.floor(i / 30) * 8;
      if (gx < cols - 4 && gy < rows - 4) {
        const { x, z } = uvToWorld((gx + 0.5) / cols, (gy + 0.5) / rows, this.worldBounds);
        this.zoningBlocks.push({
          minX: x - 12,
          maxX: x + 12,
          minZ: z - 8,
          maxZ: z + 8,
          height: 16 + (i % 24),
          wallColor: { r: 0.6, g: 0.6, b: 0.65 },
          roofColor: { r: 0.3, g: 0.3, b: 0.35 },
          area: 24 * 16
        });
      }
    }

    this.isReady = true;
  }

  isWaterAt(x, z) {
    // 1. Boundary clamp: outside playable 1600x900 world
    if (
      x < this.worldBounds.minX || x > this.worldBounds.maxX ||
      z < this.worldBounds.minZ || z > this.worldBounds.maxZ
    ) {
      return true;
    }

    // 2. Bridge Deck Drivable Corridor exception over Yamuna River
    if (Math.abs(z - (-110.0)) <= 14.0 && x >= 320.0 && x <= 520.0) {
      return false;
    }

    // 3. Fast grid lookup
    const { u, v } = worldToUV(x, z, this.worldBounds);
    const gx = Math.min(this.gridCols - 1, Math.max(0, Math.floor(u * this.gridCols)));
    const gy = Math.min(this.gridRows - 1, Math.max(0, Math.floor(v * this.gridRows)));
    const tile = this.tileGrid[gy * this.gridCols + gx];

    if (tile === TILE_TYPES.RIVER) return true;

    // 4. Mathematical fallback: diagonal river corridor
    return Math.abs(x - (400.0 + 0.35 * z)) < 70.0;
  }

  getTileAtWorldSpace(x, z) {
    if (
      x < this.worldBounds.minX || x > this.worldBounds.maxX ||
      z < this.worldBounds.minZ || z > this.worldBounds.maxZ
    ) {
      return TILE_TYPES.RIVER;
    }
    const { u, v } = worldToUV(x, z, this.worldBounds);
    const gx = Math.min(this.gridCols - 1, Math.max(0, Math.floor(u * this.gridCols)));
    const gy = Math.min(this.gridRows - 1, Math.max(0, Math.floor(v * this.gridRows)));
    return this.tileGrid[gy * this.gridCols + gx];
  }

  getSurfacePropertiesAt(x, z) {
    const tileType = this.getTileAtWorldSpace(x, z);
    return TILE_SURFACE_CONFIG[tileType] || TILE_SURFACE_CONFIG[TILE_TYPES.EMPTY];
  }
  getBuildingPlots() {
    return this.zoningBlocks.map((b, i) => {
      const width = Math.max(2.0, b.maxX - b.minX);
      const depth = Math.max(2.0, b.maxZ - b.minZ);
      const x = (b.minX + b.maxX) * 0.5;
      const z = (b.minZ + b.maxZ) * 0.5;
      const styles = ['colonial_haveli', 'heritage_court', 'waterfront_modern', 'modern_highrise'];
      const style = styles[i % styles.length];
      return {
        x,
        z,
        width,
        depth,
        height: b.height || 18,
        style,
        minX: b.minX,
        maxX: b.maxX,
        minZ: b.minZ,
        maxZ: b.maxZ
      };
    });
  }
}
