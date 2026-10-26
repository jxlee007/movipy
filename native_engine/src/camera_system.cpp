#include "../include/camera_system.h"
#include <cmath>
#include <algorithm>

namespace RetroEngine {

void CameraSystem::Init(CameraRig& rig, Camera3D& camera) {
    rig.mode = CameraMode::ChinatownHigh;
    rig.rigType = CameraRigType::Normal;
    rig.aimTransition = 0.0f;
    rig.userZoomOffset = 0.0f;
    rig.isAiming = false;
    rig.vehicleHeightOffset = 0.0f;

    rig.lookAheadX = 0.0f;
    rig.lookAheadZ = 0.0f;
    rig.currentHeadingYaw = -0.50f; // 2:00 clock base oblique angle
    rig.lastVehicleHeading = 0.0f;
    rig.currentZoomHeight = 25.0f;
    rig.cameraShakeAmount = 0.0f;
    rig.cameraShakeTime = 0.0f;
    rig.currentDriftRoll = 0.0f;

    rig.yaw = 0.0f;
    rig.pitch = 0.45f;
    rig.targetYaw = 0.0f;
    rig.targetPitch = 0.45f;
    rig.distanceIndex = 1; // Medium (14m)
    rig.actualDistance = DISTANCE_PRESETS[1];
    rig.targetDistance = DISTANCE_PRESETS[1];

    rig.lockDistance = 12.5f;
    rig.lockHeight = 1.8f;
    rig.lockSmoothing = 0.15f;

    rig.smoothPosX = 0.0f;
    rig.smoothPosY = 25.0f;
    rig.smoothPosZ = -14.0f;

    rig.smoothTargetX = 0.0f;
    rig.smoothTargetY = 1.2f;
    rig.smoothTargetZ = 0.0f;

    camera.position = Vector3{rig.smoothPosX, rig.smoothPosY, rig.smoothPosZ};
    camera.target   = Vector3{rig.smoothTargetX, rig.smoothTargetY, rig.smoothTargetZ};
    camera.up       = Vector3{0.0f, 1.0f, 0.0f};
    camera.fovy     = 55.0f;
    camera.projection = CAMERA_PERSPECTIVE;
}

void CameraSystem::CycleMode(CameraRig& rig) {
    switch (rig.mode) {
        case CameraMode::ChinatownHigh:
            rig.mode = CameraMode::CinematicAngled;
            break;
        case CameraMode::CinematicAngled:
            rig.mode = CameraMode::StreetChase;
            break;
        case CameraMode::StreetChase:
            rig.mode = CameraMode::ChinatownHigh;
            break;
        default:
            rig.mode = CameraMode::ChinatownHigh;
            break;
    }
}

void CameraSystem::SetMode(CameraRig& rig, CameraMode mode) {
    rig.mode = mode;
}

void CameraSystem::CycleDistance(CameraRig& rig) {
    rig.distanceIndex = (rig.distanceIndex + 1) % 3;
    rig.targetDistance = DISTANCE_PRESETS[rig.distanceIndex];
}

void CameraSystem::AdjustZoom(CameraRig& rig, float delta) {
    rig.userZoomOffset = std::clamp(rig.userZoomOffset + delta, -6.5f, 11.5f);
}

void CameraSystem::AddTrauma(CameraRig& rig, float amount) {
    rig.cameraShakeAmount = std::min(1.0f, rig.cameraShakeAmount + amount);
}

float CameraSystem::RaycastOcclusionDistance(
    float startX, float startY, float startZ,
    float targetX, float targetY, float targetZ,
    float maxDist,
    const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
    size_t buildingCount) {

    float dirX = targetX - startX;
    float dirY = targetY - startY;
    float dirZ = targetZ - startZ;
    float len = std::sqrt(dirX * dirX + dirY * dirY + dirZ * dirZ);
    if (len < 0.001f) return maxDist;

    float invLen = 1.0f / len;
    dirX *= invLen;
    dirY *= invLen;
    dirZ *= invLen;

    float nearestHit = maxDist;
    int checkedBuildings = 0;

    // Ray vs AABB Slab Intersection Test with Broadphase Optimization
    for (size_t i = 0; i < buildingCount && checkedBuildings < MAX_BUILDING_CHECKS; ++i) {
        const auto& b = buildings[i];
        if (!b.active) continue;

        // Quick distance broadphase reject
        float bCenterX = (b.minX + b.maxX) * 0.5f;
        float bCenterZ = (b.minZ + b.maxZ) * 0.5f;
        float distSq = (bCenterX - startX) * (bCenterX - startX) + (bCenterZ - startZ) * (bCenterZ - startZ);
        if (distSq > (maxDist + 35.0f) * (maxDist + 35.0f)) continue;

        checkedBuildings++;

        float boxMinX = b.minX;
        float boxMaxX = b.maxX;
        float boxMinY = 0.0f;
        float boxMaxY = b.height;
        float boxMinZ = b.minZ;
        float boxMaxZ = b.maxZ;

        float tMin = 0.0f;
        float tMax = nearestHit;

        // X slab
        if (std::abs(dirX) > 0.0001f) {
            float t1 = (boxMinX - startX) / dirX;
            float t2 = (boxMaxX - startX) / dirX;
            if (t1 > t2) std::swap(t1, t2);
            tMin = std::max(tMin, t1);
            tMax = std::min(tMax, t2);
            if (tMin > tMax) continue;
        } else if (startX < boxMinX || startX > boxMaxX) {
            continue;
        }

        // Y slab
        if (std::abs(dirY) > 0.0001f) {
            float t1 = (boxMinY - startY) / dirY;
            float t2 = (boxMaxY - startY) / dirY;
            if (t1 > t2) std::swap(t1, t2);
            tMin = std::max(tMin, t1);
            tMax = std::min(tMax, t2);
            if (tMin > tMax) continue;
        } else if (startY < boxMinY || startY > boxMaxY) {
            continue;
        }

        // Z slab
        if (std::abs(dirZ) > 0.0001f) {
            float t1 = (boxMinZ - startZ) / dirZ;
            float t2 = (boxMaxZ - startZ) / dirZ;
            if (t1 > t2) std::swap(t1, t2);
            tMin = std::max(tMin, t1);
            tMax = std::min(tMax, t2);
            if (tMin > tMax) continue;
        } else if (startZ < boxMinZ || startZ > boxMaxZ) {
            continue;
        }

        // Hit within range
        if (tMin > 0.05f && tMin < nearestHit) {
            nearestHit = tMin;
        }
    }

    return nearestHit;
}

void CameraSystem::UpdateFrame(float dt,
                              CameraRig& rig,
                              const CameraFrameInput& input,
                              CameraFrameOutput& output,
                              const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                              size_t buildingCount) {
    const float clampedDt = std::clamp(dt, 0.001f, 0.1f);

    // 1. Zoom and Trauma adjustments
    if (std::abs(input.zoomDelta) > 0.001f) {
        AdjustZoom(rig, input.zoomDelta);
    }
    if (input.traumaAmount > 0.001f) {
        AddTrauma(rig, input.traumaAmount);
    }

    // 2. Velocity & Speed calculations
    float vx = input.velX;
    float vy = input.velY;
    float vz = input.velZ;
    float speed = std::sqrt(vx * vx + vz * vz);

    // 3. Velocity Look-Ahead Pan
    bool isVehicle = (input.inVehicle != 0);
    float maxLookAhead = isVehicle ? 6.0f : 1.5f;
    float lookSpeedFactor = isVehicle ? 0.26f : 0.08f;
    float denom = std::max(12.0f, speed);
    float desiredLookX = (vx / denom) * std::min(maxLookAhead, speed * lookSpeedFactor);
    float desiredLookZ = (vz / denom) * std::min(maxLookAhead, speed * lookSpeedFactor);

    rig.lookAheadX += (desiredLookX - rig.lookAheadX) * std::min(1.0f, clampedDt * 4.2f);
    rig.lookAheadZ += (desiredLookZ - rig.lookAheadZ) * std::min(1.0f, clampedDt * 4.2f);

    // 4. CombatAim Rig Smooth Blend (200ms lerp)
    float targetAim = (input.isAiming != 0) ? 1.0f : 0.0f;
    rig.aimTransition += (targetAim - rig.aimTransition) * std::min(1.0f, clampedDt * 5.0f);

    // 5. Vehicle Height Offset (+1.8m car, -0.5m bike, 0.0m on-foot)
    float targetVehOffset = 0.0f;
    if (input.isBike) {
        targetVehOffset = -0.5f;
    } else if (input.isCar) {
        targetVehOffset = 1.8f;
    }
    rig.vehicleHeightOffset += (targetVehOffset - rig.vehicleHeightOffset) * std::min(1.0f, clampedDt * 5.0f);

    // 6. Over-The-Shoulder Lateral Offset (+0.65m to the right)
    float shoulderOffsetX = std::cos(rig.currentHeadingYaw) * (0.65f * rig.aimTransition);
    float shoulderOffsetZ = std::sin(rig.currentHeadingYaw) * (0.65f * rig.aimTransition);

    float targetFocusX = input.posX + rig.lookAheadX + shoulderOffsetX;
    float targetFocusY = input.posY + 0.8f;
    float targetFocusZ = input.posZ + rig.lookAheadZ + shoulderOffsetZ;

    float focusDistSq = (targetFocusX - rig.smoothTargetX) * (targetFocusX - rig.smoothTargetX) +
                        (targetFocusZ - rig.smoothTargetZ) * (targetFocusZ - rig.smoothTargetZ);
    if (focusDistSq > 95.0f * 95.0f) {
        rig.smoothTargetX = targetFocusX;
        rig.smoothTargetY = targetFocusY;
        rig.smoothTargetZ = targetFocusZ;
    } else {
        rig.smoothTargetX += (targetFocusX - rig.smoothTargetX) * std::min(1.0f, clampedDt * 7.5f);
        rig.smoothTargetY += (targetFocusY - rig.smoothTargetY) * std::min(1.0f, clampedDt * 7.5f);
        rig.smoothTargetZ += (targetFocusZ - rig.smoothTargetZ) * std::min(1.0f, clampedDt * 7.5f);
    }

    // 7. Dynamic Camera Height and Distance Calculation
    float targetHeight = 25.0f;
    float zBackOffset = 12.8f;

    CameraMode currentMode = static_cast<CameraMode>(input.cameraMode >= 0 ? input.cameraMode : (int)rig.mode);

    if (currentMode == CameraMode::ChinatownHigh) {
        if (input.isCombat && speed < 5.0f) {
            targetHeight = 21.5f;
            zBackOffset = 11.2f;
        } else {
            targetHeight = std::clamp(24.5f + speed * 0.36f, 24.5f, 35.5f);
            zBackOffset = targetHeight * 0.52f;
        }
    } else if (currentMode == CameraMode::CinematicAngled) {
        targetHeight = std::clamp(19.0f + speed * 0.30f, 18.0f, 28.0f);
        zBackOffset = targetHeight * 0.76f;
    } else if (currentMode == CameraMode::StreetChase) {
        targetHeight = std::clamp(8.5f + speed * 0.14f, 8.0f, 13.5f);
        zBackOffset = targetHeight * 1.45f;
    } else if (currentMode == CameraMode::ThirdPersonLocked) {
        targetHeight = rig.lockHeight + rig.vehicleHeightOffset;
        zBackOffset = rig.lockDistance;
    }

    // Apply Shift+Wheel Zoom bias
    float zoomMultiplier = std::clamp((12.5f + rig.userZoomOffset) / 12.5f, 0.48f, 1.92f);
    targetHeight *= zoomMultiplier;
    zBackOffset *= zoomMultiplier;

    // Apply vehicle height clearance
    targetHeight += rig.vehicleHeightOffset;

    // CombatAim Rig Overrides (tight 5.5m distance + 4.2m tactical height)
    if (rig.aimTransition > 0.001f) {
        targetHeight = std::lerp(targetHeight, 4.2f + rig.vehicleHeightOffset * 0.5f, rig.aimTransition);
        zBackOffset = std::lerp(zBackOffset, 5.5f, rig.aimTransition);
    }

    // Flight & Stunt Air Altitude Follow
    float altitude = std::max(0.0f, input.posY);
    if (input.isAircraft || altitude > 1.8f) {
        targetHeight += std::min(26.0f, altitude * 0.95f);
        zBackOffset += std::min(18.0f, altitude * 0.55f);
    }

    rig.currentZoomHeight += (targetHeight - rig.currentZoomHeight) * std::min(1.0f, clampedDt * 4.5f);

    // 8. Oblique Yaw & Shortest-Arc Modular Interpolation
    const float baseObliqueYaw = -0.50f; // 2:00 clock angle
    float desiredYaw = baseObliqueYaw;

    if (currentMode == CameraMode::StreetChase && isVehicle) {
        if (speed > 1.5f) {
            rig.lastVehicleHeading = input.heading;
        }
        desiredYaw = rig.lastVehicleHeading;
    } else {
        float yawOffset = std::clamp(-vx * 0.007f + input.driftFactor * 0.12f, -0.18f, 0.18f);
        desiredYaw = baseObliqueYaw + yawOffset;
    }

    float yawDiff = desiredYaw - rig.currentHeadingYaw;
    while (yawDiff > 3.14159265f) yawDiff -= 6.2831853f;
    while (yawDiff < -3.14159265f) yawDiff += 6.2831853f;
    rig.currentHeadingYaw += yawDiff * std::min(1.0f, clampedDt * 4.5f);

    // 9. Ideal Orbit Coordinates
    float camOffsetX = -std::sin(rig.currentHeadingYaw) * zBackOffset;
    float camOffsetZ =  std::cos(rig.currentHeadingYaw) * zBackOffset;

    float desiredCamX = rig.smoothTargetX + camOffsetX;
    float desiredCamY = rig.smoothTargetY + rig.currentZoomHeight;
    float desiredCamZ = rig.smoothTargetZ + camOffsetZ;

    // 10. Anti-Clip Ray-AABB Building Occlusion Pullback
    float hitDist = RaycastOcclusionDistance(
        rig.smoothTargetX, rig.smoothTargetY, rig.smoothTargetZ,
        desiredCamX, desiredCamY, desiredCamZ,
        zBackOffset,
        buildings, buildingCount);

    if (hitDist < zBackOffset) {
        float clampedDist = std::max(2.2f, hitDist - 0.45f);
        float scale = clampedDist / zBackOffset;
        desiredCamX = rig.smoothTargetX + camOffsetX * scale;
        desiredCamY = rig.smoothTargetY + (desiredCamY - rig.smoothTargetY) * scale;
        desiredCamZ = rig.smoothTargetZ + camOffsetZ * scale;
    }

    // 11. Smooth Camera Position Lerp
    float camDistSq = (desiredCamX - rig.smoothPosX) * (desiredCamX - rig.smoothPosX) +
                      (desiredCamZ - rig.smoothPosZ) * (desiredCamZ - rig.smoothPosZ);
    if (camDistSq > 95.0f * 95.0f) {
        rig.smoothPosX = desiredCamX;
        rig.smoothPosY = desiredCamY;
        rig.smoothPosZ = desiredCamZ;
    } else {
        rig.smoothPosX += (desiredCamX - rig.smoothPosX) * std::min(1.0f, clampedDt * 8.5f);
        rig.smoothPosY += (desiredCamY - rig.smoothPosY) * std::min(1.0f, clampedDt * 8.5f);
        rig.smoothPosZ += (desiredCamZ - rig.smoothPosZ) * std::min(1.0f, clampedDt * 8.5f);
    }

    // 12. Trauma Camera Shake (Multi-Harmonic Sinusoidal Decay)
    float shakeX = 0.0f;
    float shakeY = 0.0f;
    float shakeZ = 0.0f;
    if (rig.cameraShakeAmount > 0.005f) {
        rig.cameraShakeTime += clampedDt * 38.0f;
        float s = rig.cameraShakeAmount;
        shakeX = std::sin(rig.cameraShakeTime * 1.7f) * s * 0.85f;
        shakeY = std::cos(rig.cameraShakeTime * 2.3f) * s * 0.55f;
        shakeZ = std::sin(rig.cameraShakeTime * 2.9f) * s * 0.85f;
        rig.cameraShakeAmount = std::max(0.0f, rig.cameraShakeAmount - clampedDt * 2.6f);
    }

    // 13. High-Speed Drift Roll (Banking on Z-axis)
    float targetRoll = std::clamp(input.driftFactor * 0.045f, -0.06f, 0.06f);
    rig.currentDriftRoll += (targetRoll - rig.currentDriftRoll) * std::min(1.0f, clampedDt * 6.0f);

    // 14. Populate Output Struct
    output.eyeX = rig.smoothPosX + shakeX;
    output.eyeY = rig.smoothPosY + shakeY;
    output.eyeZ = rig.smoothPosZ + shakeZ;

    output.targetX = rig.smoothTargetX;
    output.targetY = rig.smoothTargetY;
    output.targetZ = rig.smoothTargetZ;

    output.fovy = std::lerp(55.0f, 48.0f, rig.aimTransition);
    output.roll = rig.currentDriftRoll;
    output.currentYaw = rig.currentHeadingYaw;
    output.currentHeight = rig.currentZoomHeight;
    output.aimTransition = rig.aimTransition;
}

void CameraSystem::Update(float dt,
                          CameraRig& rig,
                          Camera3D& camera,
                          const VehicleInstance& playerVehicle,
                          const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                          size_t buildingCount,
                          bool isGameplay) {
    if (isGameplay) {
        if (!IsCursorHidden()) {
            DisableCursor();
        }

        // 'C' or 'V' Key cycles camera modes
        if (IsKeyPressed(KEY_C) || IsKeyPressed(KEY_V)) {
            CycleMode(rig);
        }

        // Shift + Wheel smooth distance zoom (6m to 24m)
        if (IsKeyDown(KEY_LEFT_SHIFT) || IsKeyDown(KEY_RIGHT_SHIFT)) {
            float wheel = GetMouseWheelMove();
            if (std::abs(wheel) > 0.001f) {
                AdjustZoom(rig, -wheel * 1.5f);
            }
        }

        rig.isAiming = IsMouseButtonDown(MOUSE_BUTTON_RIGHT);
        rig.rigType = rig.isAiming ? CameraRigType::CombatAim : CameraRigType::Normal;
    } else {
        if (IsCursorHidden()) {
            EnableCursor();
        }
        rig.isAiming = false;
        rig.rigType = CameraRigType::Normal;
    }

    // Build frame input
    CameraFrameInput in{};
    in.dt = dt;
    in.posX = playerVehicle.posX;
    in.posY = playerVehicle.posY;
    in.posZ = playerVehicle.posZ;
    in.velX = -std::sin(playerVehicle.rotationY) * playerVehicle.forwardSpeed;
    in.velY = 0.0f;
    in.velZ =  std::cos(playerVehicle.rotationY) * playerVehicle.forwardSpeed;
    in.heading = playerVehicle.rotationY;
    in.driftFactor = 0.0f; // Native vehicle system drift
    in.cameraMode = (int32_t)rig.mode;
    in.isCombat = 0;
    in.inVehicle = playerVehicle.active ? 1 : 0;
    in.isAircraft = 0;
    in.isCar = (playerVehicle.active && playerVehicle.typeId != (uint8_t)VehicleType::Superbike) ? 1 : 0;
    in.isBike = (playerVehicle.active && playerVehicle.typeId == (uint8_t)VehicleType::Superbike) ? 1 : 0;
    in.isAiming = rig.isAiming ? 1 : 0;

    CameraFrameOutput out{};
    UpdateFrame(dt, rig, in, out, buildings, buildingCount);

    camera.position = Vector3{out.eyeX, out.eyeY, out.eyeZ};
    camera.target   = Vector3{out.targetX, out.targetY, out.targetZ};
    camera.fovy     = out.fovy;
}

} // namespace RetroEngine
