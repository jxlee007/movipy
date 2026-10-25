#include "../include/world_proc_gen.h"
#include <cmath>

namespace RetroEngine {

uint32_t WorldProcGen::HashCoords(int x, int z, uint32_t seed) {
    uint32_t h = seed ^ (static_cast<uint32_t>(x) * 374761393u) ^ (static_cast<uint32_t>(z) * 668265263u);
    h = (h ^ (h >> 13)) * 1274126177u;
    return h ^ (h >> 16);
}

float WorldProcGen::RandomFloat(uint32_t& state, float minVal, float maxVal) {
    state ^= state << 13;
    state ^= state >> 17;
    state ^= state << 5;
    float norm = static_cast<float>(state & 0x00FFFFFF) / static_cast<float>(0x00FFFFFF);
    return minVal + norm * (maxVal - minVal);
}

void WorldProcGen::GenerateDistrict(const GenerationParams& params,
                                     std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                                     size_t& buildingCount,
                                     std::array<RoadWaypoint, MAX_ROAD_WAYPOINTS>& waypoints,
                                     size_t& waypointCount) {
    buildingCount = 0;
    waypointCount = 0;

    // 1. GENERATE ROAD GRID WAYPOINTS (Two-Way Traffic Network)
    // 6 Major East-West Avenues & 6 Major North-South Boulevards
    constexpr int GRID_LINES = 6;
    constexpr float GRID_EXTENT = 600.0f; // Core playable area (-600m to +600m)
    constexpr float STEP = (GRID_EXTENT * 2.0f) / (GRID_LINES - 1);
    constexpr float LANE_OFFSET = 4.0f;

    // Create waypoints along primary corridors
    for (int line = 0; line < GRID_LINES && waypointCount + 8 <= MAX_ROAD_WAYPOINTS; ++line) {
        float fixedCoord = -GRID_EXTENT + line * STEP;

        // East-bound lane (+X) and West-bound lane (-X) along Z = fixedCoord
        for (int step = 0; step < 4 && waypointCount + 4 <= MAX_ROAD_WAYPOINTS; ++step) {
            float xPos = -GRID_EXTENT + step * (GRID_EXTENT * 2.0f / 3.0f);

            // Forward lane (+X)
            RoadWaypoint& wpFwd = waypoints[waypointCount++];
            wpFwd.posX = xPos;
            wpFwd.posZ = fixedCoord + LANE_OFFSET;
            wpFwd.dirX = 1.0f;
            wpFwd.dirZ = 0.0f;
            wpFwd.speedLimit = 26.0f;
            wpFwd.isIntersection = (step == 0 || step == 3) ? 1 : 0;

            // Reverse lane (-X)
            RoadWaypoint& wpRev = waypoints[waypointCount++];
            wpRev.posX = xPos;
            wpRev.posZ = fixedCoord - LANE_OFFSET;
            wpRev.dirX = -1.0f;
            wpRev.dirZ = 0.0f;
            wpRev.speedLimit = 26.0f;
            wpRev.isIntersection = wpFwd.isIntersection;
        }

        // North-bound lane (+Z) and South-bound lane (-Z) along X = fixedCoord
        for (int step = 0; step < 4 && waypointCount + 4 <= MAX_ROAD_WAYPOINTS; ++step) {
            float zPos = -GRID_EXTENT + step * (GRID_EXTENT * 2.0f / 3.0f);

            // North lane (+Z)
            RoadWaypoint& wpNorth = waypoints[waypointCount++];
            wpNorth.posX = fixedCoord - LANE_OFFSET;
            wpNorth.posZ = zPos;
            wpNorth.dirX = 0.0f;
            wpNorth.dirZ = 1.0f;
            wpNorth.speedLimit = 26.0f;
            wpNorth.isIntersection = (step == 0 || step == 3) ? 1 : 0;

            // South lane (-Z)
            RoadWaypoint& wpSouth = waypoints[waypointCount++];
            wpSouth.posX = fixedCoord + LANE_OFFSET;
            wpSouth.posZ = zPos;
            wpSouth.dirX = 0.0f;
            wpSouth.dirZ = -1.0f;
            wpSouth.speedLimit = 26.0f;
            wpSouth.isIntersection = wpNorth.isIntersection;
        }
    }

    // Connect sequential waypoint indices
    for (size_t i = 0; i < waypointCount; ++i) {
        waypoints[i].nextIndices[0] = static_cast<uint16_t>((i + 2) % waypointCount);
        waypoints[i].nextIndices[1] = static_cast<uint16_t>((i + 4) % waypointCount);
        waypoints[i].nextCount = 2;
    }

    // 2. GENERATE PROCEDURAL CUBE BUILDINGS (Option B Street Parcels)
    // Subdivide district into city blocks between road avenues
    const float setback = (params.roadWidth * 0.5f) + params.sidewalkWidth;
    const float blockWidth = params.gridSpacing - (setback * 2.0f);

    for (int bx = -4; bx <= 4; ++bx) {
        for (int bz = -4; bz <= 4; ++bz) {
            if (buildingCount >= MAX_BUILDINGS) break;

            float blockCenterX = bx * params.gridSpacing;
            float blockCenterZ = bz * params.gridSpacing;

            // Leave the central plaza / player spawn open
            if (std::abs(bx) == 0 && std::abs(bz) == 0) {
                continue;
            }

            uint32_t blockSeed = HashCoords(bx, bz, params.seed);

            // Determine district type based on radial distance from center
            float distFromCenter = std::sqrt(blockCenterX * blockCenterX + blockCenterZ * blockCenterZ);
            uint8_t district = 0;
            if (blockCenterX > 150.0f) district = 3;       // Ocean Beach (Pastel Art Deco)
            else if (distFromCenter < 250.0f) district = 0; // Downtown Core (Towers)
            else if (blockCenterZ < -150.0f) district = 1;  // Port Marina (Warehouses)
            else district = 2;                             // Little Haiti (Mid-rise)

            // Subdivide each block into 2 to 4 parcel lots
            int lotsPerBlock = 2 + (blockSeed % 3);
            for (int lot = 0; lot < lotsPerBlock; ++lot) {
                if (buildingCount >= MAX_BUILDINGS) break;

                float subX = ((lot % 2 == 0) ? -1.0f : 1.0f) * (blockWidth * 0.25f);
                float subZ = ((lot / 2 == 0) ? -1.0f : 1.0f) * (blockWidth * 0.25f);

                float lotCenterX = blockCenterX + subX;
                float lotCenterZ = blockCenterZ + subZ;

                float lotW = RandomFloat(blockSeed, blockWidth * 0.35f, blockWidth * 0.45f);
                float lotD = RandomFloat(blockSeed, blockWidth * 0.35f, blockWidth * 0.45f);

                // Heights vary by district
                float hMin = params.minBuildingHeight;
                float hMax = params.maxBuildingHeight;
                if (district == 0) { // Downtown
                    hMin = 30.0f; hMax = 80.0f;
                } else if (district == 3) { // Ocean Beach
                    hMin = 14.0f; hMax = 28.0f;
                } else if (district == 1) { // Port Marina
                    hMin = 8.0f; hMax = 18.0f;
                } else { // Mid-town
                    hMin = 16.0f; hMax = 38.0f;
                }

                float height = RandomFloat(blockSeed, hMin, hMax);

                BuildingInstance& b = buildings[buildingCount++];
                b.active = 1;
                b.districtId = district;
                b.minX = lotCenterX - lotW * 0.5f;
                b.maxX = lotCenterX + lotW * 0.5f;
                b.minZ = lotCenterZ - lotD * 0.5f;
                b.maxZ = lotCenterZ + lotD * 0.5f;
                b.height = height;

                // 1980s Cel-Shaded Pastel/Neon Palettes
                switch (district) {
                    case 0: // Downtown Neon Glass
                        b.wallColorR = 30;  b.wallColorG = 50;  b.wallColorB = 85;
                        b.roofColorR = 0;   b.roofColorG = 229; b.roofColorB = 255; // Neon Cyan
                        break;
                    case 3: // Ocean Beach Art Deco Pastel
                        b.wallColorR = 248; b.wallColorG = 200; b.wallColorB = 210; // Pastel Pink
                        b.roofColorR = 0;   b.roofColorG = 200; b.roofColorB = 180; // Turquoise
                        break;
                    case 1: // Port Marina Warehouses
                        b.wallColorR = 120; b.wallColorG = 130; b.wallColorB = 140; // Steel grey
                        b.roofColorR = 180; b.roofColorG = 70;  b.roofColorB = 40;  // Rust orange
                        break;
                    default: // Little Haiti & Suburban Storefronts
                        b.wallColorR = 210; b.wallColorG = 180; b.wallColorB = 140; // Weathered stucco
                        b.roofColorR = 220; b.roofColorG = 90;  b.roofColorB = 60;  // Terracotta
                        break;
                }
            }
        }
    }
}

} // namespace RetroEngine
