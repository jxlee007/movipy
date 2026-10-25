#include "../include/camera_system.h"
#include <cmath>
#include <algorithm>

namespace RetroEngine {

void CameraSystem::Init(CameraRig& rig, Camera3D& camera) {
    rig.yaw = 0.0f;
    rig.pitch = 0.45f;
    rig.targetYaw = 0.0f;
    rig.targetPitch = 0.45f;
    rig.distanceIndex = 1; // Medium (14m)
    rig.actualDistance = DISTANCE_PRESETS[1];
    rig.targetDistance = DISTANCE_PRESETS[1];

    rig.smoothPosX = 0.0f;
    rig.smoothPosY = 8.5f;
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

void CameraSystem::CycleDistance(CameraRig& rig) {
    rig.distanceIndex = (rig.distanceIndex + 1) % 3;
    rig.targetDistance = DISTANCE_PRESETS[rig.distanceIndex];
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

    dirX /= len;
    dirY /= len;
    dirZ /= len;

    float nearestHit = maxDist;

    // Ray vs AABB Slab Intersection Test
    for (size_t i = 0; i < buildingCount; ++i) {
        const auto& b = buildings[i];
        if (!b.active) continue;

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

void CameraSystem::Update(float dt,
                          CameraRig& rig,
                          Camera3D& camera,
                          const VehicleInstance& playerVehicle,
                          const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                          size_t buildingCount,
                          bool isGameplay) {
    // 1. Mouse Capture & Mode Toggle
    if (isGameplay) {
        if (!IsCursorHidden()) {
            DisableCursor();
        }

        // 'C' Key toggles between ThirdPersonLocked (auto-follow) and ThirdPersonOrbit (free look)
        if (IsKeyPressed(KEY_C)) {
            if (rig.mode == CameraMode::ThirdPersonLocked) {
                rig.mode = CameraMode::ThirdPersonOrbit;
                rig.targetYaw = 0.0f;
                rig.targetPitch = 0.45f;
            } else {
                rig.mode = CameraMode::ThirdPersonLocked;
            }
        }
    } else {
        if (IsCursorHidden()) {
            EnableCursor();
        }
    }

    // 2. Camera Execution by Mode
    if (rig.mode == CameraMode::ThirdPersonLocked) {
        // --- MODE A: LOCKED AUTO-FOLLOW (6m behind player head, chest target) ---
        float heading = playerVehicle.rotationY;
        float targetCamX = playerVehicle.posX - std::sin(heading) * rig.lockDistance;
        float targetCamY = playerVehicle.posY + rig.lockHeight;
        float targetCamZ = playerVehicle.posZ - std::cos(heading) * rig.lockDistance;

        // Chest target point (Y + 1.1m)
        float chestX = playerVehicle.posX;
        float chestY = playerVehicle.posY + 1.1f;
        float chestZ = playerVehicle.posZ;

        // Anti-clip raycast to ensure camera doesn't penetrate walls
        float hitDist = RaycastOcclusionDistance(
            chestX, chestY, chestZ,
            targetCamX, targetCamY, targetCamZ,
            rig.lockDistance,
            buildings, buildingCount);

        if (hitDist < rig.lockDistance) {
            float occludedDist = std::max(1.8f, hitDist - 0.45f);
            float scale = occludedDist / rig.lockDistance;
            targetCamX = chestX + (targetCamX - chestX) * scale;
            targetCamY = chestY + (targetCamY - chestY) * scale;
            targetCamZ = chestZ + (targetCamZ - chestZ) * scale;
        }

        // Framerate-independent exponential smoothing
        float lerpFactor = 1.0f - std::exp(-dt / rig.lockSmoothing);

        rig.smoothPosX += (targetCamX - rig.smoothPosX) * lerpFactor;
        rig.smoothPosY += (targetCamY - rig.smoothPosY) * lerpFactor;
        rig.smoothPosZ += (targetCamZ - rig.smoothPosZ) * lerpFactor;

        rig.smoothTargetX += (chestX - rig.smoothTargetX) * lerpFactor;
        rig.smoothTargetY += (chestY - rig.smoothTargetY) * lerpFactor;
        rig.smoothTargetZ += (chestZ - rig.smoothTargetZ) * lerpFactor;

        camera.position = Vector3{rig.smoothPosX, rig.smoothPosY, rig.smoothPosZ};
        camera.target   = Vector3{rig.smoothTargetX, rig.smoothTargetY, rig.smoothTargetZ};
    } else {
        // --- MODE B: FREE MOUSE ORBIT ---
        if (isGameplay) {
            Vector2 mouseDelta = GetMouseDelta();
            rig.targetYaw   -= mouseDelta.x * MOUSE_SENSITIVITY;
            rig.targetPitch += mouseDelta.y * MOUSE_SENSITIVITY;
            rig.targetPitch  = std::clamp(rig.targetPitch, PITCH_MIN, PITCH_MAX);

            // 'V' Key cycles camera distance presets (Close 6m / Medium 14m / Far 24m)
            if (IsKeyPressed(KEY_V)) {
                CycleDistance(rig);
            }
        }

        // Smooth Angular & Distance Interpolation
        rig.yaw   += (rig.targetYaw - rig.yaw) * std::min(1.0f, rig.rotLerpRate * dt);
        rig.pitch += (rig.targetPitch - rig.pitch) * std::min(1.0f, rig.rotLerpRate * dt);
        rig.actualDistance += (rig.targetDistance - rig.actualDistance) * std::min(1.0f, rig.distLerpRate * dt);

        // Velocity Look-Ahead
        float speed = std::abs(playerVehicle.forwardSpeed);
        float lookAheadDist = 2.5f + speed * 0.18f;
        float leadRot = playerVehicle.rotationY;

        float desiredTargetX = playerVehicle.posX + std::sin(leadRot) * lookAheadDist;
        float desiredTargetY = playerVehicle.posY + 1.3f;
        float desiredTargetZ = playerVehicle.posZ + std::cos(leadRot) * lookAheadDist;

        float pivotX = playerVehicle.posX;
        float pivotY = playerVehicle.posY + 1.4f;
        float pivotZ = playerVehicle.posZ;

        // Compute Ideal Orbit Position on Spherical Dome
        float totalYaw = playerVehicle.rotationY + rig.yaw;
        float cosPitch = std::cos(rig.pitch);
        float sinPitch = std::sin(rig.pitch);

        float idealOffX = -std::sin(totalYaw) * cosPitch * rig.actualDistance;
        float idealOffY =  sinPitch * rig.actualDistance;
        float idealOffZ = -std::cos(totalYaw) * cosPitch * rig.actualDistance;

        float idealCamX = pivotX + idealOffX;
        float idealCamY = pivotY + idealOffY;
        float idealCamZ = pivotZ + idealOffZ;

        // Anti-Clip Raycast Collision vs Buildings
        float hitDist = RaycastOcclusionDistance(
            pivotX, pivotY, pivotZ,
            idealCamX, idealCamY, idealCamZ,
            rig.actualDistance,
            buildings, buildingCount);

        if (hitDist < rig.actualDistance) {
            float occludedDist = std::max(2.0f, hitDist - 0.55f);
            float scale = occludedDist / rig.actualDistance;
            idealCamX = pivotX + idealOffX * scale;
            idealCamY = pivotY + idealOffY * scale;
            idealCamZ = pivotZ + idealOffZ * scale;
        }

        // Smooth Lerp Camera Position and Target
        float posLerp = std::min(1.0f, rig.posLerpRate * dt);
        rig.smoothPosX += (idealCamX - rig.smoothPosX) * posLerp;
        rig.smoothPosY += (idealCamY - rig.smoothPosY) * posLerp;
        rig.smoothPosZ += (idealCamZ - rig.smoothPosZ) * posLerp;

        rig.smoothTargetX += (desiredTargetX - rig.smoothTargetX) * posLerp;
        rig.smoothTargetY += (desiredTargetY - rig.smoothTargetY) * posLerp;
        rig.smoothTargetZ += (desiredTargetZ - rig.smoothTargetZ) * posLerp;

        camera.position = Vector3{rig.smoothPosX, rig.smoothPosY, rig.smoothPosZ};
        camera.target   = Vector3{rig.smoothTargetX, rig.smoothTargetY, rig.smoothTargetZ};
    }
}

} // namespace RetroEngine
