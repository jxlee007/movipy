const fs = require('fs');
const path = 'web_play/src/world/world_system.js';
let content = fs.readFileSync(path, 'utf8');

// 1. Replace worldTracer constructor options
content = content.replace(
  /this\.worldTracer = new ProceduralWorldTracer\(\{\r?\n\s*gridResolution: 128,\r?\n\s*worldBounds: \{ minX: -135, maxX: 135, minZ: -135, maxZ: 135 \},\r?\n\s*imageSource: '\/assets\/images\/gta_bharat_map\.jpg'\r?\n\s*\}\);/,
  `this.worldTracer = new ProceduralWorldTracer({
      gridCols: 160,
      gridRows: 90,
      worldBounds: WORLD_BOUNDS,
      imageSource: '/assets/images/gta_bharat_map.jpg'
    });`
);

// 2. Replace isWaterAt body
content = content.replace(
  /\/\/ --- 0\. GTA BHARAT PROCEDURAL TRACER QUERY WITHIN \[-135, 135\] ---\r?\n\s*if \(this\.worldTracer && this\.worldTracer\.isReady && Math\.abs\(x\) <= 135\.0 && Math\.abs\(z\) <= 135\.0\) \{\r?\n\s*\/\/ Yamuna Expressway suspension bridge deck \(y = 3\.22m, z ~ -30, x: 42\.\.132\) is NOT water!\r?\n\s*if \(x >= 42\.0 && x <= 132\.0 && Math\.abs\(z - \(-30\.0\)\) <= 8\.5\) \{\r?\n\s*return false;\r?\n\s*\}\r?\n\s*return this\.worldTracer\.isWaterAt\(x, z\);\r?\n\s*\}/,
  `// --- 0. GTA BHARAT 1600m x 900m BOUNDS & BRIDGE EXCEPTION ---
    if (x < WORLD_BOUNDS.minX || x > WORLD_BOUNDS.maxX || z < WORLD_BOUNDS.minZ || z > WORLD_BOUNDS.maxZ) {
      return true;
    }
    // Bridge Deck Drivable Corridor exception over Yamuna River
    if (Math.abs(z - (-110.0)) <= 14.0 && x >= 320.0 && x <= 520.0) {
      return false;
    }
    if (this.worldTracer && this.worldTracer.isReady) {
      return this.worldTracer.isWaterAt(x, z);
    }`
);

fs.writeFileSync(path, content, 'utf8');
console.log('Successfully updated worldTracer and isWaterAt in world_system.js');
