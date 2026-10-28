import {
  World3DProceduralGenerator,
  RoadNetworkGraphExtractor,
  LegendRegistrationEngine,
  PROCEDURAL_GRID_REGISTRY
} from '../web_play/src/world/procedural_world_generator.js';
import { ProceduralWorldTracer } from '../web_play/src/world/procedural_world_tracer.js';

async function runGeneratorTests() {
  console.log('=== STARTING STEP 2: 3D PROCEDURAL WORLD GENERATOR TEST SUITE ===');

  // Test 1: Road Network Graph Extractor
  console.log('1. Testing RoadNetworkGraphExtractor...');
  const extractor = new RoadNetworkGraphExtractor(128, { minX: -135, maxX: 135, minZ: -135, maxZ: 135 });
  extractor._injectArterialBackbone();
  const graph = extractor.graph;

  console.log('Extracted Nodes count:', graph.nodes.length, 'Edges count:', graph.edges.length);
  if (graph.nodes.length < 5 || graph.edges.length < 5) {
    throw new Error('Graph extractor failed to produce minimum arterial backbone');
  }

  const hasChowkNode = graph.nodes.some(n => n.id === 'node_chowk' && n.wx === 0 && n.wz === 0);
  console.log('Central Chowk Node present:', hasChowkNode);
  if (!hasChowkNode) throw new Error('Central Chowk node missing from graph');

  // Test 2: Legend Registration Engine & Proximity Triggers
  console.log('2. Testing LegendRegistrationEngine...');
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

  // Test Antilia Safehouse Proximity (42, -45)
  const safehouseHit = legendEngine.checkTriggerProximity(42, -45);
  console.log('Proximity at (42, -45):', safehouseHit ? safehouseHit.trigger.label : 'None');
  if (!safehouseHit || safehouseHit.trigger.type !== 'SAFEHOUSE') {
    throw new Error('Player at (42, -45) should trigger Antilia safehouse');
  }

  // Test Taj Mahal Save Terminal Proximity (75, -85)
  const saveHit = legendEngine.checkTriggerProximity(75, -85);
  console.log('Proximity at (75, -85):', saveHit ? saveHit.trigger.label : 'None');
  if (!saveHit || saveHit.trigger.type !== 'SAVEPOINT') {
    throw new Error('Player at (75, -85) should trigger Taj Mahal save point');
  }

  // Test Distant Coordinate (120, 120) -> Should be null
  const distantHit = legendEngine.checkTriggerProximity(120, 120);
  console.log('Proximity at (120, 120):', distantHit ? distantHit.trigger.label : 'None (Correct)');
  if (distantHit !== null) {
    throw new Error('Player in open terrain should NOT trigger any anchor');
  }

  // Test 3: Master World 3D Procedural Generator
  console.log('3. Testing World3DProceduralGenerator instantiation and generation...');
  const tracer = new ProceduralWorldTracer({ gridResolution: 128 });
  await tracer.loadAndTrace(null); // Load fallback grid

  const generator = new World3DProceduralGenerator({
    scene: mockScene,
    worldTracer: tracer
  });

  const generated = generator.generateWorld();
  console.log('Road Group children count:', generated.roadGroup.children.length);
  console.log('Buildings Group children count:', generated.buildingsGroup.children.length);
  console.log('Landmarks Group children count:', generated.landmarksGroup.children.length);
  console.log('Total AABB Building Colliders:', generated.buildingColliders.length);

  if (generated.roadGroup.children.length === 0) {
    throw new Error('Road network 3D ribbons failed to generate');
  }
  if (generated.buildingsGroup.children.length === 0) {
    throw new Error('Urban grid 3D buildings failed to extrude');
  }
  if (generated.buildingColliders.length === 0) {
    throw new Error('Building AABB colliders failed to populate');
  }

  // Verify colliders have valid Box3 bounds
  const sampleBox = generated.buildingColliders[0];
  console.log('Sample Building Collider Box3:', {
    min: [sampleBox.min.x.toFixed(1), sampleBox.min.y.toFixed(1), sampleBox.min.z.toFixed(1)],
    max: [sampleBox.max.x.toFixed(1), sampleBox.max.y.toFixed(1), sampleBox.max.z.toFixed(1)]
  });
  if (sampleBox.min.x >= sampleBox.max.x || sampleBox.min.z >= sampleBox.max.z) {
    throw new Error('Degenerate Box3 collider detected');
  }

  // Test 4: Legend Engine Update Loop
  console.log('4. Testing Legend Trigger Animation Update loop...');
  generator.update(0.016, 1.0);
  console.log('Legend trigger animation tick succeeded without error');

  console.log('=== ALL STEP 2: 3D PROCEDURAL WORLD GENERATOR TESTS PASSED 100%! ===');
}

runGeneratorTests().catch(e => {
  console.error('TEST FAILED:', e);
  process.exit(1);
});
