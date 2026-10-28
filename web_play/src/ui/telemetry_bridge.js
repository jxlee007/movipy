/**
 * GTA Bharat - Synchronized Geospatial Telemetry Bridge
 * 
 * Provides unified, bidirectional telemetry synchronization between:
 * 1. 3D Game Engine Player Tracking Loop (player position, velocity, heading, camera yaw)
 * 2. Circular GTA San Andreas Minimap Radar (clipped local projection, dynamic speed zoom)
 * 3. Interactive Full Archipelago Map Window (pan, zoom, POI inspection, waypoint GPS route)
 */

export class MapTelemetryBridge {
  constructor(options = {}) {
    this.options = options;
    this.mapWindow = options.mapWindow || null;
    this.hudSystem = options.hudSystem || null;

    // Player telemetry state
    this.telemetry = {
      x: 0,
      y: 0.02,
      z: 0,
      vx: 0,
      vz: 0,
      speed: 0,
      heading: 0,
      cameraYaw: 0,
      health: 100,
      maxHealth: 100,
      armor: 100,
      maxArmor: 100,
      district: 'CENTRAL CHOWK'
    };

    // Listeners for teleportation or map clicks
    this.onTeleportCallbacks = [];
    this.onWaypointChangeCallbacks = [];
  }

  bindMapWindow(mapWindow) {
    this.mapWindow = mapWindow;
    if (this.mapWindow) {
      // Forward telemetry immediately
      this.mapWindow.setPlayerState(
        this.telemetry.x,
        this.telemetry.z,
        this.telemetry.heading
      );
    }
  }

  bindHudSystem(hudSystem) {
    this.hudSystem = hudSystem;
    if (this.hudSystem && this.hudSystem.hudState) {
      this.hudSystem.hudState.playerX = this.telemetry.x;
      this.hudSystem.hudState.playerZ = this.telemetry.z;
      this.hudSystem.hudState.playerHeading = this.telemetry.heading;
      this.hudSystem.hudState.cameraYaw = this.telemetry.cameraYaw;
      this.hudSystem.hudState.health = this.telemetry.health;
      this.hudSystem.hudState.armor = this.telemetry.armor;
    }
  }

  /**
   * Primary ingestion hook for game tracking loop.
   * Call every frame with the active player or vehicle state.
   */
  updatePlayerTelemetry(data = {}) {
    if (typeof data.x === 'number') this.telemetry.x = data.x;
    if (typeof data.y === 'number') this.telemetry.y = data.y;
    if (typeof data.z === 'number') this.telemetry.z = data.z;
    if (typeof data.vx === 'number') this.telemetry.vx = data.vx;
    if (typeof data.vz === 'number') this.telemetry.vz = data.vz;

    if (typeof data.speed === 'number') {
      this.telemetry.speed = data.speed;
    } else if (typeof data.vx === 'number' && typeof data.vz === 'number') {
      this.telemetry.speed = Math.hypot(data.vx, data.vz);
    }

    if (typeof data.heading === 'number') this.telemetry.heading = data.heading;
    if (typeof data.cameraYaw === 'number') this.telemetry.cameraYaw = data.cameraYaw;
    if (typeof data.health === 'number') this.telemetry.health = data.health;
    if (typeof data.armor === 'number') this.telemetry.armor = data.armor;
    if (data.district) this.telemetry.district = data.district;

    // 1. Sync to Full Map Window
    if (this.mapWindow) {
      this.mapWindow.setPlayerState(
        this.telemetry.x,
        this.telemetry.z,
        this.telemetry.heading
      );
    }

    // 2. Sync to HUD Minimap Radar
    if (this.hudSystem && this.hudSystem.hudState) {
      const hs = this.hudSystem.hudState;
      hs.playerX = this.telemetry.x;
      hs.playerZ = this.telemetry.z;
      hs.playerVx = this.telemetry.vx;
      hs.playerVz = this.telemetry.vz;
      hs.vehicleSpeed = this.telemetry.speed;
      hs.playerHeading = this.telemetry.heading;
      hs.cameraYaw = this.telemetry.cameraYaw;
      hs.health = this.telemetry.health;
      hs.armor = this.telemetry.armor;
      if (this.telemetry.district) hs.district = this.telemetry.district;

      // Dynamic radar scale based on vehicle velocity (GTA San Andreas vehicle logic)
      this.hudSystem.minimapZoomScale = this.getMinimapZoomScale(this.telemetry.speed);
    }
  }

  /**
   * GTA San Andreas Dynamic Radar Scale:
   * Foot/stopped: 0.65 (close-up detail)
   * City driving (15 m/s): ~0.52
   * Highway/speeding (35+ m/s): 0.38 (wide preview)
   */
  getMinimapZoomScale(speed = 0) {
    const ratio = Math.min(1.0, Math.max(0.0, speed / 35.0));
    return 0.65 - ratio * 0.27; // 0.65 -> 0.38
  }

  /**
   * Warp / Teleport player from map click or shortcut
   */
  teleportPlayer(targetX, targetZ) {
    this.telemetry.x = targetX;
    this.telemetry.z = targetZ;
    this.telemetry.vx = 0;
    this.telemetry.vz = 0;
    this.telemetry.speed = 0;

    this.onTeleportCallbacks.forEach((cb) => cb(targetX, targetZ));

    // Keep both UI modules in sync
    if (this.mapWindow) {
      this.mapWindow.setPlayerState(targetX, targetZ, this.telemetry.heading);
    }
    if (this.hudSystem && this.hudSystem.hudState) {
      this.hudSystem.hudState.playerX = targetX;
      this.hudSystem.hudState.playerZ = targetZ;
    }
  }

  onTeleport(callback) {
    if (typeof callback === 'function') {
      this.onTeleportCallbacks.push(callback);
    }
  }
}
