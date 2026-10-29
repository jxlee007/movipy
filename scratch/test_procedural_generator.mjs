import {
  World3DProceduralGenerator,
  RoadNetworkGraphExtractor,
  LegendRegistrationEngine,
  PROCEDURAL_GRID_REGISTRY
} from '../web_play/src/world/procedural_world_generator.js';
import { ProceduralWorldTracer } from '../web_play/src/world/procedural_world_tracer.js';
import { WORLD_BOUNDS } from '../web_play/src/ui/map_coords.js';

async function runGeneratorTests() {
  console.log('=== STARTING STEP 2: 3D PROCEDURAL WORLD GENERATOR TEST SUITE (16:9) ===');

  // Test 1: Road Network Graph Extractor
  console.log('1. Testing RoadNetworkGraphExtractor...');
  const extractor = new RoadNetworkGraphExtractor(160, WORLD_BOUNDS);
  extractor._injectArterialBackbone();
  const graph = extractor.graph;

  console.log('Extracted Nodes count:', graph.nodes.length, 'Edges count:', graph.edges.length);
  if (graph.nodes.length < 5 || graph.edges.length < 5) {
    throw new Error('Graph extractor failed to produce minimum arterial backbone');
  }

  const hasChowkNode = graph.nodes.some(n => n.id === 'node_chowk' && n.wx === 0 && n.wz === 0);
  console.log('Central Chowk Node present:', hasChowkNode);
  if (!hasChowkNode) throw new Error('Central Chowk node missing from graph');

  // Test 2: Legend Registration Engine & Proximity Triggers (Scaled)
  console.log('2. Testing LegendRegistrationEngine with Scaled 16:9 POIs...');
  const mockScene = {
    add: () => {},
    remove: () => {}
  };
  const legendEngine = new LegendRegistrationEngine(mockScene, PROCEDURAL_GRID_REGISTRY);

  console.log('Registered Active Triggers count:', legendEngine.activeTriggers.length);
  if (legendEngine.activeTriggers.length < 8) {
    throw new Error('Expected at least 8 registered gameplay anchors');
  }

  // Test Chowk Proximity (0, 0)
  const chowkHit = legendEngine.checkTriggerProximity(0, 0);
  console.log('Proximity at (0, 0):', chowkHit ? chowkHit.trigger.label : 'None');
  if (!chowkHit || chowkHit.trigger.type !== 'CHECKPOINT') {
    throw new Error('Player at (0, 0) should trigger Central Chowk checkpoint');
  }

  // Test Scaled Antilia Safehouse Proximity (260, -120)
  const safehouseHit = legendEngine.checkTriggerProximity(260, -120);
  console.log('Proximity at (260, -120):', safehouseHit ? safehouseHit.trigger.label : 'None');
  if (!safehouseHit || safehouseHit.trigger.type !== 'SAFEHOUSE') {
    throw new Error('Player at (260, -120) should trigger Antilia safehouse');
  }

  // Test Scaled Taj Mahal Save Terminal Proximity (420, -220)
  const saveHit = legendEngine.checkTriggerProximity(420, -220);
  console.log('Proximity at (420, -220):', saveHit ? saveHit.trigger.label : 'None');
  if (!saveHit || (saveHit.trigger.type !== 'SAVE_POINT' && saveHit.trigger.type !== 'SAVEPOINT')) {
    throw new Error('Player at (420, -220) should trigger Taj Mahal save point');
  }

  // Test Out-of-Range Proximity (700, 400)
  const emptyHit = legendEngine.checkTriggerProximity(700, 400);
  console.log('Proximity at (700, 400):', emptyHit ? emptyHit.trigger.label : 'None (Correct)');
  if (emptyHit) {
    throw new Error('Should not trigger any POI at (700, 400)');
  }

  // Test 3: World3DProceduralGenerator instantiation
  console.log('3. Testing World3DProceduralGenerator instantiation and generation...');
  const tracer = new ProceduralWorldTracer({ gridCols: 160, gridRows: 90, worldBounds: WORLD_BOUNDS });
  const mockThreeScene = {
    add: () => {},
    remove: () => {}
  };
  const generator = new World3DProceduralGenerator({
    scene: mockThreeScene,
    celConfig: {},
    worldTracer: tracer,
    worldBounds: WORLD_BOUNDS
  });

  const worldData = generator.generateWorld();
  console.log('Total AABB Building Colliders:', worldData.buildingColliders.length);
  if (worldData.buildingColliders.length > 512) {
    throw new Error(`Building colliders ${worldData.buildingColliders.length} exceeds 512 cap!`);
  }

  // Test 4: Legend Trigger Update Animation Loop
  console.log('4. Testing Legend Trigger Animation Update loop...');
  generator.update(0.016, 1.25);
  console.log('Legend trigger animation tick succeeded without error');

  console.log('=== ALL STEP 2: 3D PROCEDURAL WORLD GENERATOR TESTS PASSED 100%! ===');
}

runGeneratorTests().catch((e) => {
  console.error('Test failed:', e);
  process.exit(1);
});
