#pragma once

#include "engine_types.h"
#include <raylib.h>

namespace RetroEngine {

class WorldSystem {
public:
    static void Init(const std::array<BuildingInstance, MAX_BUILDINGS>& buildings, size_t buildingCount);
    static void Render3D(const std::array<BuildingInstance, MAX_BUILDINGS>& buildings, 
                         size_t buildingCount, 
                         const Camera3D& camera,
                         bool celShading);

    static bool CheckBuildingCollision(float x, float z, float radius, 
                                       const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                                       size_t buildingCount,
                                       float& outPushX, float& outPushZ);

    static float GetGroundHeight(float x, float z);
    static bool IsWater(float x, float z);
};

} // namespace RetroEngine
