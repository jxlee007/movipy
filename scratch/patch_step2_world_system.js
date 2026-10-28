const fs = require('fs');
const path = 'web_play/src/world/world_system.js';
let content = fs.readFileSync(path, 'utf8');

// 1. Add import
const importTarget = "import { ProceduralWorldTracer, TILE_TYPES, TILE_SURFACE_CONFIG } from './procedural_world_tracer.js';";
const importReplacement = "import { ProceduralWorldTracer, TILE_TYPES, TILE_SURFACE_CONFIG } from './procedural_world_tracer.js';\r\nimport { World3DProceduralGenerator, LegendRegistrationEngine, PROCEDURAL_GRID_REGISTRY } from './procedural_world_generator.js';";

if (!content.includes('World3DProceduralGenerator')) {
  content = content.replace(importTarget, importReplacement);
  console.log('Added World3DProceduralGenerator import');
}

// 2. Add this.worldGenerator in constructor
const ctorTarget = "    this.worldTracer = new ProceduralWorldTracer({\r\n      gridResolution: 128,\r\n      worldBounds: { minX: -135, maxX: 135, minZ: -135, maxZ: 135 },\r\n      imageSource: '/assets/images/gta_bharat_map.jpg'\r\n    });";
const ctorReplacement = "    this.worldTracer = new ProceduralWorldTracer({\r\n      gridResolution: 128,\r\n      worldBounds: { minX: -135, maxX: 135, minZ: -135, maxZ: 135 },\r\n      imageSource: '/assets/images/gta_bharat_map.jpg'\r\n    });\r\n    // S2 3D Procedural World Presentation Engine\r\n    this.worldGenerator = new World3DProceduralGenerator({\r\n      scene: this.scene,\r\n      celConfig: {},\r\n      worldTracer: this.worldTracer\r\n    });";

if (!content.includes('this.worldGenerator =')) {
  content = content.replace(ctorTarget, ctorReplacement);
  console.log('Added this.worldGenerator in constructor');
}

// 3. Add generation call in _buildBharatDioramaWorld
const dioramaTarget = "    // 11. Traced Procedural City Buildings (from Blueprint Raster-to-Voxel Grid)\r\n    this._buildTracedProceduralBuildings();";
const dioramaReplacement = "    // 11. Traced Procedural City Buildings (from Blueprint Raster-to-Voxel Grid)\r\n    this._buildTracedProceduralBuildings();\r\n\r\n    // 12. S2 3D Procedural World Generation (Road Ribbons, Extruded Buildings, Legend Triggers & Landmarks)\r\n    if (this.worldGenerator) {\r\n      const procData = this.worldGenerator.generateWorld();\r\n      if (procData.buildingColliders) {\r\n        this.buildingColliders.push(...procData.buildingColliders);\r\n      }\r\n    }";

if (!content.includes('// 12. S2 3D Procedural World Generation')) {
  content = content.replace(dioramaTarget, dioramaReplacement);
  console.log('Added worldGenerator.generateWorld() call in _buildBharatDioramaWorld');
}

// 4. Add update call in world update
const updateTarget = "    this.elapsedTime += dt;";
const updateReplacement = "    this.elapsedTime += dt;\r\n    if (this.worldGenerator) {\r\n      this.worldGenerator.update(dt, this.elapsedTime);\r\n    }";

if (!content.includes('this.worldGenerator.update(')) {
  content = content.replace(updateTarget, updateReplacement);
  console.log('Added worldGenerator.update in update method');
}

// 5. Add checkLegendProximity helper
const helperTarget = "  getGroundFriction(x, z) {";
const helperAddition = `  checkLegendProximity(x, z) {
    if (this.worldGenerator) {
      return this.worldGenerator.checkTriggerProximity(x, z);
    }
    return null;
  }\r\n\r\n  getGroundFriction(x, z) {`;

if (!content.includes('checkLegendProximity(x, z) {')) {
  content = content.replace(helperTarget, helperAddition);
  console.log('Added checkLegendProximity helper');
}

fs.writeFileSync(path, content, 'utf8');
console.log('Step 2 world system patch applied.');
