import fs from 'fs';

// Mock DOM environment
global.window = {
  innerWidth: 1920,
  innerHeight: 1080,
  devicePixelRatio: 1,
  addEventListener: () => {},
  removeEventListener: () => {},
  location: { search: '' }
};
global.document = {
  body: { appendChild: () => {} },
  head: { appendChild: () => {} },
  getElementById: (id) => {
    return {
      id,
      style: {},
      classList: {
        add: () => {},
        remove: () => {},
        contains: () => false
      },
      addEventListener: () => {},
      querySelectorAll: () => [],
      getContext: () => ({
        save: () => {},
        restore: () => {},
        scale: () => {},
        translate: () => {},
        rotate: () => {},
        beginPath: () => {},
        moveTo: () => {},
        lineTo: () => {},
        arc: () => {},
        fill: () => {},
        stroke: () => {},
        fillRect: () => {},
        strokeRect: () => {},
        clearRect: () => {},
        drawImage: () => {},
        measureText: () => ({ width: 40 }),
        fillText: () => {},
        setLineDash: () => {},
        roundRect: () => {},
        clip: () => {}
      })
    };
  },
  createElement: (tag) => ({
    tagName: tag,
    style: {},
    classList: {
      add: () => {},
      remove: () => {},
      contains: () => false
    },
    addEventListener: () => {},
    querySelectorAll: () => [],
    getContext: () => ({
      save: () => {},
      restore: () => {},
      scale: () => {},
      translate: () => {},
      rotate: () => {},
      beginPath: () => {},
      moveTo: () => {},
      lineTo: () => {},
      arc: () => {},
      fill: () => {},
      stroke: () => {},
      fillRect: () => {},
      strokeRect: () => {},
      clearRect: () => {},
      drawImage: () => {},
      measureText: () => ({ width: 40 }),
      fillText: () => {},
      setLineDash: () => {},
      roundRect: () => {},
      clip: () => {}
    })
  })
};
global.Image = class {
  constructor() {
    this.complete = true;
    this.naturalWidth = 1024;
    this.naturalHeight = 571;
    setTimeout(() => this.onload && this.onload(), 10);
  }
};
global.requestAnimationFrame = (fn) => setTimeout(fn, 16);
global.cancelAnimationFrame = (id) => clearTimeout(id);

async function runTests() {
  console.log('--- Loading UI Modules ---');
  const { FullMapWindow, MapTelemetryBridge, VFXHudAndAudioSystem } = await import('../web_play/src/ui/index.js');
  const { WorldMapCoordinates, calculateGpsRoute, ROAD_NODES, ROAD_EDGES } = await import('../web_play/src/ui/map_coords.js');

  console.log('Road Nodes count:', ROAD_NODES.length);
  console.log('Road Edges count:', ROAD_EDGES.length);

  // 1. Test GPS route calculation
  const route = calculateGpsRoute(0, 0, 75, -85);
  console.log('GPS Route from Chowk to Taj Mahal:', route ? `${route.length} waypoints` : 'FAILED');
  if (!route || route.length === 0) throw new Error('GPS route calculation failed');

  // 2. Test FullMapWindow instantiation and methods
  let teleportCalled = false;
  const mapWin = new FullMapWindow({
    callbacks: {
      onTeleport: (x, z) => {
        teleportCalled = true;
        console.log(`Teleport callback fired to (${x}, ${z})`);
      }
    }
  });
  console.log('FullMapWindow instantiated successfully.');

  // Test map opening and viewport fitting
  mapWin.open({ originX: 108, originY: 972 });
  console.log('FullMapWindow opened. Current zoom:', mapWin.coords.zoom.toFixed(3));
  if (mapWin.coords.zoom <= 0) throw new Error('Invalid map zoom');

  // Test fit whole map
  mapWin.fitWholeMap();
  console.log('fitWholeMap zoom:', mapWin.coords.zoom.toFixed(3), 'pan:', mapWin.coords.panX, mapWin.coords.panZ);

  // Test focus player
  mapWin.setPlayerState(42, -45, 1.57);
  mapWin.focusOnPlayer();
  console.log('focusOnPlayer pan:', mapWin.coords.panX, mapWin.coords.panZ);
  if (mapWin.coords.panX !== 42 || mapWin.coords.panZ !== -45) throw new Error('focusOnPlayer did not center on player');

  // Test waypoint
  mapWin.setWaypoint(0, 75, 'India Gate');
  console.log('Waypoint set:', mapWin.activeWaypoint.label, 'GPS route len:', mapWin.gpsRoute.length);

  // Test teleportation
  mapWin.teleportToLocation(88, -30);
  if (!teleportCalled) throw new Error('Teleport callback failed');

  // 3. Test Telemetry Bridge
  const bridge = new MapTelemetryBridge({ mapWindow: mapWin });
  console.log('Minimap Zoom scale at 0 m/s (stopped):', bridge.getMinimapZoomScale(0).toFixed(3));
  console.log('Minimap Zoom scale at 15 m/s (cruising):', bridge.getMinimapZoomScale(15).toFixed(3));
  console.log('Minimap Zoom scale at 35 m/s (top speed):', bridge.getMinimapZoomScale(35).toFixed(3));

  if (bridge.getMinimapZoomScale(0) <= bridge.getMinimapZoomScale(35)) {
    throw new Error('Speed zoom failed: stopped zoom should be larger than top speed zoom');
  }

  bridge.updatePlayerTelemetry({
    x: 10,
    z: 20,
    speed: 25,
    heading: 0.5,
    health: 80,
    armor: 90
  });
  console.log('Telemetry updated successfully. PlayerX:', bridge.telemetry.x, 'Speed:', bridge.telemetry.speed);

  mapWin.close();
  console.log('FullMapWindow closed.');

  console.log('=== ALL TESTS PASSED SUCCESSFULLY! ===');
}

runTests().catch(e => {
  console.error('TEST ERROR:', e);
  process.exit(1);
});
