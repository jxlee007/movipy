import {
  WORLD_BOUNDS,
  getWorldBounds,
  worldToUV,
  uvToWorld,
  worldToMapPixel,
  mapPixelToWorld,
  getMinimapUVWindow,
  ROAD_NODES,
  ROAD_EDGES,
  calculateGpsRoute,
  WorldMapCoordinates
} from '../web_play/src/ui/map_coords.js';

console.log('=== STARTING 16:9 MAP COORDS TEST SUITE ===');

// 1. Check WORLD_BOUNDS dimensions
console.log('1. Testing WORLD_BOUNDS...');
console.log('Bounds:', WORLD_BOUNDS.minX, WORLD_BOUNDS.maxX, WORLD_BOUNDS.minZ, WORLD_BOUNDS.maxZ);
console.log('Width:', WORLD_BOUNDS.width, 'Depth:', WORLD_BOUNDS.depth);
if (WORLD_BOUNDS.width !== 1600 || WORLD_BOUNDS.depth !== 900) {
  throw new Error(`Expected 1600x900, got ${WORLD_BOUNDS.width}x${WORLD_BOUNDS.depth}`);
}
const aspect = WORLD_BOUNDS.width / WORLD_BOUNDS.depth;
console.log('Aspect Ratio:', aspect, '(16/9 =', 16/9, ')');
if (Math.abs(aspect - 16/9) > 0.001) {
  throw new Error('Aspect ratio is not 16:9!');
}

// 2. Test UV projections
console.log('2. Testing UV Projections...');
const centerUV = worldToUV(0, 0);
console.log('World (0, 0) -> UV:', centerUV);
if (Math.abs(centerUV.u - 0.5) > 0.001 || Math.abs(centerUV.v - 0.5) > 0.001) {
  throw new Error('Center (0,0) does not map to UV (0.5, 0.5)');
}

const tlUV = worldToUV(-800, -450);
console.log('World (-800, -450) -> UV:', tlUV);
if (tlUV.u !== 0 || tlUV.v !== 0) {
  throw new Error('Top-Left does not map to (0, 0)');
}

const brUV = worldToUV(800, 450);
console.log('World (800, 450) -> UV:', brUV);
if (brUV.u !== 1 || brUV.v !== 1) {
  throw new Error('Bottom-Right does not map to (1, 1)');
}

// Round-trip test
const originalX = 260.5;
const originalZ = -120.25;
const uv = worldToUV(originalX, originalZ);
const roundTrip = uvToWorld(uv.u, uv.v);
console.log('Round-trip test:', { originalX, originalZ }, '->', roundTrip);
if (Math.abs(roundTrip.x - originalX) > 0.001 || Math.abs(roundTrip.z - originalZ) > 0.001) {
  throw new Error('UV round-trip mismatch!');
}

// 3. Test Pixel Projections
console.log('3. Testing Pixel Projections (1600x900 canvas)...');
const pix = worldToMapPixel(0, 0, 1600, 900);
console.log('World (0, 0) -> Pixel:', pix);
if (pix.x !== 800 || pix.y !== 450) {
  throw new Error('Center does not map to pixel (800, 450)');
}

const backWorld = mapPixelToWorld(800, 450, 1600, 900);
console.log('Pixel (800, 450) -> World:', backWorld);
if (Math.abs(backWorld.x) > 0.001 || Math.abs(backWorld.z) > 0.001) {
  throw new Error('Pixel to World mismatch!');
}

// 4. Test Minimap UV Window
console.log('4. Testing Minimap UV Window...');
const uvWin = getMinimapUVWindow(0, 0, 180.0);
console.log('Minimap UV Window at (0, 0) radius 180m:', uvWin);
if (Math.abs(uvWin.centerU - 0.5) > 0.001 || Math.abs(uvWin.centerV - 0.5) > 0.001) {
  throw new Error('Minimap center UV mismatch');
}

// 5. Test Scaled Road Network & GPS routing
console.log('5. Testing Scaled Road Network...');
console.log('Total Road Nodes:', ROAD_NODES.length);
console.log('Total Road Edges:', ROAD_EDGES.length);
const route = calculateGpsRoute(0, 0, 420, -220); // From Chowk to Taj Mahal
console.log('GPS Route from Chowk to Taj Mahal length:', route.length, 'points');
if (route.length < 3) {
  throw new Error('Failed to compute GPS route across scaled road network');
}

console.log('=== ALL 16:9 MAP COORDS TESTS PASSED 100%! ===');
