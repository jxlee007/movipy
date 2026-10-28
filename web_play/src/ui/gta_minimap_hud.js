/**
 * Grand Theft Argon - Modular GTA San Andreas Minimap HUD Component (GTAMinimapHUD)
 * 
 * Inspired by San Andreas Unity (MiniMap.cs, MapWindow.cs, HUD.cs)
 * 
 * Production-ready, zero-allocation 2D Canvas component that provides:
 * 1. Circular Masking & Viewport:
 *    - Strict circular clipping path (default radius 95px, padding 24px) in the bottom-left screen quadrant.
 * 2. Analytical Affine Matrix Transformation Pipeline:
 *    - Matrix transforms centered precisely on incoming (playerX, playerZ) vectors:
 *        a = zoom * cos(theta),  b = zoom * sin(theta)
 *        c = -zoom * sin(theta), d = zoom * cos(theta)
 *        e = cx - zoom * (px * cos(theta) - pz * sin(theta))
 *        f = cy - zoom * (px * sin(theta) + pz * cos(theta))
 *      where theta = -cameraYaw.
 *    - Mathematically synchronizes world space coordinates [-135, 135] with the 1024x571 map texture
 *      and eliminates coordinate drift between HUD radar and the fullscreen strategic overview.
 * 3. Dynamic Speed Zoom:
 *    - Dynamic zoom scaling based on vehicle velocity: highly magnified view when stationary/walking (1.45x),
 *      smoothly zooming outward at high speeds (0.88x) to expose upcoming turns and intersections.
 * 4. Coordinate-Aligned Blip Edge Clamping (Crucial GTA Paradigm):
 *    - Safe Houses (Yellow House #ffd600)
 *    - Checkpoints (Red Circle #ef4444)
 *    - Save Points (Blue Triangle #3b82f6)
 *    - GPS Waypoints (Cyan Diamond #00e5ff)
 *    - When outside the radar radius, blips are projected and clamped along the interior perimeter (radius - 12px),
 *      rendered completely upright in screen space, acting as directional navigation beacons.
 * 5. Interactive Click-to-Fullscreen Toggle:
 *    - Mouse click listener targeting the radar circle triggers FullMapWindow expansion with smooth 300ms transition.
 * 6. Zero-Allocation at 60 FPS:
 *    - Pre-allocated math objects and coordinate pools to eliminate garbage collection frame stutter.
 *    - Offscreen cached map canvas source texture for zero-stall blitting.
 */

export const DEFAULT_MINIMAP_POIS = {
  safehouses: [
    { x: 42, z: -45, label: 'Antilia Sky Penthouse' },
    { x: -75, z: -75, label: 'Jaipur Palace Suite' },
    { x: -80, z: 75, label: 'Colonial Heritage Haveli' },
  ],
  checkpoints: [
    { x: 0, z: 75, label: 'India Gate Checkpoint' },
    { x: 88, z: -30, label: 'Yamuna Expressway Toll' },
    { x: 0, z: 0, label: 'Central Chowk Checkpoint' },
    { x: 0, z: -120, label: 'North Gate Checkpoint' },
  ],
  savePoints: [
    { x: 75, z: -85, label: 'Taj Mahal River Walk' },
    { x: 0, z: 50, label: 'Secretariat Plaza' },
    { x: -80, z: 30, label: 'Old Mint Save Point' },
    { x: -115, z: 75, label: 'Customs House Pier' },
  ],
};

export class GTAMinimapHUD {
  /**
   * @param {Object} options
   * @param {CanvasRenderingContext2D} [options.ctx] - Target 2D canvas context (#vc-comic-hud-canvas)
   * @param {HTMLCanvasElement} [options.canvas] - Target HUD canvas DOM element
   * @param {Object} [options.fullMapWindow] - Instance of FullMapWindow for fullscreen toggle
   * @param {Object} [options.coords] - Optional coordinate converter reference (WorldMapCoordinates)
   * @param {HTMLImageElement|string} [options.mapTexture] - Image instance or URL for world map
   * @param {Object} [options.pois] - Object containing safehouses, checkpoints, savePoints
   * @param {Object} [options.worldBounds] - World bounding box { minX: -135, maxX: 135, minZ: -135, maxZ: 135 }
   * @param {number} [options.radius=95] - Minimap circular radius in CSS pixels
   * @param {number} [options.offsetX=24] - Margin from left screen edge in CSS pixels
   * @param {number} [options.offsetY=24] - Margin from bottom screen edge in CSS pixels
   * @param {number} [options.zoomNear=1.45] - Zoom multiplier when stationary
   * @param {number} [options.zoomFar=0.88] - Zoom multiplier at maximum speed
   * @param {Function} [options.onToggleFullMap] - Optional callback fired when radar is clicked
   */
  constructor(options = {}) {
    this.options = options;
    this.canvas = options.canvas || (typeof document !== 'undefined' ? document.getElementById('vc-comic-hud-canvas') : null);
    this.ctx = options.ctx || (this.canvas ? this.canvas.getContext('2d') : null);
    this.fullMapWindow = options.fullMapWindow || null;
    this.coords = options.coords || options.coordinateConverter || null;
    this.onToggleFullMap = options.onToggleFullMap || null;

    // Layout configuration (Bottom-Left Quadrant, Radius: 95px, Padding: 24px)
    this.radius = options.radius !== undefined ? options.radius : 95;
    this.diameter = this.radius * 2;
    this.offsetX = options.offsetX !== undefined ? options.offsetX : 24;
    this.offsetY = options.offsetY !== undefined ? options.offsetY : 24;

    // World coordinate space boundaries (Default: GTA Bharat [-135, 135])
    this.worldBounds = options.worldBounds || {
      minX: -135,
      maxX: 135,
      minZ: -135,
      maxZ: 135,
    };
    this.worldWidth = this.worldBounds.maxX - this.worldBounds.minX;
    this.worldDepth = this.worldBounds.maxZ - this.worldBounds.minZ;

    // POI registry
    this.pois = options.pois || DEFAULT_MINIMAP_POIS;

    // Dynamic Zoom parameters (San Andreas inspired)
    // At 0 m/s (foot/stopped): zoomScale = 1.45 (close-up detailed streets)
    // At 35+ m/s (high speed car/plane): zoomScale = 0.88 (wide intersection preview)
    this.zoomNear = options.zoomNear !== undefined ? options.zoomNear : 1.45;
    this.zoomFar = options.zoomFar !== undefined ? options.zoomFar : 0.88;
    this.maxSpeedForZoom = options.maxSpeedForZoom || 35.0;
    this.currentZoom = this.zoomNear;

    // Telemetry state
    this.playerX = 0;
    this.playerZ = 0;
    this.currentSpeed = 0;
    this.playerHeading = 0;
    this.cameraYaw = 0;
    this.health = 100;
    this.maxHealth = 100;
    this.armor = 100;
    this.maxArmor = 100;
    this.activeWaypoint = null;

    // Pre-allocated Analytical Affine Transformation Matrix:
    // [ a  c  e ]
    // [ b  d  f ]
    // [ 0  0  1 ]
    this._matrix = {
      a: 1.0,
      b: 0.0,
      c: 0.0,
      d: 1.0,
      e: 0.0,
      f: 0.0,
    };

    // Pre-allocated math caches to eliminate GC allocations inside 60 FPS loop
    this._screenPos = { cx: this.offsetX + this.radius, cy: this.offsetY + this.radius };
    this._blipProj = { x: 0, y: 0, clamped: false, dist: 0, angle: 0 };
    this._worldPos = { x: 0, z: 0 };

    // Offscreen cached source texture
    this.mapImage = null;
    this._offscreenCanvas = null;
    this._offscreenCtx = null;
    this._isTextureReady = false;

    this._initMapTexture(options.mapTexture);
    this._bindClickEventListener();
  }

  // ============================================================================
  // ASSET ISOLATION & OFFSCREEN CACHING
  // ============================================================================

  _initMapTexture(source) {
    if (typeof Image === 'undefined') return;

    if (source instanceof Image) {
      this.mapImage = source;
      if (this.mapImage.complete && this.mapImage.naturalWidth > 0) {
        this._buildOffscreenCache();
      } else {
        this.mapImage.addEventListener('load', () => this._buildOffscreenCache());
      }
    } else {
      const img = new Image();
      img.src = typeof source === 'string' ? source : '/assets/images/gta_bharat_map.jpg';
      img.onload = () => {
        this.mapImage = img;
        this._buildOffscreenCache();
      };
      img.onerror = () => {
        this.mapImage = null;
        this._isTextureReady = false;
      };
    }
  }

  _buildOffscreenCache() {
    if (!this.mapImage || typeof document === 'undefined') return;

    const w = this.mapImage.naturalWidth || 1024;
    const h = this.mapImage.naturalHeight || 571;

    this._offscreenCanvas = document.createElement('canvas');
    this._offscreenCanvas.width = w;
    this._offscreenCanvas.height = h;
    this._offscreenCtx = this._offscreenCanvas.getContext('2d');

    if (this._offscreenCtx) {
      this._offscreenCtx.drawImage(this.mapImage, 0, 0, w, h);
      this._isTextureReady = true;
    }
  }

  // ============================================================================
  // ANALYTICAL AFFINE TRANSFORMATION MATRIX PIPELINE
  // ============================================================================

  /**
   * Computes the analytical 2D affine transformation matrix:
   *   a = zoom * cos(theta),  b = zoom * sin(theta)
   *   c = -zoom * sin(theta), d = zoom * cos(theta)
   *   e = cx - zoom * (px * cos(theta) - pz * sin(theta))
   *   f = cy - zoom * (px * sin(theta) + pz * cos(theta))
   * where theta = -cameraYaw.
   *
   * Maps world space [-135, 135] directly into circular radar pixel space.
   */
  _updateMatrix(cx, cy, customZoom = null) {
    const theta = -this.cameraYaw;
    const cos = Math.cos(theta);
    const sin = Math.sin(theta);
    const zoom = customZoom !== null ? customZoom : this.currentZoom;
    const px = this.playerX;
    const pz = this.playerZ;

    const a = zoom * cos;
    const b = zoom * sin;
    const c = -zoom * sin;
    const d = zoom * cos;
    const e = cx - zoom * (px * cos - pz * sin);
    const f = cy - zoom * (px * sin + pz * cos);

    this._matrix.a = a;
    this._matrix.b = b;
    this._matrix.c = c;
    this._matrix.d = d;
    this._matrix.e = e;
    this._matrix.f = f;
  }

  /**
   * Forward projects world coordinate (wx, wz) to screen pixel coordinates.
   * @param {number} wx - World X
   * @param {number} wz - World Z
   * @returns {{ x: number, y: number }}
   */
  worldToRadarScreen(wx, wz) {
    const m = this._matrix;
    return {
      x: m.a * wx + m.c * wz + m.e,
      y: m.b * wx + m.d * wz + m.f,
    };
  }

  /**
   * Projects a screen pixel coordinate (sx, sy) back to world coordinates using inverse matrix.
   * @param {number} sx - Screen pixel X
   * @param {number} sy - Screen pixel Y
   * @returns {{ x: number, z: number }}
   */
  radarScreenToWorld(sx, sy) {
    const m = this._matrix;
    const det = m.a * m.d - m.b * m.c;
    if (Math.abs(det) < 0.000001) return { x: 0, z: 0 };
    const invDet = 1.0 / det;
    const dx = sx - m.e;
    const dy = sy - m.f;
    return {
      x: (m.d * dx - m.c * dy) * invDet,
      z: (-m.b * dx + m.a * dy) * invDet,
    };
  }

  // ============================================================================
  // FULL SCREEN OVERLAY STATE TOGGLE
  // ============================================================================

  _bindClickEventListener() {
    if (typeof window === 'undefined') return;

    this._clickHandler = (e) => {
      if (!this.canvas) return;

      const rect = this.canvas.getBoundingClientRect();
      const clickX = e.clientX - rect.left;
      const clickY = e.clientY - rect.top;

      // Calculate distance from circular radar center
      const dx = clickX - this._screenPos.cx;
      const dy = clickY - this._screenPos.cy;
      const distSq = dx * dx + dy * dy;

      // If clicked inside the circular radar radius
      if (distSq <= this.radius * this.radius) {
        if (typeof e.preventDefault === 'function') e.preventDefault();
        if (typeof e.stopPropagation === 'function') e.stopPropagation();
        this.toggleFullMap();
      }
    };

    if (this.canvas) {
      this.canvas.addEventListener('click', this._clickHandler);
    } else {
      window.addEventListener('click', this._clickHandler);
    }
  }

  /**
   * Toggles the Full Tactical Map Window fullscreen state
   */
  toggleFullMap() {
    const origin = {
      originX: this._screenPos.cx,
      originY: this._screenPos.cy,
      radius: this.radius,
    };

    if (this.fullMapWindow) {
      if (typeof this.fullMapWindow.toggle === 'function') {
        this.fullMapWindow.toggle(origin);
      } else if (typeof this.fullMapWindow.open === 'function') {
        if (this.fullMapWindow.isOpen) {
          this.fullMapWindow.close?.();
        } else {
          this.fullMapWindow.open(origin);
        }
      }
    }

    if (typeof this.onToggleFullMap === 'function') {
      this.onToggleFullMap(origin);
    }
  }

  // ============================================================================
  // PUBLIC UPDATE HOOK
  // ============================================================================

  /**
   * Primary interface executed directly inside main step(dt, renderFrame) loop.
   *
   * @param {number} playerX - World X coordinate of player
   * @param {number} playerZ - World Z coordinate of player
   * @param {number} currentVehicleSpeed - Speed in m/s (or velocity magnitude)
   * @param {Object} [extraState] - Optional heading, cameraYaw, health, armor, waypoint, pois, autoRender
   */
  update(playerX, playerZ, currentVehicleSpeed = 0, extraState = {}) {
    this.playerX = Number(playerX) || 0;
    this.playerZ = Number(playerZ) || 0;
    this.currentSpeed = Math.max(0, Number(currentVehicleSpeed) || 0);

    if (typeof extraState.heading === 'number') this.playerHeading = extraState.heading;
    if (typeof extraState.cameraYaw === 'number') this.cameraYaw = extraState.cameraYaw;
    if (typeof extraState.health === 'number') this.health = extraState.health;
    if (typeof extraState.maxHealth === 'number') this.maxHealth = extraState.maxHealth;
    if (typeof extraState.armor === 'number') this.armor = extraState.armor;
    if (typeof extraState.maxArmor === 'number') this.maxArmor = extraState.maxArmor;
    if (extraState.waypoint !== undefined) this.activeWaypoint = extraState.waypoint;
    if (extraState.pois) this.pois = extraState.pois;

    // Dynamic speed zoom: when driving fast, zoom out (smaller scale = more road visible)
    const speedRatio = Math.min(1.0, this.currentSpeed / this.maxSpeedForZoom);
    this.currentZoom = this.zoomNear - speedRatio * (this.zoomNear - this.zoomFar);

    // Refresh context and canvas dimensions if needed
    if (!this.ctx && this.canvas) {
      this.ctx = this.canvas.getContext('2d');
    }

    const canvasH = this.canvas ? this.canvas.height : (typeof window !== 'undefined' ? window.innerHeight : 720);
    const dpr = typeof window !== 'undefined' ? (window.devicePixelRatio || 1) : 1;
    const displayH = this.canvas?.clientHeight || (canvasH / dpr) || 720;

    const cx = this.offsetX + this.radius;
    const cy = displayH - this.offsetY - this.radius;
    this._screenPos.cx = cx;
    this._screenPos.cy = cy;

    // Update affine matrix parameters
    this._updateMatrix(cx, cy);

    // Render if canvas context is available and autoRender is not explicitly false
    if (this.ctx && extraState.autoRender !== false) {
      this.render();
    }
  }

  // ============================================================================
  // CIRCULAR RADAR MATH & RENDERING PIPELINE
  // ============================================================================

  /**
   * Renders the complete circular minimap HUD:
   * 1. Circular Viewport Masking
   * 2. Analytical Affine Map Texture Transformation
   * 3. Forward Projected & Edge-Clamped Blips (Upright in Screen Space)
   * 4. Comic Outer Frame, Health/Armor Arcs & North Compass Pointer
   * 5. Center Directional Player Arrow
   *
   * @param {CanvasRenderingContext2D} [targetCtx] - Optional context override
   * @param {number} [customW] - Optional display width override
   * @param {number} [customH] - Optional display height override
   */
  render(targetCtx = null, customW = null, customH = null) {
    const ctx = targetCtx || this.ctx;
    if (!ctx) return;

    const displayW = customW || this.canvas?.clientWidth || (this.canvas ? this.canvas.width : 1280);
    const displayH = customH || this.canvas?.clientHeight || (this.canvas ? this.canvas.height : 720);

    const cx = this.offsetX + this.radius;
    const cy = displayH - this.offsetY - this.radius;
    this._screenPos.cx = cx;
    this._screenPos.cy = cy;

    // Keep matrix synchronized with screen center
    this._updateMatrix(cx, cy);

    const innerRadius = this.radius - 5;
    const clampRadius = innerRadius - 12;

    ctx.save();

    // 1. Circular Masking & Viewport
    ctx.beginPath();
    ctx.arc(cx, cy, innerRadius, 0, Math.PI * 2);
    ctx.clip();

    // Deep ocean/teal base background
    ctx.fillStyle = '#103244';
    ctx.fillRect(cx - this.radius, cy - this.radius, this.diameter, this.diameter);

    // 2. Transformed Map Asset Surface via Analytical Affine Matrix
    ctx.save();
    const m = this._matrix;
    ctx.transform(m.a, m.b, m.c, m.d, m.e, m.f);

    const textureSource = this._offscreenCanvas || this.mapImage;
    if (this._isTextureReady && textureSource) {
      // Blit world map texture directly to physical world coordinates [-135, -135, 270, 270]
      ctx.drawImage(
        textureSource,
        this.worldBounds.minX,
        this.worldBounds.minZ,
        this.worldWidth,
        this.worldDepth
      );
    } else {
      // Procedural diorama fallback in world coordinates
      ctx.fillStyle = '#22252c';
      ctx.fillRect(this.worldBounds.minX, this.worldBounds.minZ, this.worldWidth, this.worldDepth);
      // River channel
      ctx.fillStyle = '#0f485e';
      ctx.fillRect(68, -135, 67, 155);
      // Rajpath ceremonial axis
      ctx.fillStyle = '#163820';
      ctx.fillRect(-18, 15, 36, 110);
    }
    ctx.restore(); // End transformed map surface (returns to screen pixel coordinates)

    // 3. Render In-Bounds and Edge-Clamped POI Blips (Drawn Upright in Screen Space)
    this._drawPoiBlips(ctx, cx, cy, clampRadius);

    ctx.restore(); // End circular clip

    // 4. Render Outer Ring Frame, Health/Armor Arcs & North Compass Pointer
    this._drawRadarFrame(ctx, cx, cy);

    // 5. Render Center Player Arrow
    this._drawPlayerArrow(ctx, cx, cy);
  }

  // ============================================================================
  // POI / BLIP CLAMPING CALCULATIONS
  // ============================================================================

  /**
   * Projects a world coordinate (wx, wz) into circular radar space using the affine matrix.
   * If the marker lies outside maxRadius, clamps it directly to the interior perimeter.
   * Zero allocation: returns mutated this._blipProj.
   *
   * @param {number} wx - World X
   * @param {number} wz - World Z
   * @param {number} cx - Radar center X
   * @param {number} cy - Radar center Y
   * @param {number} maxRadius - Maximum radius before perimeter clamping
   * @param {number} [customZoom] - Optional zoom override
   * @returns {{ x: number, y: number, clamped: boolean, dist: number, angle: number }}
   */
  _projectAndClampBlip(wx, wz, cx, cy, maxRadius, customZoom = null) {
    let screenX;
    let screenY;

    if (customZoom !== null && Math.abs(customZoom - this.currentZoom) > 0.0001) {
      const theta = -this.cameraYaw;
      const cos = Math.cos(theta);
      const sin = Math.sin(theta);
      const a = customZoom * cos;
      const b = customZoom * sin;
      const c = -customZoom * sin;
      const d = customZoom * cos;
      const e = cx - customZoom * (this.playerX * cos - this.playerZ * sin);
      const f = cy - customZoom * (this.playerX * sin + this.playerZ * cos);
      screenX = a * wx + c * wz + e;
      screenY = b * wx + d * wz + f;
    } else {
      const m = this._matrix;
      screenX = m.a * wx + m.c * wz + m.e;
      screenY = m.b * wx + m.d * wz + m.f;
    }

    const dx = screenX - cx;
    const dy = screenY - cy;
    const dist = Math.hypot(dx, dy);
    const clamped = dist > maxRadius;

    if (clamped && dist > 0.0001) {
      const scale = maxRadius / dist;
      this._blipProj.x = cx + dx * scale;
      this._blipProj.y = cy + dy * scale;
    } else {
      this._blipProj.x = screenX;
      this._blipProj.y = screenY;
    }

    this._blipProj.clamped = clamped;
    this._blipProj.dist = dist;
    this._blipProj.angle = Math.atan2(dy, dx);

    return this._blipProj;
  }

  _drawPoiBlips(ctx, cx, cy, clampRadius) {
    const pois = this.pois || {};

    // 1. Safe Houses (Yellow House Icon - #ffd600)
    const safehouses = pois.safehouses || [];
    for (let i = 0; i < safehouses.length; i++) {
      const sh = safehouses[i];
      const p = this._projectAndClampBlip(sh.x, sh.z, cx, cy, clampRadius);
      this._drawSafehouseBlip(ctx, p.x, p.y, p.clamped);
    }

    // 2. Checkpoints (Red Circle Icon - #ef4444)
    const checkpoints = pois.checkpoints || [];
    for (let i = 0; i < checkpoints.length; i++) {
      const cp = checkpoints[i];
      const p = this._projectAndClampBlip(cp.x, cp.z, cx, cy, clampRadius);
      this._drawCheckpointBlip(ctx, p.x, p.y, p.clamped);
    }

    // 3. Save Points (Blue Triangle Icon - #3b82f6)
    const savePoints = pois.savePoints || [];
    for (let i = 0; i < savePoints.length; i++) {
      const sp = savePoints[i];
      const p = this._projectAndClampBlip(sp.x, sp.z, cx, cy, clampRadius);
      this._drawSavePointBlip(ctx, p.x, p.y, p.clamped);
    }

    // 4. GPS Waypoint (Cyan Diamond - #00e5ff)
    if (this.activeWaypoint) {
      const wp = this.activeWaypoint;
      const p = this._projectAndClampBlip(wp.x, wp.z, cx, cy, clampRadius);
      this._drawWaypointBlip(ctx, p.x, p.y, p.clamped);
    }
  }

  _drawSafehouseBlip(ctx, x, y, clamped) {
    ctx.save();
    ctx.translate(x, y);

    // Upright screen space rendering
    if (clamped) {
      ctx.shadowColor = '#ffd600';
      ctx.shadowBlur = 7;
    }

    ctx.beginPath();
    ctx.moveTo(0, -6.5);
    ctx.lineTo(6.5, -1);
    ctx.lineTo(5, -1);
    ctx.lineTo(5, 5.5);
    ctx.lineTo(-5, 5.5);
    ctx.lineTo(-5, -1);
    ctx.lineTo(-6.5, -1);
    ctx.closePath();

    ctx.fillStyle = '#ffd600'; // Yellow Safe House
    ctx.fill();
    ctx.lineWidth = 1.8;
    ctx.strokeStyle = '#05080c';
    ctx.stroke();

    ctx.restore();
  }

  _drawCheckpointBlip(ctx, x, y, clamped) {
    ctx.save();
    ctx.translate(x, y);

    if (clamped) {
      ctx.shadowColor = '#ef4444';
      ctx.shadowBlur = 7;
    }

    ctx.beginPath();
    ctx.arc(0, 0, 5.5, 0, Math.PI * 2);
    ctx.fillStyle = '#ef4444'; // Red Checkpoint
    ctx.fill();
    ctx.lineWidth = 1.8;
    ctx.strokeStyle = '#05080c';
    ctx.stroke();

    // Inner white dot
    ctx.beginPath();
    ctx.arc(0, 0, 2, 0, Math.PI * 2);
    ctx.fillStyle = '#ffffff';
    ctx.fill();

    ctx.restore();
  }

  _drawSavePointBlip(ctx, x, y, clamped) {
    ctx.save();
    ctx.translate(x, y);

    if (clamped) {
      ctx.shadowColor = '#3b82f6';
      ctx.shadowBlur = 7;
    }

    ctx.beginPath();
    ctx.moveTo(0, -6.5);
    ctx.lineTo(6, 4.5);
    ctx.lineTo(-6, 4.5);
    ctx.closePath();

    ctx.fillStyle = '#3b82f6'; // Blue Save Point
    ctx.fill();
    ctx.lineWidth = 1.8;
    ctx.strokeStyle = '#05080c';
    ctx.stroke();

    ctx.restore();
  }

  _drawWaypointBlip(ctx, x, y, clamped) {
    ctx.save();
    ctx.translate(x, y);

    ctx.shadowColor = '#00e5ff';
    ctx.shadowBlur = clamped ? 9 : 5;

    ctx.beginPath();
    ctx.moveTo(0, -7.5);
    ctx.lineTo(6.5, 0);
    ctx.lineTo(0, 7.5);
    ctx.lineTo(-6.5, 0);
    ctx.closePath();

    ctx.fillStyle = '#00e5ff'; // Cyan Waypoint
    ctx.fill();
    ctx.lineWidth = 1.8;
    ctx.strokeStyle = '#05080c';
    ctx.stroke();

    ctx.restore();
  }

  // ============================================================================
  // OVERLAY RING FRAME & NORTH COMPASS POINTER
  // ============================================================================

  _drawRadarFrame(ctx, cx, cy) {
    const r = this.radius;

    // 1. Dark comic border track
    ctx.beginPath();
    ctx.arc(cx, cy, r - 3, 0, Math.PI * 2);
    ctx.lineWidth = 9;
    ctx.strokeStyle = '#0c0e14';
    ctx.stroke();

    // 2. Health Arc (Left half: bottom Math.PI*0.5 clockwise to top Math.PI*1.5)
    const healthRatio = Math.max(0, Math.min(1, this.health / Math.max(1, this.maxHealth)));
    if (healthRatio > 0) {
      const startAngle = Math.PI * 0.52;
      const fullSpan = Math.PI * 0.96;
      ctx.beginPath();
      ctx.arc(cx, cy, r - 3, startAngle, startAngle + fullSpan * healthRatio, false);
      ctx.lineWidth = 5.5;
      ctx.strokeStyle = healthRatio < 0.25 ? '#ff2a3c' : '#2ee866';
      ctx.stroke();
    }

    // 3. Armor Arc (Right half: bottom Math.PI*0.48 counter-clockwise to top -Math.PI*0.48)
    const armorRatio = Math.max(0, Math.min(1, this.armor / Math.max(1, this.maxArmor)));
    if (armorRatio > 0) {
      const startAngle = Math.PI * 0.48;
      const fullSpan = Math.PI * 0.96;
      ctx.beginPath();
      ctx.arc(cx, cy, r - 3, startAngle, startAngle - fullSpan * armorRatio, true);
      ctx.lineWidth = 5.5;
      ctx.strokeStyle = '#29d8ff';
      ctx.stroke();
    }

    // 4. Inner & Outer crisp black comic borders
    ctx.beginPath();
    ctx.arc(cx, cy, r - 6.5, 0, Math.PI * 2);
    ctx.lineWidth = 2.4;
    ctx.strokeStyle = '#000000';
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(cx, cy, r + 0.5, 0, Math.PI * 2);
    ctx.lineWidth = 2.8;
    ctx.strokeStyle = '#000000';
    ctx.stroke();

    // 5. Orbiting North ('N') Compass Indicator on Radar Rim
    const northAngle = -Math.PI * 0.5 - this.cameraYaw;
    const nx = cx + Math.cos(northAngle) * (r - 2);
    const ny = cy + Math.sin(northAngle) * (r - 2);

    ctx.save();
    ctx.beginPath();
    ctx.arc(nx, ny, 10, 0, Math.PI * 2);
    ctx.fillStyle = '#0d1017';
    ctx.fill();
    ctx.lineWidth = 2.2;
    ctx.strokeStyle = '#ffffff';
    ctx.stroke();

    ctx.font = '900 12px Impact, "Arial Black", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#ffffff';
    ctx.fillText('N', nx, ny + 1);
    ctx.restore();
  }

  // ============================================================================
  // CENTER PLAYER BLIP
  // ============================================================================

  _drawPlayerArrow(ctx, cx, cy) {
    ctx.save();
    ctx.translate(cx, cy);

    // Arrow rotates with player heading relative to camera yaw
    ctx.rotate(this.playerHeading - this.cameraYaw);

    // Player arrow triangle (Pink #ff2a85 matching GTA Legend)
    ctx.beginPath();
    ctx.moveTo(0, -11);
    ctx.lineTo(8, 8.5);
    ctx.lineTo(0, 4.5);
    ctx.lineTo(-8, 8.5);
    ctx.closePath();

    ctx.fillStyle = '#ff2a85';
    ctx.fill();
    ctx.lineWidth = 2.4;
    ctx.strokeStyle = '#05080c';
    ctx.stroke();

    // Inner directional white spine
    ctx.beginPath();
    ctx.moveTo(0, -7.5);
    ctx.lineTo(3.5, 4);
    ctx.lineTo(0, 2);
    ctx.lineTo(-3.5, 4);
    ctx.closePath();
    ctx.fillStyle = '#ffffff';
    ctx.fill();

    ctx.restore();
  }

  // ============================================================================
  // CLEANUP & TEARDOWN
  // ============================================================================

  destroy() {
    if (this._clickHandler && typeof window !== 'undefined') {
      if (this.canvas) {
        this.canvas.removeEventListener('click', this._clickHandler);
      } else {
        window.removeEventListener('click', this._clickHandler);
      }
    }
    this._offscreenCanvas = null;
    this._offscreenCtx = null;
  }
}
