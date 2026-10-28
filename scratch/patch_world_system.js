const fs = require('fs');
const path = 'web_play/src/world/world_system.js';
let content = fs.readFileSync(path, 'utf8');

// 1. Add import
const importTarget = "import * as THREE from '../../assets/vendor/three.module.js';";
const importReplacement = "import * as THREE from '../../assets/vendor/three.module.js';\r\nimport { ProceduralWorldTracer, TILE_TYPES, TILE_SURFACE_CONFIG } from './procedural_world_tracer.js';";

if (!content.includes('ProceduralWorldTracer')) {
  content = content.replace(importTarget, importReplacement);
  console.log('Added ProceduralWorldTracer import');
}

// 2. Add this.worldTracer in constructor
const ctorTarget = "    this.proceduralCityGroup = new THREE.Group();";
const ctorReplacement = "    // Hybrid Voxel-to-Raster Level Generator\r\n    this.worldTracer = new ProceduralWorldTracer({\r\n      gridResolution: 128,\r\n      worldBounds: { minX: -135, maxX: 135, minZ: -135, maxZ: 135 },\r\n      imageSource: '/assets/images/gta_bharat_map.jpg'\r\n    });\r\n    this.proceduralCityGroup = new THREE.Group();";

if (!content.includes('this.worldTracer =')) {
  content = content.replace(ctorTarget, ctorReplacement);
  console.log('Added this.worldTracer to constructor');
}

// 3. Add call to _buildTracedProceduralBuildings in _buildBharatDioramaWorld
const dioramaTarget = "    // 10. Streetlights & Boulevard Trees\r\n    this._buildBharatStreetFurnitureAndTrees();";
const dioramaReplacement = "    // 10. Streetlights & Boulevard Trees\r\n    this._buildBharatStreetFurnitureAndTrees();\r\n\r\n    // 11. Traced Procedural City Buildings (from Blueprint Raster-to-Voxel Grid)\r\n    this._buildTracedProceduralBuildings();";

if (!content.includes('this._buildTracedProceduralBuildings()')) {
  content = content.replace(dioramaTarget, dioramaReplacement);
  console.log('Added _buildTracedProceduralBuildings call');
}

// 4. Add _buildTracedProceduralBuildings implementation
const methodTarget = "  _buildBharatStreetFurnitureAndTrees() {";
const methodAddition = `  _buildTracedProceduralBuildings() {
    if (!this.worldTracer) return;
    const plots = this.worldTracer.getBuildingPlots();
    if (!plots || plots.length === 0) return;

    console.log('[GTA Bharat] Extruding', plots.length, 'traced procedural 3D buildings from voxel grid...');
    const group = new THREE.Group();
    group.name = 'TracedProceduralBuildings';

    const mats = {
      colonial_haveli: this._createToonMaterial(0x8a4e3b),   // Terracotta / Sandstone
      heritage_court: this._createToonMaterial(0x5a4d41),    // Weathered Heritage Stone
      waterfront_modern: this._createToonMaterial(0x3d5a80), // Modern Slate Blue
      modern_highrise: this._createToonMaterial(0x293241),   // Dark Charcoal Modern
    };

    for (let i = 0; i < plots.length; i++) {
      const p = plots[i];
      const mat = mats[p.style] || mats.modern_highrise;
      const geom = new THREE.BoxGeometry(p.width, p.height, p.depth);
      const mesh = new THREE.Mesh(geom, mat);
      mesh.position.set(p.x, p.height * 0.5, p.z);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      addComicOutline(mesh);
      group.add(mesh);

      // Register AABB collision box for player & camera raycast occlusion
      const halfW = p.width * 0.5;
      const halfD = p.depth * 0.5;
      this.buildingColliders.push(
        new THREE.Box3(
          new THREE.Vector3(p.x - halfW, 0, p.z - halfD),
          new THREE.Vector3(p.x + halfW, p.height, p.z + halfD)
        )
      );
    }

    this.scene.add(group);
  }\r\n\r\n  _buildBharatStreetFurnitureAndTrees() {`;

if (!content.includes('_buildTracedProceduralBuildings() {')) {
  content = content.replace(methodTarget, methodAddition);
  console.log('Added _buildTracedProceduralBuildings method');
}

// 5. Update isWaterAt to check this.worldTracer within [-135, 135]
const waterTarget = "  isWaterAt(x, z) {\r\n    // --- 1. OUTER PROCEDURAL CHUNKS BEYOND [-180, 180] ---";
const waterReplacement = `  isWaterAt(x, z) {\r\n    // --- 0. GTA BHARAT PROCEDURAL TRACER QUERY WITHIN [-135, 135] ---
    if (this.worldTracer && this.worldTracer.isReady && Math.abs(x) <= 135.0 && Math.abs(z) <= 135.0) {
      // Yamuna Expressway suspension bridge deck (y = 3.22m, z ~ -30, x: 42..132) is NOT water!
      if (x >= 42.0 && x <= 132.0 && Math.abs(z - (-30.0)) <= 8.5) {
        return false;
      }
      return this.worldTracer.isWaterAt(x, z);
    }

    // --- 1. OUTER PROCEDURAL CHUNKS BEYOND [-180, 180] ---`;

if (!content.includes('// --- 0. GTA BHARAT PROCEDURAL TRACER QUERY WITHIN [-135, 135] ---')) {
  content = content.replace(waterTarget, waterReplacement);
  console.log('Updated isWaterAt with procedural tracer query');
}

// 6. Add getGroundFriction
const frictionTarget = "  getWaterHeight(x = 0, z = 0) {";
const frictionAddition = `  getGroundFriction(x, z) {
    if (this.worldTracer && this.worldTracer.isReady && Math.abs(x) <= 135.0 && Math.abs(z) <= 135.0) {
      return this.worldTracer.getGroundFriction(x, z);
    }
    return 1.0;
  }\r\n\r\n  getWaterHeight(x = 0, z = 0) {`;

if (!content.includes('getGroundFriction(x, z) {')) {
  content = content.replace(frictionTarget, frictionAddition);
  console.log('Added getGroundFriction method');
}

fs.writeFileSync(path, content, 'utf8');
console.log('World system patch applied successfully.');
