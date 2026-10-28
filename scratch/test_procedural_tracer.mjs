import {
  ProceduralWorldTracer,
  TILE_TYPES,
  TILE_SURFACE_CONFIG,
  LANDMARK_RESERVATIONS
} from '../web_play/src/world/procedural_world_tracer.js';

async function runTracerTests() {
  console.log('=== STARTING PROCEDURAL WORLD TRACER TEST SUITE ===');

  const tracer = new ProceduralWorldTracer({
    gridResolution: 128,
    worldBounds: { minX: -135, maxX: 135, minZ: -135, maxZ: 135 }
  });

  console.log('1. Tracer Initialized. Grid Resolution:', tracer.gridSize, 'Total Cells:', tracer.totalCells);
  if (tracer.gridSize !== 128 || tracer.totalCells !== 16384) {
    throw new Error('Grid dimensions incorrect');
  }

  // Test 1: Coordinate mapping
  console.log('2. Testing Coordinate Conversions (World <-> Grid)...');
  const gTL = tracer.worldToGrid(-135, -135);
  console.log('World (-135, -135) -> Grid:', gTL);
  if (gTL.gx !== 0 || gTL.gz !== 0) {
    throw new Error('World top-left should map to grid (0, 0)');
  }

  const gCenter = tracer.worldToGrid(0, 0);
  console.log('World (0, 0) -> Grid:', gCenter);
  if (gCenter.gx !== 64 || gCenter.gz !== 64) {
    throw new Error('World center (0, 0) should map to grid (64, 64)');
  }

  const gBR = tracer.worldToGrid(134.9, 134.9);
  console.log('World (134.9, 134.9) -> Grid:', gBR);
  if (gBR.gx !== 127 || gBR.gz !== 127) {
    throw new Error('World bottom-right should map to grid (127, 127)');
  }

  const wRoundtrip = tracer.gridToWorld(64, 64);
  console.log('Grid (64, 64) -> World:', wRoundtrip);
  if (Math.abs(wRoundtrip.x - 1.05) > 0.1 || Math.abs(wRoundtrip.z - 1.05) > 0.1) {
    throw new Error('Grid center roundtrip discrepancy');
  }

  // Test 2: Analytical Color Classifier
  console.log('3. Testing Color-to-Tile Classification Rules...');
  // River Blue (R: 35, G: 80, B: 110)
  const riverTile = tracer.classifyColor(35, 80, 110, 255);
  console.log('Color (35, 80, 110) -> Tile:', riverTile, '(expected TILE_RIVER:', TILE_TYPES.RIVER, ')');
  if (riverTile !== TILE_TYPES.RIVER) {
    throw new Error('River color did not classify as TILE_RIVER');
  }

  // Highway Golden Yellow (R: 215, G: 165, B: 60)
  const highwayTile = tracer.classifyColor(215, 165, 60, 255);
  console.log('Color (215, 165, 60) -> Tile:', highwayTile, '(expected TILE_ROAD:', TILE_TYPES.ROAD, ')');
  if (highwayTile !== TILE_TYPES.ROAD) {
    throw new Error('Highway yellow did not classify as TILE_ROAD');
  }

  // Dark Street Asphalt (R: 45, G: 48, B: 52)
  const streetTile = tracer.classifyColor(45, 48, 52, 255);
  console.log('Color (45, 48, 52) -> Tile:', streetTile, '(expected TILE_ROAD:', TILE_TYPES.ROAD, ')');
  if (streetTile !== TILE_TYPES.ROAD) {
    throw new Error('Street asphalt did not classify as TILE_ROAD');
  }

  // Park Green (R: 70, G: 110, B: 65)
  const grassTile = tracer.classifyColor(70, 110, 65, 255);
  console.log('Color (70, 110, 65) -> Tile:', grassTile, '(expected TILE_GRASSLAND:', TILE_TYPES.GRASSLAND, ')');
  if (grassTile !== TILE_TYPES.GRASSLAND) {
    throw new Error('Park green did not classify as TILE_GRASSLAND');
  }

  // Urban Slate Building (R: 120, G: 120, B: 125)
  const buildingTile = tracer.classifyColor(120, 120, 125, 255);
  console.log('Color (120, 120, 125) -> Tile:', buildingTile, '(expected TILE_BUILDING_ZONE:', TILE_TYPES.BUILDING_ZONE, ')');
  if (buildingTile !== TILE_TYPES.BUILDING_ZONE) {
    throw new Error('Urban block slate did not classify as TILE_BUILDING_ZONE');
  }

  // Test 3: Procedural Fallback Grid Generation
  console.log('4. Initializing Procedural Fallback Grid...');
  await tracer.loadAndTrace(null);
  if (!tracer.isReady) {
    throw new Error('Tracer not ready after fallback load');
  }

  // Yamuna River verification (x: 100, z: -30)
  const isYamunaWater = tracer.isWaterAt(100, -30);
  console.log('Is water at Yamuna River (100, -30):', isYamunaWater);
  if (!isYamunaWater) {
    throw new Error('Expected Yamuna River channel to be identified as water');
  }

  // Central Chowk (x: 0, z: 0)
  const chowkProps = tracer.getSurfacePropertiesAt(0, 0);
  console.log('Surface at Central Chowk (0, 0):', chowkProps.typeName, 'Friction:', chowkProps.friction);
  if (chowkProps.friction < 0.9) {
    throw new Error('Central Chowk should have high pavement friction');
  }

  // Test 4: Building Plot Extraction
  const plots = tracer.getBuildingPlots();
  console.log('5. Procedural Building Plots Extracted:', plots.length, 'plots');
  if (plots.length === 0) {
    throw new Error('Expected procedural building plots to be generated');
  }
  console.log('Sample plot [0]:', plots[0]);

  // Test 5: Sub-Microsecond Performance Benchmark
  console.log('6. Running 100,000 randomized getTileAtWorldSpace queries for performance...');
  const t0 = performance.now();
  let dummySum = 0;
  for (let i = 0; i < 100000; i++) {
    const rx = -135 + Math.random() * 270;
    const rz = -135 + Math.random() * 270;
    dummySum += tracer.getTileAtWorldSpace(rx, rz);
  }
  const elapsed = performance.now() - t0;
  console.log('100,000 lookups completed in', elapsed.toFixed(2), 'ms (', (elapsed / 100).toFixed(4), 'µs per query! Dummy sum:', dummySum, ')');
  if (elapsed > 100) {
    throw new Error('Lookup performance slower than expected (> 100ms)');
  }

  // Test 6: Debug Canvas Output
  console.log('7. Testing Debug Canvas Renderer...');
  const mockDebugCanvas = {
    getContext: () => ({
      clearRect: () => {},
      fillRect: () => {},
      strokeRect: () => {},
      beginPath: () => {},
      arc: () => {},
      stroke: () => {},
      fillStyle: '#000',
      strokeStyle: '#000',
      lineWidth: 1
    }),
    width: 0,
    height: 0
  };
  tracer.renderDebugCanvas(mockDebugCanvas, 2);
  console.log('Debug canvas rendered cleanly with dimensions:', mockDebugCanvas.width, 'x', mockDebugCanvas.height);

  console.log('=== ALL PROCEDURAL WORLD TRACER TESTS PASSED 100%! ===');
}

runTracerTests().catch(e => {
  console.error('TEST FAILED:', e);
  process.exit(1);
});
