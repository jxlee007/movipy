const fs = require('fs');
const path = 'web_play/src/world/world_system.js';
let content = fs.readFileSync(path, 'utf8');

// 1. Add import of WORLD_BOUNDS if missing
if (!content.includes('import { WORLD_BOUNDS }')) {
  content = content.replace(
    "import { ProceduralWorldTracer, TILE_TYPES, TILE_SURFACE_CONFIG } from './procedural_world_tracer.js';",
    "import { ProceduralWorldTracer, TILE_TYPES, TILE_SURFACE_CONFIG } from './procedural_world_tracer.js';\r\nimport { WORLD_BOUNDS } from '../ui/map_coords.js';"
  );
  console.log('Added WORLD_BOUNDS import in world_system.js');
}

// 2. Update constructor worldTracer options
const oldTracerCtor = `    this.worldTracer = new ProceduralWorldTracer({
      gridResolution: 128,
      worldBounds: { minX: -135, maxX: 135, minZ: -135, maxZ: 135 },
      imageSource: '/assets/images/gta_bharat_map.jpg'
    });`;

const newTracerCtor = `    this.worldTracer = new ProceduralWorldTracer({
      gridCols: 160,
      gridRows: 90,
      worldBounds: WORLD_BOUNDS,
      imageSource: '/assets/images/gta_bharat_map.jpg'
    });`;

if (content.includes(oldTracerCtor)) {
  content = content.replace(oldTracerCtor, newTracerCtor);
  console.log('Updated worldTracer constructor call in world_system.js');
}

// 3. Update _buildDioramaTabletopBase to use 1600m x 900m textured plane
const oldTabletop = `    // 1. Main Tabletop Diorama Base Slab: x in [-135, 135], z in [-135, 135]
    const slabGeo = new THREE.BoxGeometry(270, 2.0, 270);
    const slabMesh = new THREE.Mesh(slabGeo, stoneSlabMat);
    slabMesh.position.set(0, -1.0, 0);
    slabMesh.receiveShadow = true;
    addComicOutline(slabMesh);
    baseGroup.add(slabMesh);

    // 2. Stone Retaining Seawall Coping around Perimeter of Diorama Slab
    const wallNorth = new THREE.Mesh(new THREE.BoxGeometry(272, 1.2, 2.2), seawallMat);
    wallNorth.position.set(0, 0.4, -135);
    const wallSouth = wallNorth.clone();
    wallSouth.position.set(0, 0.4, 135);
    const wallWest = new THREE.Mesh(new THREE.BoxGeometry(2.2, 1.2, 272), seawallMat);
    wallWest.position.set(-135, 0.4, 0);
    const wallEast = wallWest.clone();
    wallEast.position.set(135, 0.4, 0);

    addComicOutline(wallNorth);
    addComicOutline(wallSouth);
    addComicOutline(wallWest);
    addComicOutline(wallEast);
    baseGroup.add(wallNorth, wallSouth, wallWest, wallEast);`;

const newTabletop = `    // 1. High-Resolution Textured 16:9 Ground Plane spanning WORLD_BOUNDS (1600m x 900m)
    const groundGeo = new THREE.PlaneGeometry(WORLD_BOUNDS.width, WORLD_BOUNDS.depth, 32, 18);
    groundGeo.rotateX(-Math.PI / 2);
    const textureLoader = new THREE.TextureLoader();
    const mapTexture = textureLoader.load('/assets/images/gta_bharat_map.jpg');
    if (THREE.sRGBEncoding) mapTexture.encoding = THREE.sRGBEncoding;
    mapTexture.wrapS = THREE.ClampToEdgeWrapping;
    mapTexture.wrapT = THREE.ClampToEdgeWrapping;

    const groundMat = new THREE.MeshToonMaterial({
      map: mapTexture,
      gradientMap: this.toonGradientMap,
    });
    const groundMesh = new THREE.Mesh(groundGeo, groundMat);
    groundMesh.position.set(0, 0.0, 0);
    groundMesh.receiveShadow = true;
    baseGroup.add(groundMesh);

    // 2. Perimeter Seawalls along 1600m x 900m Boundaries
    const wallN = new THREE.Mesh(new THREE.BoxGeometry(WORLD_BOUNDS.width + 8, 2.5, 4.0), seawallMat);
    wallN.position.set(0, 0.5, WORLD_BOUNDS.minZ);
    const wallS = wallN.clone();
    wallS.position.set(0, 0.5, WORLD_BOUNDS.maxZ);
    const wallW = new THREE.Mesh(new THREE.BoxGeometry(4.0, 2.5, WORLD_BOUNDS.depth + 8), seawallMat);
    wallW.position.set(WORLD_BOUNDS.minX, 0.5, 0);
    const wallE = wallW.clone();
    wallE.position.set(WORLD_BOUNDS.maxX, 0.5, 0);
    addComicOutline(wallN);
    addComicOutline(wallS);
    addComicOutline(wallW);
    addComicOutline(wallE);
    baseGroup.add(wallN, wallS, wallW, wallE);`;

if (content.includes(oldTabletop)) {
  content = content.replace(oldTabletop, newTabletop);
  console.log('Replaced 270x270 tabletop with 1600x900 textured ground plane');
}

// 4. Update isWaterAt method
const oldIsWater = `  isWaterAt(x, z) {
    // --- 0. GTA BHARAT PROCEDURAL TRACER QUERY WITHIN [-135, 135] ---
    if (this.worldTracer && this.worldTracer.isReady && Math.abs(x) <= 135.0 && Math.abs(z) <= 135.0) {
      // Yamuna Expressway suspension bridge deck (y = 3.22m, z ~ -30, x: 42..132) is NOT water!
      if (x >= 42.0 && x <= 132.0 && Math.abs(z - (-30.0)) <= 8.5) {
        return false;
      }
      return this.worldTracer.isWaterAt(x, z);
    }`;

const newIsWater = `  isWaterAt(x, z) {
    // --- 0. GTA BHARAT 1600m x 900m BOUNDS & BRIDGE EXCEPTION ---
    if (x < WORLD_BOUNDS.minX || x > WORLD_BOUNDS.maxX || z < WORLD_BOUNDS.minZ || z > WORLD_BOUNDS.maxZ) {
      return true;
    }
    // Bridge Deck Drivable Corridor exception over Yamuna River
    if (Math.abs(z - (-110.0)) <= 14.0 && x >= 320.0 && x <= 520.0) {
      return false;
    }
    if (this.worldTracer && this.worldTracer.isReady) {
      return this.worldTracer.isWaterAt(x, z);
    }`;

if (content.includes(oldIsWater)) {
  content = content.replace(oldIsWater, newIsWater);
  console.log('Updated isWaterAt in world_system.js');
}

fs.writeFileSync(path, content, 'utf8');
console.log('Successfully patched world_system.js');
