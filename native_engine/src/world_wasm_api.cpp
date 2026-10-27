// ==============================================================================
// Grand Theft Argon - WebAssembly C-ABI Export: Procedural World & Road Network
// Exposes procedural city layout, parcel lots, and road waypoints to WebAssembly
// ==============================================================================

#include "../include/engine_types.h"
#include "../include/world_proc_gen.h"
#include <algorithm>
#include <cstring>

namespace {
    std::array<RetroEngine::BuildingInstance, RetroEngine::MAX_BUILDINGS> s_Buildings;
    size_t s_BuildingCount = 0;

    std::array<RetroEngine::RoadWaypoint, RetroEngine::MAX_ROAD_WAYPOINTS> s_Waypoints;
    size_t s_WaypointCount = 0;

    bool s_WorldGenerated = false;
}

#pragma pack(push, 1)
struct WasmBuildingOutput {
    uint8_t  active;
    uint8_t  districtId;
    float    minX, maxX;
    float    minZ, maxZ;
    float    height;
    uint8_t  wallR, wallG, wallB;
    uint8_t  roofR, roofG, roofB;
};

struct WasmWaypointOutput {
    float    posX, posZ;
    float    dirX, dirZ;
    float    speedLimit;
    uint16_t nextIndices[3];
    uint8_t  nextCount;
    uint8_t  isIntersection;
};
#pragma pack(pop)

extern "C" {

void WasmWorld_GenerateDistrict(uint32_t seed, float gridSpacing, float roadWidth) {
    RetroEngine::WorldProcGen::GenerationParams params;
    params.seed = (seed != 0) ? seed : 1986;
    if (gridSpacing > 10.0f) params.gridSpacing = gridSpacing;
    if (roadWidth > 2.0f) params.roadWidth = roadWidth;

    RetroEngine::WorldProcGen::GenerateDistrict(params, s_Buildings, s_BuildingCount, s_Waypoints, s_WaypointCount);
    s_WorldGenerated = true;
}

int WasmWorld_GetBuildingCount() {
    if (!s_WorldGenerated) {
        WasmWorld_GenerateDistrict(1986, 120.0f, 16.0f);
    }
    return static_cast<int>(s_BuildingCount);
}

int WasmWorld_GetBuildings(WasmBuildingOutput* outBuffer, int maxCount) {
    if (!s_WorldGenerated) {
        WasmWorld_GenerateDistrict(1986, 120.0f, 16.0f);
    }
    if (!outBuffer || maxCount <= 0) return 0;

    int count = std::min<int>(maxCount, static_cast<int>(s_BuildingCount));
    for (int i = 0; i < count; ++i) {
        const auto& b = s_Buildings[i];
        outBuffer[i].active = b.active;
        outBuffer[i].districtId = b.districtId;
        outBuffer[i].minX = b.minX;
        outBuffer[i].maxX = b.maxX;
        outBuffer[i].minZ = b.minZ;
        outBuffer[i].maxZ = b.maxZ;
        outBuffer[i].height = b.height;
        outBuffer[i].wallR = b.wallColorR;
        outBuffer[i].wallG = b.wallColorG;
        outBuffer[i].wallB = b.wallColorB;
        outBuffer[i].roofR = b.roofColorR;
        outBuffer[i].roofG = b.roofColorG;
        outBuffer[i].roofB = b.roofColorB;
    }
    return count;
}

int WasmWorld_GetWaypointCount() {
    if (!s_WorldGenerated) {
        WasmWorld_GenerateDistrict(1986, 120.0f, 16.0f);
    }
    return static_cast<int>(s_WaypointCount);
}

int WasmWorld_GetWaypoints(WasmWaypointOutput* outBuffer, int maxCount) {
    if (!s_WorldGenerated) {
        WasmWorld_GenerateDistrict(1986, 120.0f, 16.0f);
    }
    if (!outBuffer || maxCount <= 0) return 0;

    int count = std::min<int>(maxCount, static_cast<int>(s_WaypointCount));
    for (int i = 0; i < count; ++i) {
        const auto& wp = s_Waypoints[i];
        outBuffer[i].posX = wp.posX;
        outBuffer[i].posZ = wp.posZ;
        outBuffer[i].dirX = wp.dirX;
        outBuffer[i].dirZ = wp.dirZ;
        outBuffer[i].speedLimit = wp.speedLimit;
        outBuffer[i].nextIndices[0] = wp.nextIndices[0];
        outBuffer[i].nextIndices[1] = wp.nextIndices[1];
        outBuffer[i].nextIndices[2] = wp.nextIndices[2];
        outBuffer[i].nextCount = wp.nextCount;
        outBuffer[i].isIntersection = wp.isIntersection;
    }
    return count;
}

} // extern "C"
