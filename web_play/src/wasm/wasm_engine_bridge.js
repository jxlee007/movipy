// ============================================================================
// Grand Theft Argon - Master WebAssembly Engine Bridge
// Bridges Three.js Presentation to C++20 SSOT Core (Camera, Physics, AI, Missions, Economy, Audio)
// ============================================================================

export class WasmEngineBridge {
  constructor() {
    this.wasmLoaded = false;
    this.wasmModule = null;

    // Linear memory pointers
    this.camInputPtr = null;
    this.camOutputPtr = null;
    this.buildingsPtr = null;
    this.registeredBuildingsCount = 0;
    this.npcOutputPtr = null;
    this.projectileOutputPtr = null;
    this.vfxOutputPtr = null;
    this.worldBuildingPtr = null;
    this.worldWaypointPtr = null;
    this.combatNPCs = [];
    this.combatProjectiles = [];
    this.vfxParticles = [];
    this.worldBuildings = [];
    this.worldWaypoints = [];

    // Camera State Mirror (SSOT Baseline)
    this.camMode = 0; // 0: ChinatownHigh, 1: CinematicAngled, 2: StreetChase, 3: Orbit, 4: Locked
    this.aimTransition = 0.0;
    this.userZoomOffset = 0.0;
    this.vehicleHeightOffset = 0.0;
    this.camLookAhead = { x: 0.0, z: 0.0 };
    this.camSmoothTarget = { x: 0.0, y: 1.2, z: 0.0 };
    this.camSmoothPos = { x: 0.0, y: 25.0, z: -14.0 };
    this.currentHeadingYaw = -0.50;
    this.lastVehicleHeading = 0.0;
    this.currentZoomHeight = 25.0;
    this.cameraShakeAmount = 0.0;
    this.cameraShakeTime = 0.0;
    this.currentDriftRoll = 0.0;
    this.buildingColliders = [];

    // Economy State Mirror
    this.playerCash = 1000;
    this.commodities = [
      { name: 'Miami Snow', briefcaseQty: 0, vaultQty: 0, marketPrice: 1800 },
      { name: 'Starfish Dust', briefcaseQty: 0, vaultQty: 0, marketPrice: 950 },
      { name: 'Haitian Voodoo Herb', briefcaseQty: 0, vaultQty: 0, marketPrice: 420 },
      { name: 'Vice Synth-Tabs', briefcaseQty: 0, vaultQty: 0, marketPrice: 620 },
      { name: 'Cuban Cohiba Crates', briefcaseQty: 0, vaultQty: 0, marketPrice: 310 },
      { name: 'Gold Bullion', briefcaseQty: 0, vaultQty: 0, marketPrice: 3200 },
    ];

    // Missions State Mirror
    this.activeMissionIndex = -1;
    this.missions = [
      { id: 0, title: 'MISSION 1: VICE RUN', type: 0, state: 0, targetX: 180.0, targetZ: 120.0, timeLimit: 180, elapsed: 0 },
      { id: 1, title: 'MISSION 2: TAIL THE COURIER', type: 1, state: 0, targetX: -150.0, targetZ: 200.0, timeLimit: 90, elapsed: 0 },
      { id: 2, title: 'MISSION 3: TIMED CONTRABAND DROP', type: 2, state: 0, targetX: -240.0, targetZ: -180.0, timeLimit: 120, elapsed: 0 },
      { id: 3, title: 'MISSION 4: 3-STAR HEAT ESCAPE', type: 3, state: 0, targetX: 60.0, targetZ: -140.0, timeLimit: 150, elapsed: 0 },
      { id: 4, title: 'MISSION 5: STARFISH ISLAND VIP FARE', type: 4, state: 0, targetX: 220.0, targetZ: -80.0, timeLimit: 100, elapsed: 0 },
      { id: 5, title: 'MISSION 6: LITTLE HAITI TURF DEFENSE', type: 5, state: 0, targetX: -120.0, targetZ: 80.0, timeLimit: 75, elapsed: 0 },
      { id: 6, title: 'MISSION 7: OCEAN DRIVE STUNT RAMP', type: 6, state: 0, targetX: 140.0, targetZ: -220.0, timeLimit: 60, elapsed: 0 },
      { id: 7, title: 'MISSION 8: CROSS-TOWN SMUGGLE', type: 7, state: 0, targetX: -280.0, targetZ: 240.0, timeLimit: 140, elapsed: 0 },
    ];

    // Audio Event Queue
    this.pendingAudioEvents = [];
  }

  async init(initialMode = 0) {
    this.camMode = initialMode;
    if (typeof window !== 'undefined' && window.GTA_WASM_MODULE) {
      this.attachWasmModule(window.GTA_WASM_MODULE);
    }
  }

  attachWasmModule(module) {
    if (!module || !module._WasmCamera_Update) return;
    try {
      this.wasmModule = module;
      this.camInputPtr = module._malloc(64);
      this.camOutputPtr = module._malloc(36);
      this.wasmLoaded = true;

      module._WasmCamera_Init(this.camMode);
      if (module._WasmMission_Init) module._WasmMission_Init();
      if (module._WasmEconomy_Init) module._WasmEconomy_Init(this.playerCash);
      if (module._WasmVehicle_Init) module._WasmVehicle_Init();
      if (module._WasmCombat_Init) {
        this.npcOutputPtr = module._malloc(64 * 24);
        this.projectileOutputPtr = module._malloc(128 * 36);
        module._WasmCombat_Init();
      }
      if (module._WasmWorld_GenerateDistrict) {
        this.worldBuildingPtr = module._malloc(512 * 28);
        this.worldWaypointPtr = module._malloc(256 * 26);
        module._WasmWorld_GenerateDistrict(1986, 120.0, 16.0);
      }
      if (module._WasmVFX_Init) {
        this.vfxOutputPtr = module._malloc(512 * 36);
        module._WasmVFX_Init();
      }

      if (this.buildingColliders.length > 0) {
        this.registerBuildings(this.buildingColliders);
      }
      console.log('[WasmEngineBridge] Successfully attached to C++20 WASM Master Engine.');
    } catch (err) {
      console.warn('[WasmEngineBridge] WASM memory init warning, using mathematical mirror:', err);
      this.wasmLoaded = false;
    }
  }

  // ============================================================================
  // CAMERA SYSTEM
  // ============================================================================
  // Camera Aliases for ViceCityWorld compatibility
  update(dt, targetState = {}) {
    return this.updateCamera(dt, targetState);
  }
  setMode(mode) {
    return this.setCameraMode(mode);
  }
  cycleMode() {
    return this.cycleCameraMode();
  }
  addTrauma(amount) {
    return this.addCameraShake(amount);
  }
  adjustZoom(delta) {
    return this.adjustCameraZoom(delta);
  }

  setCameraMode(mode) {
    this.camMode = mode;
    if (this.wasmLoaded && this.wasmModule._WasmCamera_SetMode) {
      this.wasmModule._WasmCamera_SetMode(mode);
    }
  }

  cycleCameraMode() {
    this.camMode = (this.camMode + 1) % 3;
    if (this.wasmLoaded && this.wasmModule._WasmCamera_CycleMode) {
      this.camMode = this.wasmModule._WasmCamera_CycleMode();
    }
    return this.getCameraModeName();
  }

  getCameraModeName() {
    switch (this.camMode) {
      case 0: return 'chinatown_high';
      case 1: return 'cinematic_angled';
      case 2: return 'street_chase';
      default: return 'chinatown_high';
    }
  }

  adjustCameraZoom(delta) {
    this.userZoomOffset = Math.max(-6.5, Math.min(11.5, this.userZoomOffset + delta));
    if (this.wasmLoaded && this.wasmModule._WasmCamera_AdjustZoom) {
      this.wasmModule._WasmCamera_AdjustZoom(delta);
    }
  }

  addCameraShake(amount) {
    this.cameraShakeAmount = Math.min(1.0, this.cameraShakeAmount + amount);
    if (this.wasmLoaded && this.wasmModule._WasmCamera_AddTrauma) {
      this.wasmModule._WasmCamera_AddTrauma(amount);
    }
  }

  registerBuildings(colliders = []) {
    this.buildingColliders = colliders;
    if (!this.wasmLoaded || !this.wasmModule._WasmCamera_SetBuildings) return;

    const count = Math.min(colliders.length, 1024);
    const byteSize = count * 6 * 4;
    if (this.buildingsPtr) this.wasmModule._free(this.buildingsPtr);
    this.buildingsPtr = this.wasmModule._malloc(byteSize);
    const floatView = new Float32Array(this.wasmModule.HEAPF32.buffer, this.buildingsPtr, count * 6);

    for (let i = 0; i < count; i++) {
      const b = colliders[i];
      const base = i * 6;
      floatView[base + 0] = b.minX !== undefined ? b.minX : (b.min ? b.min.x : 0);
      floatView[base + 1] = b.maxX !== undefined ? b.maxX : (b.max ? b.max.x : 0);
      floatView[base + 2] = b.minY !== undefined ? b.minY : (b.min ? b.min.y : 0);
      floatView[base + 3] = b.maxY !== undefined ? b.maxY : (b.max ? b.max.y : (b.height || 12));
      floatView[base + 4] = b.minZ !== undefined ? b.minZ : (b.min ? b.min.z : 0);
      floatView[base + 5] = b.maxZ !== undefined ? b.maxZ : (b.max ? b.max.z : 0);
    }

    this.wasmModule._WasmCamera_SetBuildings(this.buildingsPtr, count);
    this.registeredBuildingsCount = count;
  }

  updateCamera(dt, targetState = {}) {
    const clampedDt = Math.min(0.1, Math.max(0.001, dt || 0.016));
    const pos = targetState.position || { x: 80, y: 0, z: 12 };
    const vel = targetState.velocity || { x: 0, y: 0, z: 0 };
    const vx = vel.x || 0;
    const vy = vel.y || 0;
    const vz = vel.z || 0;
    const speed = Math.hypot(vx, vz);
    const heading = targetState.heading !== undefined ? targetState.heading : Math.atan2(vx, vz);
    const driftFactor = Number(targetState.driftFactor || 0);

    if (this.wasmLoaded && this.wasmModule && this.camInputPtr && this.camOutputPtr) {
      const heapF32 = this.wasmModule.HEAPF32;
      const heap32 = this.wasmModule.HEAP32;
      const heapU8 = this.wasmModule.HEAPU8;

      const f32Base = this.camInputPtr >> 2;
      heapF32[f32Base + 0] = clampedDt;
      heapF32[f32Base + 1] = pos.x;
      heapF32[f32Base + 2] = pos.y || 0;
      heapF32[f32Base + 3] = pos.z;
      heapF32[f32Base + 4] = vx;
      heapF32[f32Base + 5] = vy;
      heapF32[f32Base + 6] = vz;
      heapF32[f32Base + 7] = heading;
      heapF32[f32Base + 8] = driftFactor;

      heap32[f32Base + 9] = this.camMode;

      const u8Base = this.camInputPtr + 40;
      heapU8[u8Base + 0] = targetState.isCombat ? 1 : 0;
      heapU8[u8Base + 1] = targetState.inVehicle ? 1 : 0;
      heapU8[u8Base + 2] = targetState.isAircraft ? 1 : 0;
      heapU8[u8Base + 3] = targetState.isCar ? 1 : 0;
      heapU8[u8Base + 4] = targetState.isBike ? 1 : 0;
      heapU8[u8Base + 5] = targetState.isAiming ? 1 : 0;

      heapF32[f32Base + 12] = targetState.mouseDeltaX || 0;
      heapF32[f32Base + 13] = targetState.mouseDeltaY || 0;
      heapF32[f32Base + 14] = targetState.zoomDelta || 0;
      heapF32[f32Base + 15] = targetState.traumaAmount || 0;

      this.wasmModule._WasmCamera_Update(this.camInputPtr, this.camOutputPtr);

      const outF32 = this.camOutputPtr >> 2;
      return {
        eye: { x: heapF32[outF32 + 0], y: heapF32[outF32 + 1], z: heapF32[outF32 + 2] },
        target: { x: heapF32[outF32 + 3], y: heapF32[outF32 + 4], z: heapF32[outF32 + 5] },
        fovy: heapF32[outF32 + 6],
        roll: heapF32[outF32 + 7],
        currentYaw: heapF32[outF32 + 8],
        currentHeight: heapF32[outF32 + 9],
        aimTransition: heapF32[outF32 + 10],
      };
    }

    // Algorithmic Fallback Mirror (Matches C++20 CameraSystem::UpdateFrame)
    const isVehicle = Boolean(targetState.inVehicle);
    const maxLookAhead = isVehicle ? 6.0 : 1.5;
    const lookSpeedFactor = isVehicle ? 0.26 : 0.08;
    const denom = Math.max(12.0, speed);
    const desiredLookX = (vx / denom) * Math.min(maxLookAhead, speed * lookSpeedFactor);
    const desiredLookZ = (vz / denom) * Math.min(maxLookAhead, speed * lookSpeedFactor);

    this.camLookAhead.x += (desiredLookX - this.camLookAhead.x) * Math.min(1.0, clampedDt * 4.2);
    this.camLookAhead.z += (desiredLookZ - this.camLookAhead.z) * Math.min(1.0, clampedDt * 4.2);

    const targetAim = Boolean(targetState.isAiming) ? 1.0 : 0.0;
    this.aimTransition += (targetAim - this.aimTransition) * Math.min(1.0, clampedDt * 5.0);

    const targetVehOffset = targetState.isBike ? -0.5 : (targetState.isCar ? 1.8 : 0.0);
    this.vehicleHeightOffset += (targetVehOffset - this.vehicleHeightOffset) * Math.min(1.0, clampedDt * 5.0);

    const shoulderOffsetX = Math.cos(this.currentHeadingYaw) * (0.65 * this.aimTransition);
    const shoulderOffsetZ = Math.sin(this.currentHeadingYaw) * (0.65 * this.aimTransition);

    const targetFocusX = pos.x + this.camLookAhead.x + shoulderOffsetX;
    const targetFocusY = (pos.y || 0) + 0.8;
    const targetFocusZ = pos.z + this.camLookAhead.z + shoulderOffsetZ;

    if (Math.hypot(targetFocusX - this.camSmoothTarget.x, targetFocusZ - this.camSmoothTarget.z) > 95.0) {
      this.camSmoothTarget.x = targetFocusX;
      this.camSmoothTarget.y = targetFocusY;
      this.camSmoothTarget.z = targetFocusZ;
    } else {
      this.camSmoothTarget.x += (targetFocusX - this.camSmoothTarget.x) * Math.min(1.0, clampedDt * 7.5);
      this.camSmoothTarget.y += (targetFocusY - this.camSmoothTarget.y) * Math.min(1.0, clampedDt * 7.5);
      this.camSmoothTarget.z += (targetFocusZ - this.camSmoothTarget.z) * Math.min(1.0, clampedDt * 7.5);
    }

    let targetHeight = 25.0;
    let zBackOffset = 12.8;

    if (this.camMode === 0) { // ChinatownHigh
      if (targetState.isCombat && speed < 5) {
        targetHeight = 21.5;
        zBackOffset = 11.2;
      } else {
        targetHeight = Math.max(24.5, Math.min(35.5, 24.5 + speed * 0.36));
        zBackOffset = targetHeight * 0.52;
      }
    } else if (this.camMode === 1) { // CinematicAngled
      targetHeight = Math.max(18.0, Math.min(28.0, 19.0 + speed * 0.30));
      zBackOffset = targetHeight * 0.76;
    } else if (this.camMode === 2) { // StreetChase
      targetHeight = Math.max(8.0, Math.min(13.5, 8.5 + speed * 0.14));
      zBackOffset = targetHeight * 1.45;
    }

    const zoomMultiplier = Math.max(0.48, Math.min(1.92, (12.5 + this.userZoomOffset) / 12.5));
    targetHeight *= zoomMultiplier;
    zBackOffset *= zoomMultiplier;
    targetHeight += this.vehicleHeightOffset;

    if (this.aimTransition > 0.001) {
      targetHeight += (4.2 + this.vehicleHeightOffset * 0.5 - targetHeight) * this.aimTransition;
      zBackOffset += (5.5 - zBackOffset) * this.aimTransition;
    }

    const altitude = Math.max(0, pos.y || 0);
    if (targetState.isAircraft || altitude > 1.8) {
      targetHeight += Math.min(26, altitude * 0.95);
      zBackOffset += Math.min(18, altitude * 0.55);
    }

    this.currentZoomHeight += (targetHeight - this.currentZoomHeight) * Math.min(1.0, clampedDt * 4.5);

    const baseObliqueYaw = -0.50;
    let desiredYaw = baseObliqueYaw;
    if (this.camMode === 2 && isVehicle) {
      if (speed > 1.5) this.lastVehicleHeading = heading;
      desiredYaw = this.lastVehicleHeading;
    } else {
      const yawOffset = Math.max(-0.18, Math.min(0.18, -vx * 0.007 + driftFactor * 0.12));
      desiredYaw = baseObliqueYaw + yawOffset;
    }

    let yawDiff = desiredYaw - this.currentHeadingYaw;
    while (yawDiff > Math.PI) yawDiff -= Math.PI * 2;
    while (yawDiff < -Math.PI) yawDiff += Math.PI * 2;
    this.currentHeadingYaw += yawDiff * Math.min(1.0, clampedDt * 4.5);

    const camOffsetX = -Math.sin(this.currentHeadingYaw) * zBackOffset;
    const camOffsetZ =  Math.cos(this.currentHeadingYaw) * zBackOffset;

    let desiredCamX = this.camSmoothTarget.x + camOffsetX;
    let desiredCamY = this.camSmoothTarget.y + this.currentZoomHeight;
    let desiredCamZ = this.camSmoothTarget.z + camOffsetZ;

    const occluded = this._resolveCameraOcclusion(this.camSmoothTarget, desiredCamX, desiredCamY, desiredCamZ, zBackOffset);
    desiredCamX = occluded.x;
    desiredCamY = occluded.y;
    desiredCamZ = occluded.z;

    if (Math.hypot(desiredCamX - this.camSmoothPos.x, desiredCamZ - this.camSmoothPos.z) > 95.0) {
      this.camSmoothPos.x = desiredCamX;
      this.camSmoothPos.y = desiredCamY;
      this.camSmoothPos.z = desiredCamZ;
    } else {
      this.camSmoothPos.x += (desiredCamX - this.camSmoothPos.x) * Math.min(1.0, clampedDt * 8.5);
      this.camSmoothPos.y += (desiredCamY - this.camSmoothPos.y) * Math.min(1.0, clampedDt * 8.5);
      this.camSmoothPos.z += (desiredCamZ - this.camSmoothPos.z) * Math.min(1.0, clampedDt * 8.5);
    }

    let shakeX = 0, shakeY = 0, shakeZ = 0;
    if (this.cameraShakeAmount > 0.005) {
      this.cameraShakeTime += clampedDt * 38.0;
      const s = this.cameraShakeAmount;
      shakeX = Math.sin(this.cameraShakeTime * 1.7) * s * 0.85;
      shakeY = Math.cos(this.cameraShakeTime * 2.3) * s * 0.55;
      shakeZ = Math.sin(this.cameraShakeTime * 2.9) * s * 0.85;
      this.cameraShakeAmount = Math.max(0, this.cameraShakeAmount - clampedDt * 2.6);
    }

    const targetRoll = Math.max(-0.06, Math.min(0.06, driftFactor * 0.045));
    this.currentDriftRoll += (targetRoll - this.currentDriftRoll) * Math.min(1.0, clampedDt * 6.0);

    return {
      eye: { x: this.camSmoothPos.x + shakeX, y: this.camSmoothPos.y + shakeY, z: this.camSmoothPos.z + shakeZ },
      target: { x: this.camSmoothTarget.x, y: this.camSmoothTarget.y, z: this.camSmoothTarget.z },
      fovy: 55.0 - 7.0 * this.aimTransition,
      roll: this.currentDriftRoll,
      currentYaw: this.currentHeadingYaw,
      currentHeight: this.currentZoomHeight,
      aimTransition: this.aimTransition,
    };
  }

  _resolveCameraOcclusion(focus, desiredX, desiredY, desiredZ, maxDist) {
    let dirX = desiredX - focus.x;
    let dirY = desiredY - focus.y;
    let dirZ = desiredZ - focus.z;
    const len = Math.hypot(dirX, dirY, dirZ);
    if (len < 0.001) return { x: desiredX, y: desiredY, z: desiredZ };

    const invLen = 1.0 / len;
    dirX *= invLen;
    dirY *= invLen;
    dirZ *= invLen;

    let nearestHit = len;
    const colliders = this.buildingColliders;
    let checks = 0;

    for (let i = 0; i < colliders.length && checks < 32; i++) {
      const b = colliders[i];
      const bCenterX = (b.minX + b.maxX) * 0.5;
      const bCenterZ = (b.minZ + b.maxZ) * 0.5;
      const distSq = (bCenterX - focus.x) ** 2 + (bCenterZ - focus.z) ** 2;
      if (distSq > (len + 35.0) ** 2) continue;

      checks++;
      const tMin = this._raycastBuildingAABB(focus, dirX, dirY, dirZ, nearestHit, b);
      if (tMin !== null && tMin < nearestHit) {
        nearestHit = tMin;
      }
    }

    if (nearestHit < len) {
      const clampedDist = Math.max(2.2, nearestHit - 0.45);
      const scale = clampedDist / len;
      return {
        x: focus.x + (desiredX - focus.x) * scale,
        y: focus.y + (desiredY - focus.y) * scale,
        z: focus.z + (desiredZ - focus.z) * scale,
      };
    }
    return { x: desiredX, y: desiredY, z: desiredZ };
  }

  _raycastBuildingAABB(origin, dirX, dirY, dirZ, maxDist, b) {
    let tmin = 0.0;
    let tmax = maxDist;

    if (Math.abs(dirX) > 0.0001) {
      let t1 = (b.minX - origin.x) / dirX;
      let t2 = (b.maxX - origin.x) / dirX;
      if (t1 > t2) { const tmp = t1; t1 = t2; t2 = tmp; }
      tmin = Math.max(tmin, t1);
      tmax = Math.min(tmax, t2);
      if (tmin > tmax) return null;
    } else if (origin.x < b.minX || origin.x > b.maxX) {
      return null;
    }

    const bMaxY = b.height || b.maxY || 14;
    const bMinY = b.minY || 0;
    if (Math.abs(dirY) > 0.0001) {
      let t1 = (bMinY - origin.y) / dirY;
      let t2 = (bMaxY - origin.y) / dirY;
      if (t1 > t2) { const tmp = t1; t1 = t2; t2 = tmp; }
      tmin = Math.max(tmin, t1);
      tmax = Math.min(tmax, t2);
      if (tmin > tmax) return null;
    } else if (origin.y < bMinY || origin.y > bMaxY) {
      return null;
    }

    if (Math.abs(dirZ) > 0.0001) {
      let t1 = (b.minZ - origin.z) / dirZ;
      let t2 = (b.maxZ - origin.z) / dirZ;
      if (t1 > t2) { const tmp = t1; t1 = t2; t2 = tmp; }
      tmin = Math.max(tmin, t1);
      tmax = Math.min(tmax, t2);
      if (tmin > tmax) return null;
    } else if (origin.z < b.minZ || origin.z > b.maxZ) {
      return null;
    }

    return tmin > 0.3 ? tmin : null;
  }

  // ============================================================================
  // MISSION SYSTEM
  // ============================================================================
  startMission(missionIndex) {
    this.activeMissionIndex = missionIndex;
    if (this.wasmLoaded && this.wasmModule._WasmMission_Start) {
      this.wasmModule._WasmMission_Start(missionIndex);
    }
  }

  completeMission(missionIndex) {
    if (this.activeMissionIndex === missionIndex) {
      this.activeMissionIndex = -1;
    }
    if (this.wasmLoaded && this.wasmModule._WasmMission_Complete) {
      this.wasmModule._WasmMission_Complete(missionIndex);
    }
  }

  failMission(missionIndex) {
    if (this.activeMissionIndex === missionIndex) {
      this.activeMissionIndex = -1;
    }
    if (this.wasmLoaded && this.wasmModule._WasmMission_Fail) {
      this.wasmModule._WasmMission_Fail(missionIndex);
    }
  }

  getActiveMission() {
    return this.activeMissionIndex >= 0 ? this.missions[this.activeMissionIndex] : null;
  }

  getAllMissions() {
    return this.missions;
  }

  // ============================================================================
  // ECONOMY SYSTEM
  // ============================================================================
  updateEconomy(timeSeconds) {
    if (this.wasmLoaded && this.wasmModule._WasmEconomy_Update) {
      this.wasmModule._WasmEconomy_Update(timeSeconds);
    }
    for (let i = 0; i < this.commodities.length; i++) {
      const freq = 0.05 + i * 0.02;
      const phase = i * 1.047;
      const wave = Math.sin(timeSeconds * freq + phase);
      const basePrices = [1800, 950, 420, 620, 310, 3200];
      this.commodities[i].marketPrice = Math.round(basePrices[i] * (1.0 + wave * 0.35));
    }
  }

  buyCommodity(id, qty) {
    if (id < 0 || id >= this.commodities.length || qty <= 0) return false;
    const cost = this.commodities[id].marketPrice * qty;
    if (this.playerCash < cost) return false;

    let currentBriefcase = this.commodities.reduce((acc, c) => acc + c.briefcaseQty, 0);
    if (currentBriefcase + qty > 50) return false;

    if (this.wasmLoaded && this.wasmModule._WasmEconomy_Buy) {
      const res = this.wasmModule._WasmEconomy_Buy(id, qty);
      if (!res) return false;
    }

    this.playerCash -= cost;
    this.commodities[id].briefcaseQty += qty;
    return true;
  }

  sellCommodity(id, qty) {
    if (id < 0 || id >= this.commodities.length || qty <= 0) return false;
    if (this.commodities[id].briefcaseQty < qty) return false;

    const payout = this.commodities[id].marketPrice * qty;
    if (this.wasmLoaded && this.wasmModule._WasmEconomy_Sell) {
      const res = this.wasmModule._WasmEconomy_Sell(id, qty);
      if (!res) return false;
    }

    this.playerCash += payout;
    this.commodities[id].briefcaseQty -= qty;
    return true;
  }

  transferToVault(id, qty) {
    if (id < 0 || id >= this.commodities.length || qty <= 0) return false;
    if (this.commodities[id].briefcaseQty < qty) return false;

    let currentVault = this.commodities.reduce((acc, c) => acc + c.vaultQty, 0);
    if (currentVault + qty > 500) return false;

    if (this.wasmLoaded && this.wasmModule._WasmEconomy_TransferVault) {
      const res = this.wasmModule._WasmEconomy_TransferVault(id, qty);
      if (!res) return false;
    }

    this.commodities[id].briefcaseQty -= qty;
    this.commodities[id].vaultQty += qty;
    return true;
  }

  transferToBriefcase(id, qty) {
    if (id < 0 || id >= this.commodities.length || qty <= 0) return false;
    if (this.commodities[id].vaultQty < qty) return false;

    let currentBriefcase = this.commodities.reduce((acc, c) => acc + c.briefcaseQty, 0);
    if (currentBriefcase + qty > 50) return false;

    if (this.wasmLoaded && this.wasmModule._WasmEconomy_TransferBriefcase) {
      const res = this.wasmModule._WasmEconomy_TransferBriefcase(id, qty);
      if (!res) return false;
    }

    this.commodities[id].vaultQty -= qty;
    this.commodities[id].briefcaseQty += qty;
    return true;
  }

  getCash() {
    if (this.wasmLoaded && this.wasmModule._WasmEconomy_GetCash) {
      return this.wasmModule._WasmEconomy_GetCash();
    }
    return this.playerCash;
  }

  // ============================================================================
  // AUDIO & VFX EVENT QUEUE
  // ============================================================================
  triggerSFX(sfxId, volume = 1.0) {
    this.pendingAudioEvents.push({ sfxId, volume, radioStation: -1 });
    if (this.wasmLoaded && this.wasmModule._WasmAudio_TriggerSFX) {
      this.wasmModule._WasmAudio_TriggerSFX(sfxId, volume);
    }
  }

  setRadioStation(stationId) {
    this.pendingAudioEvents.push({ sfxId: -1, volume: 1.0, radioStation: stationId });
    if (this.wasmLoaded && this.wasmModule._WasmAudio_SetRadioStation) {
      this.wasmModule._WasmAudio_SetRadioStation(stationId);
    }
  }

  popAudioEvents() {
    const events = [...this.pendingAudioEvents];
    this.pendingAudioEvents.length = 0;
    return events;
  }

  // ============================================================================
  // COMBAT & PEDESTRIAN CROWD SIMULATION (C++20 SSOT WASM)
  // ============================================================================
  updateCombat(dt, pX, pY, pZ, pRot, wantedStars = 0, inVehicle = false) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmCombat_Update) {
      this.wasmModule._WasmCombat_Update(
        dt, pX, pY, pZ, pRot, wantedStars, inVehicle ? 1 : 0
      );
    }
  }

  fireCombatWeapon(weaponId, originX, originY, originZ, dirX, dirZ, fromPlayer = true) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmCombat_FireWeapon) {
      return this.wasmModule._WasmCombat_FireWeapon(
        weaponId, originX, originY, originZ, dirX, dirZ, fromPlayer ? 1 : 0
      ) === 1;
    }
    return false;
  }

  damageCombatNPC(npcIndex, damage, knockbackX = 0, knockbackZ = 0) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmCombat_DamageNPC) {
      this.wasmModule._WasmCombat_DamageNPC(npcIndex, damage, knockbackX, knockbackZ);
    }
  }

  getCombatNPCs(maxCount = 64) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmCombat_GetNPCs && this.npcOutputPtr) {
      const count = this.wasmModule._WasmCombat_GetNPCs(this.npcOutputPtr, maxCount);
      const heapU8 = this.wasmModule.HEAPU8;
      const heapF32 = this.wasmModule.HEAPF32;
      const heap16 = this.wasmModule.HEAP16;
      const out = [];

      for (let i = 0; i < count; i++) {
        const base = this.npcOutputPtr + i * 24;
        const active = heapU8[base + 0];
        if (!active) continue;

        const state = heapU8[base + 1];
        const faction = heapU8[base + 2];
        const weaponId = heapU8[base + 3];
        const f32Idx = (base + 4) >> 2;
        const posX = heapF32[f32Idx + 0];
        const posY = heapF32[f32Idx + 1];
        const posZ = heapF32[f32Idx + 2];
        const rotY = heapF32[f32Idx + 3];
        const i16Idx = (base + 20) >> 1;
        const health = heap16[i16Idx + 0];
        const maxHealth = heap16[i16Idx + 1];

        out.push({
          id: i,
          active,
          state,
          isDead: state === 4,
          isHostile: state === 3,
          isPanicking: state === 2,
          faction,
          weaponId,
          x: posX,
          y: posY,
          z: posZ,
          rotationY: rotY,
          health,
          maxHealth
        });
      }
      return out;
    }
    return this.combatNPCs;
  }

  getCombatProjectiles(maxCount = 128) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmCombat_GetProjectiles && this.projectileOutputPtr) {
      const count = this.wasmModule._WasmCombat_GetProjectiles(this.projectileOutputPtr, maxCount);
      const heapU8 = this.wasmModule.HEAPU8;
      const heapF32 = this.wasmModule.HEAPF32;
      const heap16 = this.wasmModule.HEAP16;
      const out = [];

      for (let i = 0; i < count; i++) {
        const base = this.projectileOutputPtr + i * 36;
        const active = heapU8[base + 0];
        if (!active) continue;

        const type = heapU8[base + 1];
        const fromPlayer = heapU8[base + 2];
        const f32Idx = (base + 4) >> 2;
        const posX = heapF32[f32Idx + 0];
        const posY = heapF32[f32Idx + 1];
        const posZ = heapF32[f32Idx + 2];
        const vx = heapF32[f32Idx + 3];
        const vy = heapF32[f32Idx + 4];
        const vz = heapF32[f32Idx + 5];
        const lifeTimer = heapF32[f32Idx + 6];
        const damage = heap16[(base + 32) >> 1];

        out.push({
          active,
          type,
          fromPlayer: Boolean(fromPlayer),
          x: posX,
          y: posY,
          z: posZ,
          vx,
          vy,
          vz,
          lifeTimer,
          damage
        });
      }
      return out;
    }
    return this.combatProjectiles;
  }

  getCombatPlayerHealth() {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmCombat_GetPlayerHealth) {
      return this.wasmModule._WasmCombat_GetPlayerHealth();
    }
    return 100;
  }

  getCombatPlayerArmor() {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmCombat_GetPlayerArmor) {
      return this.wasmModule._WasmCombat_GetPlayerArmor();
    }
    return 100;
  }

  // ============================================================================
  // PROCEDURAL WORLD & ROAD NETWORK GENERATION (C++20 SSOT WASM)
  // ============================================================================
  generateWorldDistrict(seed = 1986, gridSpacing = 120.0, roadWidth = 16.0) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmWorld_GenerateDistrict) {
      this.wasmModule._WasmWorld_GenerateDistrict(seed, gridSpacing, roadWidth);
    }
  }

  getWorldBuildings(maxCount = 512) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmWorld_GetBuildings && this.worldBuildingPtr) {
      const count = this.wasmModule._WasmWorld_GetBuildings(this.worldBuildingPtr, maxCount);
      const heapU8 = this.wasmModule.HEAPU8;
      const heapF32 = this.wasmModule.HEAPF32;
      const out = [];

      for (let i = 0; i < count; i++) {
        const base = this.worldBuildingPtr + i * 28;
        const active = heapU8[base + 0];
        if (!active) continue;

        const districtId = heapU8[base + 1];
        const f32Idx = (base + 4) >> 2;
        const minX = heapF32[f32Idx + 0];
        const maxX = heapF32[f32Idx + 1];
        const minZ = heapF32[f32Idx + 2];
        const maxZ = heapF32[f32Idx + 3];
        const height = heapF32[f32Idx + 4];

        const wallR = heapU8[base + 24];
        const wallG = heapU8[base + 25];
        const wallB = heapU8[base + 26];

        out.push({
          minX, maxX, minZ, maxZ, height, districtId,
          wallColor: (wallR << 16) | (wallG << 8) | wallB
        });
      }
      return out;
    }
    return this.worldBuildings;
  }

  getWorldWaypoints(maxCount = 256) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmWorld_GetWaypoints && this.worldWaypointPtr) {
      const count = this.wasmModule._WasmWorld_GetWaypoints(this.worldWaypointPtr, maxCount);
      const heapU8 = this.wasmModule.HEAPU8;
      const heapF32 = this.wasmModule.HEAPF32;
      const heapU16 = this.wasmModule.HEAPU16;
      const out = [];

      for (let i = 0; i < count; i++) {
        const base = this.worldWaypointPtr + i * 26;
        const f32Idx = base >> 2;
        const posX = heapF32[f32Idx + 0];
        const posZ = heapF32[f32Idx + 1];
        const dirX = heapF32[f32Idx + 2];
        const dirZ = heapF32[f32Idx + 3];
        const speedLimit = heapF32[f32Idx + 4];

        const u16Idx = (base + 20) >> 1;
        const next0 = heapU16[u16Idx + 0];
        const next1 = heapU16[u16Idx + 1];
        const next2 = heapU16[u16Idx + 2];

        const nextCount = heapU8[base + 26];
        const isIntersection = heapU8[base + 27];

        out.push({
          x: posX,
          z: posZ,
          dirX,
          dirZ,
          speedLimit,
          nextIndices: [next0, next1, next2].slice(0, nextCount || 2),
          isIntersection: Boolean(isIntersection)
        });
      }
      return out;
    }
    return this.worldWaypoints;
  }

  // ============================================================================
  // VFX & 512-PARTICLE SIMULATION (C++20 SSOT WASM)
  // ============================================================================
  updateVFX(dt) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmVFX_Update) {
      this.wasmModule._WasmVFX_Update(dt);
    }
  }

  spawnVFXSparks(x, y, z, count = 12) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmVFX_SpawnSparks) {
      this.wasmModule._WasmVFX_SpawnSparks(x, y, z, count);
    }
  }

  spawnVFXSmoke(x, y, z) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmVFX_SpawnSmoke) {
      this.wasmModule._WasmVFX_SpawnSmoke(x, y, z);
    }
  }

  spawnVFXExplosion(x, y, z) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmVFX_SpawnExplosion) {
      this.wasmModule._WasmVFX_SpawnExplosion(x, y, z);
    }
  }

  getVFXParticles(maxCount = 512) {
    if (this.wasmLoaded && this.wasmModule && this.wasmModule._WasmVFX_GetParticles && this.vfxOutputPtr) {
      const count = this.wasmModule._WasmVFX_GetParticles(this.vfxOutputPtr, maxCount);
      const heapU8 = this.wasmModule.HEAPU8;
      const heapF32 = this.wasmModule.HEAPF32;
      const out = [];

      for (let i = 0; i < count; i++) {
        const base = this.vfxOutputPtr + i * 36;
        const active = heapU8[base + 0];
        if (!active) continue;

        const type = heapU8[base + 1];
        const f32Idx = (base + 4) >> 2;
        const posX = heapF32[f32Idx + 0];
        const posY = heapF32[f32Idx + 1];
        const posZ = heapF32[f32Idx + 2];
        const vx = heapF32[f32Idx + 3];
        const vy = heapF32[f32Idx + 4];
        const vz = heapF32[f32Idx + 5];
        const life = heapF32[f32Idx + 6];
        const maxLife = heapF32[f32Idx + 7];
        const scale = heapF32[f32Idx + 8];

        out.push({
          type,
          x: posX,
          y: posY,
          z: posZ,
          vx, vy, vz,
          life, maxLife, scale
        });
      }
      return out;
    }
    return this.vfxParticles;
  }
}
