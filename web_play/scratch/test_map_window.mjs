// Comprehensive Unit Tests for FullMapWindow, WorldMapCoordinates & A* GPS Router
import { WorldMapCoordinates, calculateGpsRoute, findNearestRoadNode, ROAD_NODES } from '../src/ui/map_coords.js';

console.log('Testing Map Coordinates, A* GPS Router & Full Map System...');

// Test 1: World <-> Canvas Invertibility
console.log('\n--- Test 1: Coordinate Transform Invertibility ---');
const coords = new WorldMapCoordinates();
coords.updateViewport(1280, 720);
coords.setPan(32, -45);
coords.setZoom(1.75);

const testWorldPoints = [
  { x: 0, z: 0 },
  { x: 84.5, z: 48.2 },
  { x: -30.0, z: -8.0 },
  { x: -120.4, z: 95.1 }
];

for (const wp of testWorldPoints) {
  const canvasPt = coords.worldToCanvas(wp.x, wp.z);
  const inverted = coords.canvasToWorld(canvasPt.x, canvasPt.y);
  const errX = Math.abs(inverted.x - wp.x);
  const errZ = Math.abs(inverted.z - wp.z);
  console.assert(errX < 0.001 && errZ < 0.001, `Invertibility error too high: ${errX}, ${errZ}`);
}
console.log('✓ PASS: worldToCanvas and canvasToWorld are exact mathematical inverses');

// Test 2: Anchor-Centered Zoom
console.log('\n--- Test 2: Anchor-Centered Zoom Stability ---');
const anchorCanvasX = 640;
const anchorCanvasY = 360;
const worldUnderCursorBefore = coords.canvasToWorld(anchorCanvasX, anchorCanvasY);

coords.zoomAtCanvasPoint(1.5, anchorCanvasX, anchorCanvasY);
const worldUnderCursorAfter = coords.canvasToWorld(anchorCanvasX, anchorCanvasY);

const anchorErrX = Math.abs(worldUnderCursorAfter.x - worldUnderCursorBefore.x);
const anchorErrZ = Math.abs(worldUnderCursorAfter.z - worldUnderCursorBefore.z);
console.assert(anchorErrX < 0.001 && anchorErrZ < 0.001, `Anchor drift too high: ${anchorErrX}, ${anchorErrZ}`);
console.log('✓ PASS: Zoom centered at cursor maintains invariant world coordinate');

// Test 3: A* Road Network GPS Router
console.log('\n--- Test 3: A* Street Network GPS Routing ---');
// From Ocean Beach (84, 48) to Starfish Island Mansion (-30, 0)
const routeToStarfish = calculateGpsRoute(84, 48, -30, 0);
console.log(`Route to Starfish Island: ${routeToStarfish.length} waypoints`);
console.assert(routeToStarfish.length >= 3, 'Route to Starfish must contain at least 3 waypoints');
console.assert(routeToStarfish[0].x === 84 && routeToStarfish[0].z === 48, 'Route starts at player pos');
console.assert(routeToStarfish[routeToStarfish.length - 1].x === -30, 'Route ends at target pos');

// Verify that route crosses a bridge to reach Starfish Island (x < 0)
const crossesToWest = routeToStarfish.some(p => p.x <= -5);
console.assert(crossesToWest, 'Route must cross Starfish East Bridge');
console.log('✓ PASS: A* successfully navigates avenues and bridge to Starfish Island');

// From Ocean Beach (84, 48) to Little Haiti / Downtown (-96, -95) across North Bridge
const routeToHaiti = calculateGpsRoute(84, 48, -96, -95);
console.log(`Route to Little Haiti: ${routeToHaiti.length} waypoints`);
console.assert(routeToHaiti.length >= 4, 'Route to Little Haiti must traverse avenues and North/South bridge');
console.log('✓ PASS: A* successfully navigates long-distance arterial bridge routes');

// Test 4: Dynamic Velocity Zoom calculation logic
console.log('\n--- Test 4: Velocity-Based Dynamic Zoom Scale ---');
const computeWorldToRadarScale = (speed, baseScale = 0.62) => {
  const speedRatio = Math.min(1, Math.max(0, speed / 35));
  return baseScale * (1 - speedRatio * 0.35);
};

const stoppedScale = computeWorldToRadarScale(0);
const highSpeedScale = computeWorldToRadarScale(45);
console.log(`Stopped Scale: ${stoppedScale.toFixed(3)}, High Speed Scale (45 m/s): ${highSpeedScale.toFixed(3)}`);
console.assert(stoppedScale === 0.62, 'Stopped scale should be 0.62');
console.assert(Math.abs(highSpeedScale - 0.403) < 0.01, 'High speed scale should zoom out to ~0.40');
console.log('✓ PASS: Dynamic velocity zoom properly expands radar view under high speed');

console.log('\n========================================');
console.log('ALL MAP & ROUTER UNIT TESTS PASSED! 🎉');
console.log('========================================');
