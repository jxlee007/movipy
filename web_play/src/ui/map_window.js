/**
 * Grand Theft Argon - Interactive Full-Screen Map Window
 * 
 * Features:
 * 1. Smooth 300ms zoom transition expanding out from bottom-left circular minimap.
 * 2. High-DPI 2D canvas rendering complete Argon City archipelago, roads, districts, and blocks.
 * 3. Pan (drag / WASD) & Zoom (wheel / +/-) camera navigation.
 * 4. Dual cursor crosshairs & hover inspector with live World (X, Z), Turf Zone & Distance.
 * 5. Right-click to place Waypoint + A* Road Router generating pulsing Neon-Cyan ribbons (0.8s cycle).
 * 6. Teleportation shortcut ('T' Key or [TELEPORT] button) to instantly warp player/vehicle.
 * 7. Quick Focus on Player ('F' Key or [RE-CENTER]).
 * 8. Category filter pills (All, Safehouses, Dealers, Gas, Rampages, Tikis, Vehicles).
 */

import { WorldMapCoordinates, calculateGpsRoute, ROAD_NODES, ROAD_EDGES } from './map_coords.js';
import { DEFAULT_CITY_BLOCKS, DEFAULT_BRIDGES, DEFAULT_POIS } from './hud_system.js';

export class FullMapWindow {
  constructor(options = {}) {
    this.options = options;
    this.callbacks = options.callbacks || {};

    this.isOpen = false;
    this.coords = new WorldMapCoordinates();
    this.activeFilter = 'all';

    // Player & Waypoint tracking
    this.playerX = 84;
    this.playerZ = 48;
    this.playerHeading = 0;
    this.activeWaypoint = null;
    this.gpsRoute = null; // Array of {x, z}

    // Interaction states
    this.isDragging = false;
    this.dragStartX = 0;
    this.dragStartY = 0;
    this.mouseCanvasX = 0;
    this.mouseCanvasY = 0;
    this.isMouseInside = false;

    // Pulse animation timer
    this.animTime = 0;
    this.rafId = null;

    // High-resolution map reference texture
    this.mapImage = null;
    this._loadMapImage();

    this._initDOM();
    this._bindEvents();
  }

  _loadMapImage() {
    if (typeof Image === 'undefined') return;
    const img = new Image();
    img.src = '/assets/images/gta_bharat_map.jpg';
    img.onload = () => {
      this.mapImage = img;
    };
    img.onerror = () => {
      this.mapImage = null;
    };
  }

  _initDOM() {
    if (typeof document === 'undefined') return;

    // Inject styles
    if (!document.getElementById('vc-full-map-styles')) {
      const style = document.createElement('style');
      style.id = 'vc-full-map-styles';
      style.textContent = `
        #vc-map-window {
          position: fixed;
          inset: 0;
          z-index: 9200;
          display: none;
          background: #06090e;
          opacity: 0;
          transform-origin: 108px calc(100vh - 108px);
          transform: scale(0.18);
          transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.25s ease-out;
          user-select: none;
          -webkit-user-select: none;
          overflow: hidden;
          font-family: 'Space Mono', monospace, sans-serif;
          color: #f0f6fc;
        }
        #vc-map-window.vc-map-open {
          display: block;
          opacity: 1;
          transform: scale(1);
        }
        #vc-map-canvas {
          position: absolute;
          inset: 0;
          width: 100%;
          height: 100%;
          cursor: crosshair;
        }
        .vc-map-overlay-header {
          position: absolute;
          top: 14px;
          left: 18px;
          right: 18px;
          display: flex;
          justify-content: space-between;
          align-items: center;
          pointer-events: none;
          z-index: 10;
        }
        .vc-map-header-left {
          display: flex;
          align-items: center;
          gap: 12px;
          background: rgba(8, 14, 22, 0.92);
          padding: 8px 16px;
          border: 1px solid #1a2a3a;
          border-left: 3px solid #00e5ff;
          border-radius: 4px;
          backdrop-filter: blur(6px);
          pointer-events: auto;
          box-shadow: 0 4px 18px rgba(0,0,0,0.6);
        }
        .vc-map-header-left b {
          font-size: 14px;
          letter-spacing: .12em;
          color: #fff;
        }
        .vc-map-header-left small {
          font-size: 8px;
          color: #00e5ff;
          letter-spacing: .15em;
        }
        .vc-map-header-center {
          display: flex;
          gap: 8px;
          pointer-events: auto;
        }
        .vc-map-btn {
          height: 32px;
          padding: 0 14px;
          background: rgba(14, 24, 34, 0.92);
          border: 1px solid #20354b;
          border-radius: 4px;
          color: #00e5ff;
          font: 700 8px 'Space Mono', monospace;
          letter-spacing: .1em;
          cursor: pointer;
          transition: background .15s, border-color .15s, color .15s;
          display: flex;
          align-items: center;
          gap: 6px;
          backdrop-filter: blur(6px);
        }
        .vc-map-btn:hover {
          background: #193147;
          border-color: #00e5ff;
          color: #fff;
          box-shadow: 0 0 12px rgba(0, 229, 255, 0.35);
        }
        .vc-map-btn.primary {
          background: #00e5ff;
          color: #05090e;
          border-color: #00e5ff;
        }
        .vc-map-btn.primary:hover {
          background: #38f2ff;
          color: #000;
        }
        .vc-map-btn.danger {
          color: #ff006e;
          border-color: #4a1529;
        }
        .vc-map-btn.danger:hover {
          background: #361020;
          border-color: #ff006e;
        }
        .vc-map-overlay-footer {
          position: absolute;
          bottom: 14px;
          left: 18px;
          right: 18px;
          display: flex;
          justify-content: space-between;
          align-items: flex-end;
          pointer-events: none;
          z-index: 10;
        }
        .vc-map-inspector {
          background: rgba(8, 14, 22, 0.92);
          padding: 10px 16px;
          border: 1px solid #1a2a3a;
          border-left: 3px solid #ffd60a;
          border-radius: 4px;
          backdrop-filter: blur(6px);
          pointer-events: auto;
          min-width: 290px;
          box-shadow: 0 4px 18px rgba(0,0,0,0.6);
        }
        .vc-map-inspector .title {
          font-size: 8px;
          color: #ffd60a;
          letter-spacing: .15em;
          margin-bottom: 4px;
        }
        .vc-map-inspector .coords {
          font-size: 11px;
          color: #fff;
          font-weight: 700;
          margin-bottom: 2px;
        }
        .vc-map-inspector .district {
          font-size: 8px;
          color: #8da2b5;
          letter-spacing: .08em;
          margin-bottom: 4px;
        }
        .vc-map-inspector .hints {
          font-size: 7px;
          color: #556c80;
          letter-spacing: .05em;
        }
        .vc-map-filters {
          display: flex;
          gap: 6px;
          background: rgba(8, 14, 22, 0.92);
          padding: 6px 10px;
          border: 1px solid #1a2a3a;
          border-radius: 4px;
          backdrop-filter: blur(6px);
          pointer-events: auto;
          box-shadow: 0 4px 18px rgba(0,0,0,0.6);
        }
        .vc-map-filter-pill {
          height: 26px;
          padding: 0 10px;
          border: 1px solid transparent;
          background: transparent;
          color: #7b91a3;
          font: 700 7px 'Space Mono', monospace;
          letter-spacing: .08em;
          border-radius: 3px;
          cursor: pointer;
          transition: .15s ease;
        }
        .vc-map-filter-pill:hover {
          color: #fff;
          background: #13202e;
        }
        .vc-map-filter-pill.active {
          color: #00e5ff;
          background: #112638;
          border-color: #00e5ff;
        }
        .vc-map-zoom-controls {
          position: absolute;
          right: 18px;
          bottom: 74px;
          display: flex;
          flex-direction: column;
          gap: 6px;
          pointer-events: auto;
          z-index: 10;
        }
        .vc-map-zoom-btn {
          width: 34px;
          height: 34px;
          background: rgba(8, 14, 22, 0.92);
          border: 1px solid #1a2a3a;
          border-radius: 4px;
          color: #00e5ff;
          font: 700 14px 'Space Mono', monospace;
          display: grid;
          place-items: center;
          cursor: pointer;
          backdrop-filter: blur(6px);
          transition: .15s;
        }
        .vc-map-zoom-btn:hover {
          background: #172c3d;
          border-color: #00e5ff;
          color: #fff;
        }
        .vc-map-legend {
          position: absolute;
          right: 18px;
          bottom: 120px;
          background: rgba(8, 14, 22, 0.94);
          border: 1px solid #1a2a3a;
          border-left: 3px solid #ff2a85;
          border-radius: 4px;
          padding: 10px 14px;
          backdrop-filter: blur(8px);
          pointer-events: auto;
          box-shadow: 0 6px 20px rgba(0, 0, 0, 0.7);
          display: flex;
          flex-direction: column;
          gap: 6px;
          z-index: 10;
        }
        .vc-map-legend-title {
          font: 900 9px 'Space Mono', monospace;
          color: #ff2a85;
          letter-spacing: .15em;
          margin-bottom: 2px;
          border-bottom: 1px solid rgba(255, 42, 133, 0.3);
          padding-bottom: 3px;
        }
        .vc-legend-row {
          display: flex;
          align-items: center;
          gap: 9px;
          font: 700 8px 'Space Mono', monospace;
          color: #e2e8f0;
          letter-spacing: .08em;
        }
        .vc-legend-icon {
          width: 14px;
          height: 14px;
          display: grid;
          place-items: center;
          font-size: 11px;
        }
        .vc-legend-player {
          color: #ff2a85;
        }
        .vc-legend-safehouse {
          color: #ffd600;
        }
        .vc-legend-checkpoint {
          color: #ef4444;
        }
        .vc-legend-savepoint {
          color: #3b82f6;
        }
      `;
      document.head.appendChild(style);
    }

    // Modal DOM
    let mapModal = document.getElementById('vc-map-window');
    if (!mapModal) {
      mapModal = document.createElement('div');
      mapModal.id = 'vc-map-window';
      mapModal.innerHTML = `
        <canvas id="vc-full-map-canvas"></canvas>

        <header class="vc-map-overlay-header">
          <div class="vc-map-header-left">
            <div>
              <small>GTA BHARAT // 2026</small>
              <b>FULL LEVEL MAP</b>
            </div>
          </div>
          <div class="vc-map-header-center">
            <button type="button" class="vc-map-btn" id="vc-map-fit-world-btn" title="Fit entire world (O)">
              <span>⛶</span> FIT WORLD (O)
            </button>
            <button type="button" class="vc-map-btn" id="vc-map-recenter-btn" title="Center on player (F)">
              <span>⊙</span> RE-CENTER (F)
            </button>
            <button type="button" class="vc-map-btn primary" id="vc-map-teleport-btn" title="Teleport to waypoint (T)">
              <span>⚡</span> TELEPORT (T)
            </button>
            <button type="button" class="vc-map-btn danger" id="vc-map-clear-wp-btn" title="Clear current GPS waypoint">
              <span>✕</span> CLEAR GPS
            </button>
          </div>
          <button type="button" class="vc-map-btn" id="vc-map-close-btn" style="pointer-events:auto;" title="Close map (ESC or M)">
            CLOSE [ESC]
          </button>
        </header>

        <div class="vc-map-zoom-controls">
          <button type="button" class="vc-map-zoom-btn" id="vc-map-zoom-in" title="Zoom In (+)">+</button>
          <button type="button" class="vc-map-zoom-btn" id="vc-map-zoom-out" title="Zoom Out (-)">−</button>
        </div>

        <div class="vc-map-legend">
          <div class="vc-map-legend-title">MAP LEGEND</div>
          <div class="vc-legend-row">
            <span class="vc-legend-icon vc-legend-player">▲</span>
            <span>PLAYER</span>
          </div>
          <div class="vc-legend-row">
            <span class="vc-legend-icon vc-legend-safehouse">⌂</span>
            <span>SAFE HOUSE</span>
          </div>
          <div class="vc-legend-row">
            <span class="vc-legend-icon vc-legend-checkpoint">●</span>
            <span>CHECKPOINT</span>
          </div>
          <div class="vc-legend-row">
            <span class="vc-legend-icon vc-legend-savepoint">▲</span>
            <span>SAVE POINT</span>
          </div>
        </div>

        <footer class="vc-map-overlay-footer">
          <div class="vc-map-inspector">
            <div class="title" id="vc-map-insp-turf">GPS SATELLITE FIX</div>
            <div class="coords" id="vc-map-insp-coords">X: 84.0 | Z: 48.0</div>
            <div class="district" id="vc-map-insp-dist">OCEAN BEACH · TARGET: NO WAYPOINT</div>
            <div class="hints">RIGHT-CLICK: SET WAYPOINT · DOUBLE-CLICK: TELEPORT · DRAG: PAN · SCROLL: ZOOM</div>
          </div>

          <div class="vc-map-filters">
            <button type="button" class="vc-map-filter-pill active" data-filter="all">ALL</button>
            <button type="button" class="vc-map-filter-pill" data-filter="safehouses">SAFE HOUSES</button>
            <button type="button" class="vc-map-filter-pill" data-filter="checkpoints">CHECKPOINTS</button>
            <button type="button" class="vc-map-filter-pill" data-filter="savepoints">SAVE POINTS</button>
            <button type="button" class="vc-map-filter-pill" data-filter="landmarks">LANDMARKS</button>
          </div>
        </footer>
      `;
      document.body.appendChild(mapModal);
    }

    this.modalEl = mapModal;
    this.canvas = document.getElementById('vc-full-map-canvas');
    this.ctx = this.canvas ? this.canvas.getContext('2d') : null;
  }

  _bindEvents() {
    if (typeof window === 'undefined') return;

    // Window Resize
    window.addEventListener('resize', () => {
      if (this.isOpen) this._resizeCanvas();
    });

    // Close button
    const closeBtn = document.getElementById('vc-map-close-btn');
    if (closeBtn) closeBtn.addEventListener('click', () => this.close());

    // Recenter
    const recenterBtn = document.getElementById('vc-map-recenter-btn');
    if (recenterBtn) recenterBtn.addEventListener('click', () => this.focusOnPlayer());

    // Fit Whole Map
    const fitWorldBtn = document.getElementById('vc-map-fit-world-btn');
    if (fitWorldBtn) fitWorldBtn.addEventListener('click', () => this.fitWholeMap());

    // Teleport
    const teleportBtn = document.getElementById('vc-map-teleport-btn');
    if (teleportBtn) teleportBtn.addEventListener('click', () => this.teleportToWaypoint());

    // Clear Waypoint
    const clearWpBtn = document.getElementById('vc-map-clear-wp-btn');
    if (clearWpBtn) clearWpBtn.addEventListener('click', () => this.clearWaypoint());

    // Zoom buttons
    const zoomInBtn = document.getElementById('vc-map-zoom-in');
    if (zoomInBtn) zoomInBtn.addEventListener('click', () => this.zoomAtCenter(1.3));
    const zoomOutBtn = document.getElementById('vc-map-zoom-out');
    if (zoomOutBtn) zoomOutBtn.addEventListener('click', () => this.zoomAtCenter(0.77));

    // Filter pills
    this.modalEl?.querySelectorAll('.vc-map-filter-pill').forEach((btn) => {
      btn.addEventListener('click', () => {
        this.activeFilter = btn.getAttribute('data-filter') || 'all';
        this.modalEl.querySelectorAll('.vc-map-filter-pill').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
      });
    });

    // Canvas Pointer events (Pan, Click Waypoint, Hover)
    if (this.canvas) {
      this.canvas.addEventListener('mousedown', (e) => this._handleMouseDown(e));
      this.canvas.addEventListener('mouseenter', () => { this.isMouseInside = true; });
      this.canvas.addEventListener('mouseleave', () => { this.isMouseInside = false; });
      this.canvas.addEventListener('dblclick', (e) => {
        const worldPos = this.coords.canvasToWorld(e.clientX, e.clientY);
        this.teleportToLocation(worldPos.x, worldPos.z);
      });
      window.addEventListener('mousemove', (e) => this._handleMouseMove(e));
      window.addEventListener('mouseup', (e) => this._handleMouseUp(e));
      this.canvas.addEventListener('wheel', (e) => this._handleWheel(e), { passive: false });
      this.canvas.addEventListener('contextmenu', (e) => e.preventDefault());
    }

    // Global Keydown (M, ESC, T, F, O, WASD pan)
    window.addEventListener('keydown', (e) => {
      if (!this.isOpen) return;

      if (e.key === 'Escape' || e.code === 'KeyM') {
        e.preventDefault();
        this.close();
      } else if (e.code === 'KeyF') {
        e.preventDefault();
        this.focusOnPlayer();
      } else if (e.code === 'KeyO') {
        e.preventDefault();
        this.fitWholeMap();
      } else if (e.code === 'KeyT') {
        e.preventDefault();
        this.teleportToWaypoint();
      } else if (e.code === 'KeyW' || e.code === 'ArrowUp') {
        this.coords.panZ -= 30 / this.coords.zoom;
      } else if (e.code === 'KeyS' || e.code === 'ArrowDown') {
        this.coords.panZ += 30 / this.coords.zoom;
      } else if (e.code === 'KeyA' || e.code === 'ArrowLeft') {
        this.coords.panX -= 30 / this.coords.zoom;
      } else if (e.code === 'KeyD' || e.code === 'ArrowRight') {
        this.coords.panX += 30 / this.coords.zoom;
      }
    });
  }

  _resizeCanvas() {
    if (!this.canvas) return;
    const dpr = window.devicePixelRatio || 1;
    const w = window.innerWidth;
    const h = window.innerHeight;
    this.canvas.width = w * dpr;
    this.canvas.height = h * dpr;
    this.coords.updateViewport(w, h);
  }

  open(origin = null) {
    if (this.isOpen) return;
    this.isOpen = true;

    // Origin transition matching Decision 1: "map zooms out from radar"
    if (this.modalEl) {
      const origX = origin?.originX || 108;
      const origY = origin?.originY || (window.innerHeight - 108);
      this.modalEl.style.transformOrigin = `${origX}px ${origY}px`;
      this.modalEl.classList.add('vc-map-open');
    }

    this._resizeCanvas();
    this.fitWholeMap(); // Default to static scale fitting full world map comfortably
    this._startLoop();
  }

  close() {
    if (!this.isOpen) return;
    this.isOpen = false;

    if (this.modalEl) {
      this.modalEl.classList.remove('vc-map-open');
    }
    if (this.rafId) {
      cancelAnimationFrame(this.rafId);
      this.rafId = null;
    }
    this.callbacks.onClose?.();
  }

  toggle(origin = null) {
    if (this.isOpen) this.close();
    else this.open(origin);
  }

  fitWholeMap() {
    const W = window.innerWidth;
    const H = window.innerHeight;
    const minDim = Math.min(W, H);
    const targetSpan = 295; // Spans [-135, 135] plus diorama margin
    const targetScale = (minDim * 0.82) / targetSpan;
    const targetZoom = targetScale / this.coords.baseScale;
    this.coords.setZoom(targetZoom);
    this.coords.setPan(0, 0); // Center at world origin
  }

  focusOnPlayer() {
    this.coords.setZoom(1.35);
    this.coords.setPan(this.playerX, this.playerZ);
  }

  teleportToLocation(x, z) {
    if (typeof this.callbacks.onTeleport === 'function') {
      this.callbacks.onTeleport(x, z);
    }
    this.setPlayerState(x, z, this.playerHeading);
    this.callbacks.onPlaySFX?.('ui_click', { volume: 0.6 });
  }

  zoomAtCenter(factor) {
    const cx = window.innerWidth * 0.5;
    const cy = window.innerHeight * 0.5;
    this.coords.zoomAtCanvasPoint(factor, cx, cy);
  }

  setPlayerState(x, z, heading = 0) {
    this.playerX = x;
    this.playerZ = z;
    this.playerHeading = heading;
  }

  setWaypoint(x, z, label = 'WAYPOINT', color = '#00f0ff') {
    this.activeWaypoint = { x, z, label, color };
    this.gpsRoute = calculateGpsRoute(this.playerX, this.playerZ, x, z);
    this.callbacks.onWaypointChange?.(this.activeWaypoint);
  }

  clearWaypoint() {
    this.activeWaypoint = null;
    this.gpsRoute = null;
    this.callbacks.onWaypointChange?.(null);
  }

  teleportToWaypoint() {
    const target = this.activeWaypoint || this.coords.canvasToWorld(this.mouseCanvasX, this.mouseCanvasY);
    if (!target) return;

    if (typeof this.callbacks.onTeleport === 'function') {
      this.callbacks.onTeleport(target.x, target.z);
    }
    this.focusOnPlayer();
    this.close();
  }

  // ============================================================================
  // INTERACTION HANDLERS
  // ============================================================================

  _handleMouseDown(e) {
    if (e.button === 0) {
      // Left click: Pan drag or place waypoint if clicking directly on a POI
      this.isDragging = true;
      this.dragStartX = e.clientX;
      this.dragStartY = e.clientY;
    } else if (e.button === 2) {
      // Right click: Place or move GPS Waypoint
      const worldPos = this.coords.canvasToWorld(e.clientX, e.clientY);
      const district = this._getDistrictAt(worldPos.x, worldPos.z);
      this.setWaypoint(worldPos.x, worldPos.z, `TARGET: ${district}`, '#00e5ff');
      this.callbacks.onPlaySFX?.('ui_click', { volume: 0.5 });
    }
  }

  _handleMouseMove(e) {
    this.mouseCanvasX = e.clientX;
    this.mouseCanvasY = e.clientY;

    if (this.isDragging) {
      const dx = e.clientX - this.dragStartX;
      const dy = e.clientY - this.dragStartY;
      this.dragStartX = e.clientX;
      this.dragStartY = e.clientY;

      const scale = this.coords.baseScale * this.coords.zoom;
      this.coords.panX -= dx / scale;
      this.coords.panZ -= dy / scale;
    }

    if (this.isOpen) {
      this._updateInspector(e.clientX, e.clientY);
    }
  }

  _handleMouseUp(e) {
    if (e.button === 0) {
      this.isDragging = false;
    }
  }

  _handleWheel(e) {
    e.preventDefault();
    const factor = e.deltaY < 0 ? 1.15 : 0.87;
    this.coords.zoomAtCanvasPoint(factor, e.clientX, e.clientY);
  }

  _updateInspector(clientX, clientY) {
    const world = this.coords.canvasToWorld(clientX, clientY);
    const coordsEl = document.getElementById('vc-map-insp-coords');
    if (coordsEl) coordsEl.textContent = `X: ${world.x.toFixed(1)} | Z: ${world.z.toFixed(1)}`;

    const distEl = document.getElementById('vc-map-insp-dist');
    const district = this._getDistrictAt(world.x, world.z);
    const toPlayerDist = Math.hypot(world.x - this.playerX, world.z - this.playerZ).toFixed(0);

    let wpInfo = 'NO ACTIVE WAYPOINT';
    if (this.activeWaypoint) {
      const wpDist = Math.hypot(this.activeWaypoint.x - this.playerX, this.activeWaypoint.z - this.playerZ).toFixed(0);
      wpInfo = `WAYPOINT: ${wpDist}m AWAY`;
    }

    if (distEl) distEl.textContent = `${district} · CURSOR: ${toPlayerDist}m · ${wpInfo}`;
  }

  _getDistrictAt(x, z) {
    if (x > 0) return 'OCEAN BEACH (CARTEL TURF)';
    if (x >= -48 && x <= 0) return 'STARFISH ISLAND (MANSION LUXURY)';
    if (z < -30) return 'LITTLE HAITI (GANG SECTOR)';
    return 'DOWNTOWN PORT (INDUSTRIAL HIGH-SECURITY)';
  }

  // ============================================================================
  // RENDER LOOP
  // ============================================================================

  _startLoop() {
    const loop = (ts) => {
      if (!this.isOpen) return;
      this.animTime = ts * 0.001;
      this._render();
      this.rafId = requestAnimationFrame(loop);
    };
    this.rafId = requestAnimationFrame(loop);
  }

  _render() {
    if (!this.ctx || !this.canvas) return;
    const ctx = this.ctx;
    const dpr = window.devicePixelRatio || 1;
    const W = this.canvas.width / dpr;
    const H = this.canvas.height / dpr;

    ctx.save();
    ctx.scale(dpr, dpr);
    ctx.clearRect(0, 0, W, H);

    // 1. Deep Ocean Teal Water
    ctx.fillStyle = '#0a1d27';
    ctx.fillRect(0, 0, W, H);

    // Ocean grid wave lines
    ctx.strokeStyle = 'rgba(0, 229, 255, 0.04)';
    ctx.lineWidth = 1;
    const gridStep = 40 * this.coords.zoom;
    for (let gx = 0; gx < W; gx += gridStep) {
      ctx.beginPath();
      ctx.moveTo(gx, 0);
      ctx.lineTo(gx, H);
      ctx.stroke();
    }
    for (let gy = 0; gy < H; gy += gridStep) {
      ctx.beginPath();
      ctx.moveTo(0, gy);
      ctx.lineTo(W, gy);
      ctx.stroke();
    }

    // 2. Draw Archipelago Landmasses
    this._drawLandmasses(ctx);

    // 3. Draw Street Network
    this._drawRoadNetwork(ctx);

    // 4. Draw City Blocks (Crimson Coral #d82236)
    this._drawCityBlocks(ctx);

    // 5. Draw Bridges
    this._drawBridges(ctx);

    // 6. Draw GPS Route Ribbon (Decision 2: Neon-Cyan Pulsing 0.8s cycle)
    if (this.gpsRoute && this.gpsRoute.length > 1) {
      this._drawGpsRibbon(ctx);
    }

    // 7. Draw POI Blips & Markers
    this._drawPoiMarkers(ctx);

    // 8. Draw Player Pointer Arrow
    this._drawPlayerPointer(ctx);

    // 9. Draw Hairline Crosshairs under Mouse
    this._drawCursorCrosshairs(ctx, W, H);

    ctx.restore();
  }

  _drawLandmasses(ctx) {
    const slabTL = this.coords.worldToCanvas(-135, -135);
    const slabBR = this.coords.worldToCanvas(135, 135);
    const slabW = slabBR.x - slabTL.x;
    const slabH = slabBR.y - slabTL.y;

    if (this.mapImage && this.mapImage.complete && this.mapImage.naturalWidth > 0) {
      // 1. High-resolution reference map image background
      ctx.save();
      ctx.shadowColor = 'rgba(0, 0, 0, 0.75)';
      ctx.shadowBlur = 24;
      ctx.shadowOffsetY = 8;
      ctx.drawImage(this.mapImage, slabTL.x, slabTL.y, slabW, slabH);
      ctx.restore();

      // Glowing outer frame
      ctx.strokeStyle = '#00e5ff';
      ctx.lineWidth = Math.max(1.5, 2.5 * this.coords.zoom);
      ctx.strokeRect(slabTL.x, slabTL.y, slabW, slabH);
    } else {
      // Procedural fallback
      ctx.fillStyle = '#181b22'; // Dark charcoal urban terrain base
      ctx.fillRect(slabTL.x, slabTL.y, slabW, slabH);

      // Stone Retaining Seawall Coping around Diorama Slab Perimeter
      ctx.strokeStyle = '#3e4654';
      ctx.lineWidth = 3;
      ctx.strokeRect(slabTL.x, slabTL.y, slabW, slabH);

      // 2. Eastern Yamuna River Channel (x: [68, 135], z: [-135, 20])
      const riverTL = this.coords.worldToCanvas(68, -135);
      const riverBR = this.coords.worldToCanvas(135, 20);
      ctx.fillStyle = '#0f485e'; // Deep teal river water
      ctx.fillRect(riverTL.x, riverTL.y, riverBR.x - riverTL.x, riverBR.y - riverTL.y);

      // Stone riverfront ghats embankment
      const ghatTL = this.coords.worldToCanvas(64, -135);
      const ghatBR = this.coords.worldToCanvas(68, 20);
      ctx.fillStyle = '#424a56';
      ctx.fillRect(ghatTL.x, ghatTL.y, ghatBR.x - ghatTL.x, ghatBR.y - ghatTL.y);

      // 3. North-West: Jaipur Amber Fort Terracotta Sandstone Courtyard
      const jfTL = this.coords.worldToCanvas(-125, -125);
      const jfBR = this.coords.worldToCanvas(-45, -45);
      ctx.fillStyle = '#3a241e';
      ctx.fillRect(jfTL.x, jfTL.y, jfBR.x - jfTL.x, jfBR.y - jfTL.y);
      ctx.strokeStyle = '#8a4e3b';
      ctx.lineWidth = 2;
      ctx.strokeRect(jfTL.x, jfTL.y, jfBR.x - jfTL.x, jfBR.y - jfTL.y);

      // 4. North-East: Taj Mahal Charbagh Gardens & Marble Promenade
      const tajTL = this.coords.worldToCanvas(48, -125);
      const tajBR = this.coords.worldToCanvas(64, -45);
      ctx.fillStyle = '#153c22'; // Emerald Mughal Charbagh lawn
      ctx.fillRect(tajTL.x, tajTL.y, tajBR.x - tajTL.x, tajBR.y - tajTL.y);

      // 5. South-Center: Central Vista & Rajpath Ceremonial Lawns (z: 15..125)
      const cvTL = this.coords.worldToCanvas(-18, 15);
      const cvBR = this.coords.worldToCanvas(18, 125);
      ctx.fillStyle = '#163820'; // Formal Rajpath lawn strip
      ctx.fillRect(cvTL.x, cvTL.y, cvBR.x - cvTL.x, cvBR.y - cvTL.y);

      // Parallel Linear Reflecting Canals along Central Vista
      const can1TL = this.coords.worldToCanvas(-14, 25);
      const can1BR = this.coords.worldToCanvas(-10, 115);
      ctx.fillStyle = '#20788c';
      ctx.fillRect(can1TL.x, can1TL.y, can1BR.x - can1TL.x, can1BR.y - can1TL.y);

      const can2TL = this.coords.worldToCanvas(10, 25);
      const can2BR = this.coords.worldToCanvas(14, 115);
      ctx.fillRect(can2TL.x, can2TL.y, can2BR.x - can2TL.x, can2BR.y - can2TL.y);

      // 6. South-West: Old Heritage Colonial Quarter (Cobblestone Base)
      const colTL = this.coords.worldToCanvas(-125, 20);
      const colBR = this.coords.worldToCanvas(-35, 125);
      ctx.fillStyle = '#25232a';
      ctx.fillRect(colTL.x, colTL.y, colBR.x - colTL.x, colBR.y - colTL.y);
    }
  }

  _drawRoadNetwork(ctx) {
    const scale = this.coords.baseScale * this.coords.zoom;
    const baseWidth = Math.max(3, 7 * this.coords.zoom);

    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    // 1. Pass 1: Surface Streets (Grey / Charcoal)
    ctx.strokeStyle = '#2b3644';
    ctx.lineWidth = baseWidth;
    for (let i = 0; i < ROAD_EDGES.length; i++) {
      const [uId, vId] = ROAD_EDGES[i];
      const u = ROAD_NODES.find((n) => n.id === uId);
      const v = ROAD_NODES.find((n) => n.id === vId);
      if (u && v && !(u.isHighway && v.isHighway)) {
        const p1 = this.coords.worldToCanvas(u.x, u.z);
        const p2 = this.coords.worldToCanvas(v.x, v.z);
        ctx.beginPath();
        ctx.moveTo(p1.x, p1.y);
        ctx.lineTo(p2.x, p2.y);
        ctx.stroke();
      }
    }

    // 2. Pass 2: Class 1 Rajpath Ceremonial Boulevard (Ivory / White)
    ctx.strokeStyle = '#e2e8f0';
    ctx.lineWidth = baseWidth * 1.35;
    const p1Cv = this.coords.worldToCanvas(0, -125);
    const p2Cv = this.coords.worldToCanvas(0, 125);
    ctx.beginPath();
    ctx.moveTo(p1Cv.x, p1Cv.y);
    ctx.lineTo(p2Cv.x, p2Cv.y);
    ctx.stroke();

    // 3. Pass 3: Class 0 Yamuna River Expressway (High-Speed Gold / Amber with Overpass Shadow)
    ctx.strokeStyle = 'rgba(0, 0, 0, 0.45)';
    ctx.lineWidth = baseWidth * 1.5;
    for (let i = 0; i < ROAD_EDGES.length; i++) {
      const [uId, vId] = ROAD_EDGES[i];
      const u = ROAD_NODES.find((n) => n.id === uId);
      const v = ROAD_NODES.find((n) => n.id === vId);
      if (u && v && u.isHighway && v.isHighway) {
        const p1 = this.coords.worldToCanvas(u.x, u.z);
        const p2 = this.coords.worldToCanvas(v.x, v.z);
        ctx.beginPath();
        ctx.moveTo(p1.x + 2, p1.y + 2);
        ctx.lineTo(p2.x + 2, p2.y + 2);
        ctx.stroke();
      }
    }

    ctx.strokeStyle = '#f59e0b';
    ctx.lineWidth = baseWidth * 1.25;
    for (let i = 0; i < ROAD_EDGES.length; i++) {
      const [uId, vId] = ROAD_EDGES[i];
      const u = ROAD_NODES.find((n) => n.id === uId);
      const v = ROAD_NODES.find((n) => n.id === vId);
      if (u && v && u.isHighway && v.isHighway) {
        const p1 = this.coords.worldToCanvas(u.x, u.z);
        const p2 = this.coords.worldToCanvas(v.x, v.z);
        ctx.beginPath();
        ctx.moveTo(p1.x, p1.y);
        ctx.lineTo(p2.x, p2.y);
        ctx.stroke();
      }
    }

    // Central Chowk Roundabout Ring
    const chowkCenter = this.coords.worldToCanvas(0, 0);
    ctx.strokeStyle = '#2b3644';
    ctx.lineWidth = baseWidth * 1.2;
    ctx.beginPath();
    ctx.arc(chowkCenter.x, chowkCenter.y, 18 * scale, 0, Math.PI * 2);
    ctx.stroke();

    ctx.fillStyle = '#2d8a4e';
    ctx.beginPath();
    ctx.arc(chowkCenter.x, chowkCenter.y, 12 * scale, 0, Math.PI * 2);
    ctx.fill();

    // Victoria Clock Tower Roundabout Ring
    const clockCenter = this.coords.worldToCanvas(-80, 75);
    ctx.strokeStyle = '#2b3644';
    ctx.lineWidth = baseWidth;
    ctx.beginPath();
    ctx.arc(clockCenter.x, clockCenter.y, 12 * scale, 0, Math.PI * 2);
    ctx.stroke();

    ctx.restore();
  }

  _drawCityBlocks(ctx) {
    ctx.save();
    ctx.fillStyle = '#d82236'; // Grand Theft Argon Vibrant Crimson Coral Blocks!
    ctx.strokeStyle = '#05080c';
    ctx.lineWidth = 1.5;

    for (let i = 0; i < DEFAULT_CITY_BLOCKS.length; i++) {
      const b = DEFAULT_CITY_BLOCKS[i];
      const tl = this.coords.worldToCanvas(b.x - b.w * 0.5, b.z - b.d * 0.5);
      const br = this.coords.worldToCanvas(b.x + b.w * 0.5, b.z + b.d * 0.5);
      const w = br.x - tl.x;
      const h = br.y - tl.y;

      if (w > 2 && h > 2) {
        ctx.fillRect(tl.x, tl.y, w, h);
        ctx.strokeRect(tl.x, tl.y, w, h);
      }
    }
    ctx.restore();
  }

  _drawBridges(ctx) {
    ctx.save();
    ctx.fillStyle = '#3a4754';
    ctx.strokeStyle = '#00e5ff';
    ctx.lineWidth = 1.2;

    for (let i = 0; i < DEFAULT_BRIDGES.length; i++) {
      const b = DEFAULT_BRIDGES[i];
      const tl = this.coords.worldToCanvas(b.x - b.w * 0.5, b.z - b.d * 0.5);
      const br = this.coords.worldToCanvas(b.x + b.w * 0.5, b.z + b.d * 0.5);
      const bw = br.x - tl.x;
      const bh = br.y - tl.y;

      ctx.fillRect(tl.x, tl.y, bw, bh);
      ctx.strokeRect(tl.x, tl.y, bw, bh);
    }
    ctx.restore();
  }

  /**
   * Decision 2: Neon-Cyan Pulsing Ribbons (0.8s cycle, width 5px with glow)
   */
  _drawGpsRibbon(ctx) {
    const pulse = 0.6 + 0.4 * Math.sin(this.animTime * 7.85); // 0.8s period = 2*PI/0.8 ≈ 7.85
    const pts = this.gpsRoute.map((p) => this.coords.worldToCanvas(p.x, p.z));

    ctx.save();
    // 1. Outer Neon Cyan Glow
    ctx.strokeStyle = `rgba(0, 229, 255, ${pulse * 0.4})`;
    ctx.lineWidth = Math.max(6, 11 * this.coords.zoom);
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.shadowColor = '#00e5ff';
    ctx.shadowBlur = 12;

    ctx.beginPath();
    ctx.moveTo(pts[0].x, pts[0].y);
    for (let i = 1; i < pts.length; i++) {
      ctx.lineTo(pts[i].x, pts[i].y);
    }
    ctx.stroke();

    // 2. Core Pulsing Neon Ribbon
    ctx.strokeStyle = `rgba(0, 229, 255, ${pulse})`;
    ctx.lineWidth = Math.max(3.5, 5.5 * this.coords.zoom);
    ctx.shadowBlur = 0;
    ctx.stroke();

    // 3. Directional Flow Chevrons along Route
    const chevronOffset = (this.animTime * 60) % 30;
    ctx.fillStyle = '#ffffff';
    for (let i = 0; i < pts.length - 1; i++) {
      const p1 = pts[i];
      const p2 = pts[i + 1];
      const segLen = Math.hypot(p2.x - p1.x, p2.y - p1.y);
      if (segLen > 24) {
        const angle = Math.atan2(p2.y - p1.y, p2.x - p1.x);
        for (let d = chevronOffset; d < segLen - 12; d += 40) {
          const cx = p1.x + Math.cos(angle) * d;
          const cy = p1.y + Math.sin(angle) * d;
          ctx.save();
          ctx.translate(cx, cy);
          ctx.rotate(angle);
          ctx.beginPath();
          ctx.moveTo(-4, -3);
          ctx.lineTo(2, 0);
          ctx.lineTo(-4, 3);
          ctx.strokeStyle = '#ffffff';
          ctx.lineWidth = 1.8;
          ctx.stroke();
          ctx.restore();
        }
      }
    }

    ctx.restore();
  }

  _drawPoiMarkers(ctx) {
    const f = this.activeFilter;

    // GTA Bharat Major Landmarks
    const BHARAT_LANDMARKS = [
      { x: 75,  z: -85, label: 'Taj Mahal',             glyph: '🏛️', color: '#ffffff' },
      { x: 42,  z: -45, label: 'Antilia Luxury Tower',  glyph: '🏢', color: '#00e5ff' },
      { x: -75, z: -75, label: 'Jaipur Palace / Fort',  glyph: '🏰', color: '#ff7043' },
      { x: 0,   z: 75,  label: 'India Gate',            glyph: '⛩️', color: '#ffd54f' },
      { x: -80, z: 75,  label: 'Old Heritage Quarter',  glyph: '🕰️', color: '#ab47bc' },
      { x: 88,  z: -30, label: 'Expressway Bridge',     glyph: '🌉', color: '#42a5f5' },
      { x: 0,   z: 0,   label: 'Central Chowk Bazaar',  glyph: '🎪', color: '#ff4081' },
    ];

    if (f === 'all' || f === 'landmarks') {
      BHARAT_LANDMARKS.forEach((lm) => {
        const pt = this.coords.worldToCanvas(lm.x, lm.z);
        this._drawLandmarkIcon(ctx, pt.x, pt.y, lm.label, lm.glyph, lm.color);
      });
    }

    // 1. Safehouses (Yellow House - Map Legend)
    if (f === 'all' || f === 'safehouses') {
      DEFAULT_POIS.safehouses.forEach((sh) => {
        const pt = this.coords.worldToCanvas(sh.x, sh.z);
        this._drawHouseIcon(ctx, pt.x, pt.y, sh.label);
      });
    }

    // 2. Checkpoints (Red Circle - Map Legend)
    if (f === 'all' || f === 'checkpoints') {
      (DEFAULT_POIS.checkpoints || []).forEach((cp) => {
        const pt = this.coords.worldToCanvas(cp.x, cp.z);
        this._drawCheckpointIcon(ctx, pt.x, pt.y, cp.label);
      });
    }

    // 3. Save Points (Blue Triangle - Map Legend)
    if (f === 'all' || f === 'savepoints') {
      (DEFAULT_POIS.savePoints || []).forEach((sp) => {
        const pt = this.coords.worldToCanvas(sp.x, sp.z);
        this._drawSavePointIcon(ctx, pt.x, pt.y, sp.label);
      });
    }

    // Gas Stations / Pay 'n' Spray
    if (f === 'all' || f === 'gas') {
      (DEFAULT_POIS.gasStations || []).forEach((gs) => {
        const pt = this.coords.worldToCanvas(gs.x, gs.z);
        this._drawGasIcon(ctx, pt.x, pt.y, gs.label);
      });
    }

    // Contraband Dealers
    if (f === 'all' || f === 'dealers') {
      (DEFAULT_POIS.dealers || []).forEach((dl) => {
        const pt = this.coords.worldToCanvas(dl.x, dl.z);
        this._drawDealerIcon(ctx, pt.x, pt.y, dl.label);
      });
    }

    // Rampages
    if (f === 'all' || f === 'rampages') {
      (DEFAULT_POIS.rampages || []).forEach((rp) => {
        const pt = this.coords.worldToCanvas(rp.x, rp.z);
        this._drawRampageIcon(ctx, pt.x, pt.y, rp.label);
      });
    }

    // Waypoint Blip
    if (this.activeWaypoint) {
      const pt = this.coords.worldToCanvas(this.activeWaypoint.x, this.activeWaypoint.z);
      this._drawWaypointMarker(ctx, pt.x, pt.y, this.activeWaypoint.label);
    }
  }

  _drawLandmarkIcon(ctx, x, y, label, glyph, accentColor = '#00f0ff') {
    ctx.save();
    // Glowing outer ring
    ctx.shadowColor = accentColor;
    ctx.shadowBlur = 8;
    ctx.fillStyle = '#0b1016';
    ctx.beginPath();
    ctx.arc(x, y, 11, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = accentColor;
    ctx.lineWidth = 2.2;
    ctx.stroke();
    ctx.shadowBlur = 0;

    // Glyph / Emoji symbol
    ctx.font = '11px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(glyph, x, y + 1);

    // Label pill if zoomed in or medium zoom
    if (this.coords.zoom >= 0.75) {
      ctx.font = 'bold 10px "Inter", -apple-system, sans-serif';
      const tw = ctx.measureText(label).width;
      const lx = x;
      const ly = y + 18;

      ctx.fillStyle = 'rgba(5, 8, 14, 0.88)';
      ctx.strokeStyle = accentColor;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.roundRect(lx - tw * 0.5 - 5, ly - 7, tw + 10, 15, 3);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = '#ffffff';
      ctx.fillText(label, lx, ly);
    }
    ctx.restore();
  }

  _drawHouseIcon(ctx, x, y, label) {
    ctx.save();
    ctx.fillStyle = '#ffd600'; // Yellow Safehouse matching Map Legend!
    ctx.beginPath();
    ctx.arc(x, y, 9, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#05080c';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.fillStyle = '#05080c';
    ctx.beginPath();
    ctx.moveTo(x, y - 5);
    ctx.lineTo(x + 5, y);
    ctx.lineTo(x + 3, y);
    ctx.lineTo(x + 3, y + 4);
    ctx.lineTo(x - 3, y + 4);
    ctx.lineTo(x - 3, y);
    ctx.lineTo(x - 5, y);
    ctx.closePath();
    ctx.fill();

    if (this.coords.zoom > 0.8) {
      ctx.font = '700 8px "Space Mono", monospace';
      ctx.fillStyle = '#ffd600';
      ctx.fillText(label, x + 12, y + 3);
    }
    ctx.restore();
  }

  _drawCheckpointIcon(ctx, x, y, label) {
    ctx.save();
    ctx.fillStyle = '#ef4444'; // Red Checkpoint matching Map Legend!
    ctx.beginPath();
    ctx.arc(x, y, 9, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#05080c';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Inner white dot
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(x, y, 3, 0, Math.PI * 2);
    ctx.fill();

    if (this.coords.zoom > 0.8) {
      ctx.font = '700 8px "Space Mono", monospace';
      ctx.fillStyle = '#ef4444';
      ctx.fillText(label, x + 12, y + 3);
    }
    ctx.restore();
  }

  _drawSavePointIcon(ctx, x, y, label) {
    ctx.save();
    ctx.fillStyle = '#3b82f6'; // Blue Save Point triangle matching Map Legend!
    ctx.beginPath();
    ctx.arc(x, y, 9, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#05080c';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Inner white triangle
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.moveTo(x, y - 5);
    ctx.lineTo(x + 4.5, y + 3.5);
    ctx.lineTo(x - 4.5, y + 3.5);
    ctx.closePath();
    ctx.fill();

    if (this.coords.zoom > 0.8) {
      ctx.font = '700 8px "Space Mono", monospace';
      ctx.fillStyle = '#3b82f6';
      ctx.fillText(label, x + 12, y + 3);
    }
    ctx.restore();
  }

  _drawGasIcon(ctx, x, y, label) {
    ctx.save();
    ctx.fillStyle = '#00f6ff';
    ctx.beginPath();
    ctx.arc(x, y, 8, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#05080c';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.fillStyle = '#05080c';
    ctx.fillRect(x - 3, y - 4, 6, 8);

    if (this.coords.zoom > 0.8) {
      ctx.font = '700 8px "Space Mono", monospace';
      ctx.fillStyle = '#00f6ff';
      ctx.fillText(label, x + 12, y + 3);
    }
    ctx.restore();
  }

  _drawDealerIcon(ctx, x, y, label) {
    ctx.save();
    ctx.fillStyle = '#ffaa00';
    ctx.beginPath();
    ctx.arc(x, y, 8, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#05080c';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.font = '900 9px "Arial Black", sans-serif';
    ctx.fillStyle = '#05080c';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('$', x, y + 1);

    if (this.coords.zoom > 0.8) {
      ctx.font = '700 8px "Space Mono", monospace';
      ctx.fillStyle = '#ffaa00';
      ctx.textAlign = 'left';
      ctx.fillText(label, x + 12, y + 3);
    }
    ctx.restore();
  }

  _drawRampageIcon(ctx, x, y, label) {
    ctx.save();
    ctx.fillStyle = '#ff006e';
    ctx.beginPath();
    ctx.arc(x, y, 9, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#05080c';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.font = '900 9px "Arial Black", sans-serif';
    ctx.fillStyle = '#ffffff';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('☠', x, y);

    if (this.coords.zoom > 0.8) {
      ctx.font = '700 8px "Space Mono", monospace';
      ctx.fillStyle = '#ff006e';
      ctx.textAlign = 'left';
      ctx.fillText(label, x + 12, y + 3);
    }
    ctx.restore();
  }

  _drawWaypointMarker(ctx, x, y, label) {
    const pulse = 0.5 + 0.5 * Math.sin(this.animTime * 8);
    ctx.save();

    // Pulsing target ring
    ctx.beginPath();
    ctx.arc(x, y, 14 + pulse * 6, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(0, 229, 255, ${0.4 + pulse * 0.5})`;
    ctx.lineWidth = 2;
    ctx.stroke();

    // Solid core diamond
    ctx.fillStyle = '#00e5ff';
    ctx.beginPath();
    ctx.moveTo(x, y - 10);
    ctx.lineTo(x + 8, y);
    ctx.lineTo(x, y + 10);
    ctx.lineTo(x - 8, y);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = '#05080c';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.font = '700 9px "Space Mono", monospace';
    ctx.fillStyle = '#00e5ff';
    ctx.fillText(label, x + 16, y + 3);
    ctx.restore();
  }

  _drawPlayerPointer(ctx) {
    const pt = this.coords.worldToCanvas(this.playerX, this.playerZ);

    ctx.save();
    ctx.translate(pt.x, pt.y);
    ctx.rotate(this.playerHeading);

    // Player radar cone
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.arc(0, 0, 36, -Math.PI * 0.65, -Math.PI * 0.35);
    ctx.closePath();
    ctx.fillStyle = 'rgba(255, 42, 133, 0.15)';
    ctx.fill();

    // Player triangular arrow matching Map Legend (Pink)
    ctx.beginPath();
    ctx.moveTo(0, -14);
    ctx.lineTo(9, 10);
    ctx.lineTo(0, 5);
    ctx.lineTo(-9, 10);
    ctx.closePath();

    ctx.fillStyle = '#ff2a85'; // Authentic Pink Player blip
    ctx.fill();
    ctx.strokeStyle = '#05080c';
    ctx.lineWidth = 3;
    ctx.stroke();

    // Inner bright white directional spine
    ctx.beginPath();
    ctx.moveTo(0, -9);
    ctx.lineTo(4, 5);
    ctx.lineTo(0, 2.5);
    ctx.lineTo(-4, 5);
    ctx.closePath();
    ctx.fillStyle = '#ffffff';
    ctx.fill();

    ctx.restore();
  }

  _drawCursorCrosshairs(ctx, W, H) {
    if (!this.isMouseInside) return;

    ctx.save();
    ctx.strokeStyle = 'rgba(255, 214, 10, 0.45)'; // Subtle golden hairline
    ctx.lineWidth = 1;
    ctx.setLineDash([4, 4]);

    // Horizontal
    ctx.beginPath();
    ctx.moveTo(0, this.mouseCanvasY);
    ctx.lineTo(W, this.mouseCanvasY);
    ctx.stroke();

    // Vertical
    ctx.beginPath();
    ctx.moveTo(this.mouseCanvasX, 0);
    ctx.lineTo(this.mouseCanvasX, H);
    ctx.stroke();

    ctx.restore();
  }
}
