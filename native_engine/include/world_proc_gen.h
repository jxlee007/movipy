#pragma once

#include "engine_types.h"

namespace RetroEngine {

class WorldProcGen {
public:
    struct GenerationParams {
        uint32_t seed{1986};
        float    gridSpacing{120.0f};    // Distance between street centerlines
        float    roadWidth{16.0f};       // Width of street corridor
        float    sidewalkWidth{3.0f};    // Sidewalk border
        float    minBuildingHeight{8.0f};
        float    maxBuildingHeight{65.0f};
    };

    static void GenerateDistrict(const GenerationParams& params,
                                 std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                                 size_t& buildingCount,
                                 std::array<RoadWaypoint, MAX_ROAD_WAYPOINTS>& waypoints,
                                 size_t& waypointCount);

private:
    static uint32_t HashCoords(int x, int z, uint32_t seed);
    static float RandomFloat(uint32_t& state, float minVal, float maxVal);
};

} // namespace RetroEngine
