#pragma once

#include "engine_types.h"
#include <raylib.h>
#include <cstdint>

namespace RetroEngine {

#pragma pack(push, 1)
struct CameraFrameInput {
    float dt;
    float posX, posY, posZ;
    float velX, velY, velZ;
    float heading;
    float driftFactor;
    int32_t cameraMode;      // 0: ChinatownHigh, 1: CinematicAngled, 2: StreetChase, 3: ThirdPersonOrbit, 4: ThirdPersonLocked
    uint8_t isCombat;
    uint8_t inVehicle;
    uint8_t isAircraft;
    uint8_t isCar;
    uint8_t isBike;
    uint8_t isAiming;
    uint8_t padding[2];
    float mouseDeltaX;
    float mouseDeltaY;
    float zoomDelta;
    float traumaAmount;
};

struct CameraFrameOutput {
    float eyeX, eyeY, eyeZ;
    float targetX, targetY, targetZ;
    float fovy;
    float roll;
    float currentYaw;
    float currentHeight;
    float aimTransition;
};
#pragma pack(pop)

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

    static void UpdateFrame(float dt,
                            CameraRig& rig,
                            const CameraFrameInput& input,
                            CameraFrameOutput& output,
                            const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                            size_t buildingCount);

    static void CycleMode(CameraRig& rig);
    static void SetMode(CameraRig& rig, CameraMode mode);
    static void CycleDistance(CameraRig& rig);
    static void AdjustZoom(CameraRig& rig, float delta);
    static void AddTrauma(CameraRig& rig, float amount);

    static float RaycastOcclusionDistance(
        float startX, float startY, float startZ,
        float targetX, float targetY, float targetZ,
        float maxDist,
        const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
        size_t buildingCount);

private:
    static constexpr float DISTANCE_PRESETS[3] = {6.0f, 14.0f, 24.0f};
    static constexpr float DISTANCE_MIN        = 6.0f;
    static constexpr float DISTANCE_MAX        = 24.0f;
    static constexpr float PITCH_MIN           = 0.12f;  // ~7° (keep road visible)
    static constexpr float PITCH_MAX           = 1.25f;  // ~71° (bird's-eye limit)
    static constexpr float MOUSE_SENSITIVITY   = 0.003f;
    static constexpr int   MAX_BUILDING_CHECKS = 32;
};

} // namespace RetroEngine
