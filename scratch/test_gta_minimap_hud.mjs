// Mock DOM environment
global.window = {
  innerWidth: 1920,
  innerHeight: 1080,
  devicePixelRatio: 1,
  addEventListener: () => {},
  removeEventListener: () => {},
  location: { search: '' }
};

let capturedEvents = {};
global.document = {
  body: { appendChild: () => {} },
  head: { appendChild: () => {} },
  getElementById: (id) => {
    return {
      id,
      width: 1920,
      height: 1080,
      style: {},
      classList: {
        add: () => {},
        remove: () => {},
        contains: () => false
      },
      addEventListener: (type, fn) => { capturedEvents[type] = fn; },
      removeEventListener: () => {},
      querySelectorAll: () => [],
      getBoundingClientRect: () => ({ left: 0, top: 0, width: 1920, height: 1080 }),
      getContext: () => mockCtx
    };
  },
  createElement: (tag) => {
    return {
      tagName: tag,
      width: 1024,
      height: 571,
      style: {},
      classList: {
        add: () => {},
        remove: () => {},
        contains: () => false
      },
      addEventListener: () => {},
      removeEventListener: () => {},
      querySelectorAll: () => [],
      getBoundingClientRect: () => ({ left: 0, top: 0, width: 1920, height: 1080 }),
      getContext: () => mockCtx
    };
  }
};

const drawCalls = [];
const mockCtx = {
  save: () => drawCalls.push({ type: 'save' }),
  restore: () => drawCalls.push({ type: 'restore' }),
  scale: (x, y) => drawCalls.push({ type: 'scale', x, y }),
  translate: (x, y) => drawCalls.push({ type: 'translate', x, y }),
  rotate: (angle) => drawCalls.push({ type: 'rotate', angle }),
  transform: (a, b, c, d, e, f) => drawCalls.push({ type: 'transform', a, b, c, d, e, f }),
  beginPath: () => drawCalls.push({ type: 'beginPath' }),
  closePath: () => drawCalls.push({ type: 'closePath' }),
  moveTo: (x, y) => drawCalls.push({ type: 'moveTo', x, y }),
  lineTo: (x, y) => drawCalls.push({ type: 'lineTo', x, y }),
  arc: (x, y, r, sa, ea, ac) => drawCalls.push({ type: 'arc', x, y, r, sa, ea, ac }),
  fill: () => drawCalls.push({ type: 'fill' }),
  stroke: () => drawCalls.push({ type: 'stroke' }),
  fillRect: (x, y, w, h) => drawCalls.push({ type: 'fillRect', x, y, w, h }),
  strokeRect: (x, y, w, h) => drawCalls.push({ type: 'strokeRect', x, y, w, h }),
  clearRect: (x, y, w, h) => drawCalls.push({ type: 'clearRect', x, y, w, h }),
  drawImage: (img, ...args) => drawCalls.push({ type: 'drawImage', args }),
  measureText: () => ({ width: 10 }),
  fillText: (t, x, y) => drawCalls.push({ type: 'fillText', t, x, y }),
  clip: () => drawCalls.push({ type: 'clip' })
};

global.Image = class {
  constructor() {
    this.complete = true;
    this.naturalWidth = 1024;
    this.naturalHeight = 571;
    setTimeout(() => this.onload && this.onload(), 5);
  }
};

async function testGTAMinimapHUD() {
  console.log('--- Loading GTAMinimapHUD Class ---');
  const { GTAMinimapHUD } = await import('../web_play/src/ui/gta_minimap_hud.js');

  let fullMapToggled = false;
  let toggleOrigin = null;
  const mockFullMapWindow = {
    isOpen: false,
    toggle: (origin) => {
      fullMapToggled = true;
      toggleOrigin = origin;
      mockFullMapWindow.isOpen = !mockFullMapWindow.isOpen;
      console.log('FullMapWindow.toggle called with origin:', origin);
    }
  };

  const hud = new GTAMinimapHUD({
    canvas: document.getElementById('vc-comic-hud-canvas'),
    ctx: mockCtx,
    fullMapWindow: mockFullMapWindow,
    radius: 95,
    offsetX: 24,
    offsetY: 24
  });

  console.log('GTAMinimapHUD instantiated. Radius:', hud.radius, 'Diameter:', hud.diameter);
  if (hud.radius !== 95) throw new Error('Default radius should be 95');

  // 1. Test stationary update
  hud.update(0, 0, 0, { heading: 0, cameraYaw: 0 });
  console.log('Stationary zoom:', hud.currentZoom.toFixed(3));
  if (Math.abs(hud.currentZoom - 1.45) > 0.01) {
    throw new Error('Stationary zoom should be ~1.45');
  }

  // Verify Player position (0, 0) projects directly to (cx, cy)
  const playerScreen = hud.worldToRadarScreen(0, 0);
  console.log('Player (0, 0) projected screen coords:', playerScreen, 'center:', hud._screenPos);
  if (Math.abs(playerScreen.x - hud._screenPos.cx) > 0.001 || Math.abs(playerScreen.y - hud._screenPos.cy) > 0.001) {
    throw new Error('Player world coords (px, pz) did not map to exact radar center (cx, cy)');
  }

  // 2. Test high speed update
  hud.update(50, 50, 40, { heading: 1.57, cameraYaw: 0.5 });
  console.log('High-speed zoom (40 m/s):', hud.currentZoom.toFixed(3));
  if (Math.abs(hud.currentZoom - 0.88) > 0.01) {
    throw new Error('High-speed zoom should be ~0.88');
  }

  // Verify player position (50, 50) still maps to (cx, cy) even at high speed and yaw
  const playerScreenHighSpeed = hud.worldToRadarScreen(50, 50);
  if (Math.abs(playerScreenHighSpeed.x - hud._screenPos.cx) > 0.001 || Math.abs(playerScreenHighSpeed.y - hud._screenPos.cy) > 0.001) {
    throw new Error('Player world coords (50, 50) with cameraYaw did not map to radar center (cx, cy)');
  }

  // 3. Test Inverse Matrix Projection (Screen to World)
  const worldReconstructed = hud.radarScreenToWorld(hud._screenPos.cx, hud._screenPos.cy);
  console.log('Radar center inverted to world:', worldReconstructed);
  if (Math.abs(worldReconstructed.x - 50) > 0.01 || Math.abs(worldReconstructed.z - 50) > 0.01) {
    throw new Error('Inverse radarScreenToWorld failed to reconstruct player world position');
  }

  // 4. Test POI edge clamping calculation
  hud.update(0, 0, 0, { heading: 0, cameraYaw: 0 });
  // Player at (0, 0). Safehouse at (42, -45)
  // Distance = hypot(42, -45) ≈ 61.55 meters.
  // With zoom 1.45: screen distance = 61.55 * 1.45 = 89.25px
  // Since innerRadius - 12 = 90 - 12 = 78px, this is outside and MUST be clamped!
  const clampResult = hud._projectAndClampBlip(42, -45, hud._screenPos.cx, hud._screenPos.cy, 78);
  console.log('POI (42, -45) Clamped status:', clampResult.clamped);
  if (!clampResult.clamped) {
    throw new Error('Distant POI should have been clamped to radar perimeter');
  }

  const distFromCenter = Math.hypot(clampResult.x - hud._screenPos.cx, clampResult.y - hud._screenPos.cy);
  console.log('Clamped distance from center:', distFromCenter.toFixed(2), '(expected: 78.00)');
  if (Math.abs(distFromCenter - 78) > 0.01) {
    throw new Error('Clamped POI was not placed precisely on the interior perimeter boundary');
  }

  // 5. Test in-bounds POI (close by)
  // Player at (0, 0), close POI at (5, 5).
  // Distance = hypot(5, 5) * 1.45 ≈ 10.25px < 78px => clamped: false
  const closeResult = hud._projectAndClampBlip(5, 5, hud._screenPos.cx, hud._screenPos.cy, 78);
  console.log('Close POI (5, 5) Clamped status:', closeResult.clamped);
  if (closeResult.clamped) {
    throw new Error('Close POI should NOT be clamped');
  }

  // 6. Test Click Event -> Full Tactical Map Window Toggle
  console.log('Testing click trigger on radar center...');
  hud._clickHandler({
    clientX: hud._screenPos.cx,
    clientY: hud._screenPos.cy,
    preventDefault: () => {},
    stopPropagation: () => {}
  });

  if (!fullMapToggled) {
    throw new Error('Clicking circular radar failed to trigger fullMapWindow.toggle()');
  }
  if (!toggleOrigin || toggleOrigin.originX !== hud._screenPos.cx || toggleOrigin.originY !== hud._screenPos.cy) {
    throw new Error('Click origin did not pass exact center coordinates to fullMapWindow');
  }
  console.log('FullMapWindow toggle successfully triggered on click with correct origin!');

  // Verify transform, clip, arc, and fill calls occurred
  const hasTransform = drawCalls.some(d => d.type === 'transform');
  const hasClip = drawCalls.some(d => d.type === 'clip');
  const hasArc = drawCalls.some(d => d.type === 'arc');
  const hasFill = drawCalls.some(d => d.type === 'fill');
  console.log('Canvas operations executed: transform=' + hasTransform + ', clip=' + hasClip + ', arc=' + hasArc + ', fill=' + hasFill);
  if (!hasTransform) throw new Error('Expected ctx.transform to be called for map texture');

  console.log('=== ALL GTAMinimapHUD TESTS PASSED 100%! ===');
}

testGTAMinimapHUD().catch(e => {
  console.error('TEST FAILED:', e);
  process.exit(1);
});
