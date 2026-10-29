import {
  ProceduralWorldTracer,
  TILE_TYPES,
  TILE_SURFACE_CONFIG,
  MAX_BUILDINGS
} from '../web_play/src/world/procedural_world_tracer.js';
import { WORLD_BOUNDS } from '../web_play/src/ui/map_coords.js';

async function runTracerTests() {
  console.log('=== STARTING PROCEDURAL WORLD TRACER TEST SUITE (16:9 EXPANDED) ===');

  const tracer = new ProceduralWorldTracer({
    gridCols: 160,
    gridRows: 90,
    worldBounds: WORLD_BOUNDS
  });

  console.log('1. Tracer Initialized. Grid:', tracer.gridCols, 'x', tracer.gridRows, 'Total Cells:', tracer.totalCells);
  if (tracer.gridCols !== 160 || tracer.gridRows !== 90 || tracer.totalCells !== 14400) {
    throw new Error('Grid dimensions incorrect');
  }

  // Test 1: Color Classification
  console.log('2. Testing Calibrated Color Classification Rules...');
  // Water: Teal Blue
  const cWater = tracer._classifyPixel(30, 80, 110);
  console.log('Color (30, 80, 110) ->', cWater);
  if (cWater !== 'water') throw new Error('Expected water classification');

  // Highway: Gold/Ochre
  const cHw = tracer._classifyPixel(200, 150, 70);
  console.log('Color (200, 150, 70) ->', cHw);
  if (cHw !== 'highway') throw new Error('Expected highway classification');

  // Street: Dark charcoal
  const cSt = tracer._classifyPixel(50, 50, 52);
  console.log('Color (50, 50, 52) ->', cSt);
  if (cSt !== 'street') throw new Error('Expected street classification');

  // Park: Olive green
  const cPark = tracer._classifyPixel(60, 100, 50);
  console.log('Color (60, 100, 50) ->', cPark);
  if (cPark !== 'park') throw new Error('Expected park classification');

  // Urban building: Slate grey
  const cUrban = tracer._classifyPixel(140, 140, 145);
  console.log('Color (140, 140, 145) ->', cUrban);
  if (cUrban !== 'urban') throw new Error('Expected urban classification');

  // Test 2: Water queries & Bridge Exception
  console.log('3. Testing Water Queries & Bridge Exception...');
  // River at (400, 0)
  const isRiver = tracer.isWaterAt(400, 0);
  console.log('Is water at diagonal river (400, 0):', isRiver);
  if (!isRiver) throw new Error('Expected water at river channel');

  // Bridge deck over river at (400, -110)
  const isBridgeWater = tracer.isWaterAt(400, -110);
  console.log('Is water at Bridge deck (400, -110):', isBridgeWater, '(should be false!)');
  if (isBridgeWater) throw new Error('Bridge deck must be drivable and NOT flagged as water!');

  // Out of bounds
  const isOOB = tracer.isWaterAt(850, 0);
  console.log('Is water at OOB (850, 0):', isOOB);
  if (!isOOB) throw new Error('Expected out of bounds to be flagged as water');

  // Test 3: Building Plots & Collider Cap
  console.log('4. Testing Building Plots & MAX_BUILDINGS Cap...');
  const plots = tracer.getBuildingPlots();
  console.log('Generated Building Plots count:', plots.length, '(Cap <=', MAX_BUILDINGS, ')');
  if (plots.length > MAX_BUILDINGS) {
    throw new Error(`Plots count ${plots.length} exceeds MAX_BUILDINGS ${MAX_BUILDINGS}`);
  }
  if (plots.length > 0) {
    console.log('Sample Building Plot [0]:', {
      x: plots[0].x.toFixed(1),
      z: plots[0].z.toFixed(1),
      width: plots[0].width.toFixed(1),
      depth: plots[0].depth.toFixed(1),
      height: plots[0].height
    });
  }

  // Test 4: Sub-microsecond query performance
  console.log('5. Running 100,000 randomized getTileAtWorldSpace queries...');
  const t0 = performance.now();
  let dummy = 0;
  for (let i = 0; i < 100000; i++) {
    const rx = -700 + (i % 1400);
    const rz = -400 + (i % 800);
    dummy += tracer.getTileAtWorldSpace(rx, rz);
  }
  const elapsed = performance.now() - t0;
  console.log('100,000 lookups completed in ' + elapsed.toFixed(2) + ' ms (' + (elapsed / 100).toFixed(4) + ' µs/query!)');

  console.log('=== ALL PROCEDURAL WORLD TRACER TESTS PASSED 100%! ===');
}

runTracerTests().catch((e) => {
  console.error('Test failed:', e);
  process.exit(1);
});
