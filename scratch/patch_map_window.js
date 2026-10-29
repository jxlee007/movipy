const fs = require('fs');
const path = 'web_play/src/ui/map_window.js';
let content = fs.readFileSync(path, 'utf8');

// 1. Add WORLD_BOUNDS to import
content = content.replace(
  "import { WorldMapCoordinates, calculateGpsRoute, ROAD_NODES, ROAD_EDGES } from './map_coords.js';",
  "import { WorldMapCoordinates, calculateGpsRoute, ROAD_NODES, ROAD_EDGES, WORLD_BOUNDS } from './map_coords.js';"
);

// 2. Update fitToView
const oldFit = `  fitToView() {
    const W = window.innerWidth;
    const H = window.innerHeight;
    const minDim = Math.min(W, H);
    const targetSpan = 295; // Spans [-135, 135] plus diorama margin
    const targetScale = (minDim * 0.82) / targetSpan;
    const targetZoom = targetScale / this.coords.baseScale;
    this.coords.setZoom(targetZoom);
    this.coords.setPan(0, 0); // Center at world origin
  }`;

const newFit = `  fitToView() {
    const W = window.innerWidth;
    const H = window.innerHeight;
    const scaleX = (W * 0.88) / WORLD_BOUNDS.width;
    const scaleY = (H * 0.88) / WORLD_BOUNDS.depth;
    const targetScale = Math.min(scaleX, scaleY);
    const targetZoom = targetScale / this.coords.baseScale;
    this.coords.setZoom(targetZoom);
    this.coords.setPan(0, 0); // Center at world origin
  }`;

content = content.replace(oldFit, newFit);

// 3. Update _drawLandmasses bounds
content = content.replace(
  /const slabTL = this\.coords\.worldToCanvas\(-135, -135\);\r?\n\s*const slabBR = this\.coords\.worldToCanvas\(135, 135\);/g,
  "const slabTL = this.coords.worldToCanvas(WORLD_BOUNDS.minX, WORLD_BOUNDS.minZ);\r\n    const slabBR = this.coords.worldToCanvas(WORLD_BOUNDS.maxX, WORLD_BOUNDS.maxZ);"
);

// 4. Disable solid red blocks in _drawCityBlocks
const oldCityBlocks = `  _drawCityBlocks(ctx) {
    ctx.save();
    ctx.fillStyle = '#d82236'; // Grand Theft Argon Vibrant Crimson Coral Blocks!
    ctx.strokeStyle = '#05080c';
    ctx.lineWidth = 1.5;

    for (let i = 0; i < DEFAULT_CITY_BLOCKS.length; i++) {
      const b = DEFAULT_CITY_BLOCKS[i];
      const tl = this.coords.worldToCanvas(b.x - b.w * 0.5, b.z - b.d * 0.5);
      const br = this.coords.worldToCanvas(b.x + b.w * 0.5, b.z + b.d * 0.5);
      const w = br.x - tl.x;
      const h = br.y - tl.y;

      if (w > 2 && h > 2) {
        ctx.fillRect(tl.x, tl.y, w, h);
        ctx.strokeRect(tl.x, tl.y, w, h);
      }
    }
    ctx.restore();
  }`;

const newCityBlocks = `  _drawCityBlocks(ctx) {
    // Disabled legacy DEFAULT_CITY_BLOCKS red rectangles so the true blueprint map remains clean and pristine
    return;
  }`;

content = content.replace(oldCityBlocks, newCityBlocks);

// 5. Remove Pass 2 white vertical line at x = 0
const oldPass2 = `    // 2. Pass 2: Class 1 Rajpath Ceremonial Boulevard (Ivory / White)
    ctx.strokeStyle = '#e2e8f0';
    ctx.lineWidth = baseWidth * 1.35;
    const p1Cv = this.coords.worldToCanvas(0, -125);
    const p2Cv = this.coords.worldToCanvas(0, 125);
    ctx.beginPath();
    ctx.moveTo(p1Cv.x, p1Cv.y);
    ctx.lineTo(p2Cv.x, p2Cv.y);
    ctx.stroke();`;

const newPass2 = `    // 2. Pass 2: Class 1 Rajpath Ceremonial Boulevard (subtle accent)
    // Legacy hardcoded vertical white line removed to preserve high-contrast blueprint roadway tracing`;

content = content.replace(oldPass2, newPass2);

fs.writeFileSync(path, content, 'utf8');
console.log('Successfully patched map_window.js');
