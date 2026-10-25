#pragma once

#include "engine_types.h"
#include <raylib.h>

namespace RetroEngine {

class CameraSystem {
public:
    static void Init(CameraRig& rig, Camera3D& camera);

    static void Update(float dt,
                       CameraRig& rig,
                       Camera3D& camera,
                       const VehicleInstance& playerVehicle,
                       const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                       size_t buildingCount,
                       bool isGameplay);

    static void CycleDistance(CameraRig& rig);

private:
    static constexpr float DISTANCE_PRESETS[3] = {6.0f, 14.0f, 24.0f};
    static constexpr float PITCH_MIN           = 0.12f;  // ~7° (keep road visible)
    static constexpr float PITCH_MAX           = 1.25f;  // ~71° (bird's-eye limit)
    static constexpr float MOUSE_SENSITIVITY   = 0.003f;

    static float RaycastOcclusionDistance(
        float startX, float startY, float startZ,
        float targetX, float targetY, float targetZ,
        float maxDist,
        const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
        size_t buildingCount);
};

} // namespace RetroEngine
