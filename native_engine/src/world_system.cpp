#include "../include/world_system.h"
#include <raymath.h>

namespace RetroEngine {

void WorldSystem::Init(const std::array<BuildingInstance, MAX_BUILDINGS>&, size_t) {
    // Zero dynamic allocations; static geometry structures are pre-configured
}

float WorldSystem::GetGroundHeight(float, float) {
    return 0.0f; // Flat district plane
}

bool WorldSystem::IsWater(float x, float z) {
    // 1. Boundary clamp: outside playable 1600m x 900m world
    if (std::abs(x) > 800.0f || std::abs(z) > 450.0f) {
        return true;
    }
    // 2. Bridge Deck Drivable Corridor exception over Yamuna River
    if (std::abs(z - (-110.0f)) <= 14.0f && x >= 320.0f && x <= 520.0f) {
        return false;
    }
    // 3. Diagonal Yamuna River corridor: center line x = 400.0 + 0.35 * z, half-width 70.0m
    return std::abs(x - (400.0f + 0.35f * z)) < 70.0f;
}

bool WorldSystem::CheckBuildingCollision(float x, float z, float radius, 
                                        const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                                        size_t buildingCount,
                                        float& outPushX, float& outPushZ) {
    outPushX = 0.0f;
    outPushZ = 0.0f;

    for (size_t i = 0; i < buildingCount; ++i) {
        const auto& b = buildings[i];
        if (!b.active) continue;

        // Expanded AABB check
        if (x + radius < b.minX || x - radius > b.maxX ||
            z + radius < b.minZ || z - radius > b.maxZ) {
            continue;
        }

        // Clamp circle center to box bounds
        float closestX = std::clamp(x, b.minX, b.maxX);
        float closestZ = std::clamp(z, b.minZ, b.maxZ);

        float dx = x - closestX;
        float dz = z - closestZ;
        float distSq = dx * dx + dz * dz;

        if (distSq < radius * radius && distSq > 0.0001f) {
            float dist = std::sqrt(distSq);
            float overlap = radius - dist;
            outPushX = (dx / dist) * overlap;
            outPushZ = (dz / dist) * overlap;
            return true;
        } else if (distSq <= 0.0001f) {
            // Inside box, push out along shortest axis
            float left   = x - b.minX;
            float right  = b.maxX - x;
            float top    = z - b.minZ;
            float bottom = b.maxZ - z;
            float minVal = std::min({left, right, top, bottom});

            if (minVal == left)        outPushX = -(radius + left);
            else if (minVal == right)  outPushX = (radius + right);
            else if (minVal == top)    outPushZ = -(radius + top);
            else                       outPushZ = (radius + bottom);
            return true;
        }
    }
    return false;
}

void WorldSystem::Render3D(const std::array<BuildingInstance, MAX_BUILDINGS>& buildings, 
                           size_t buildingCount, 
                           const Camera3D&,
                           bool celShading) {
    // 1. ASPHALT GROUND PLANE (Argon City Charcoal)
    DrawPlane(Vector3{0.0f, -0.05f, 0.0f}, Vector2{1200.0f, 1200.0f}, Color{35, 38, 46, 255});

    // 2. OCEAN WATER ON EAST COAST
    DrawCubeV(Vector3{750.0f, -0.2f, 0.0f}, Vector3{600.0f, 0.2f, 1200.0f}, Color{19, 75, 95, 255});

    // 3. ROAD NETWORK (Street Grid Markings)
    constexpr int GRID_LINES = 6;
    constexpr float GRID_EXTENT = 600.0f;
    constexpr float STEP = (GRID_EXTENT * 2.0f) / (GRID_LINES - 1);

    for (int i = 0; i < GRID_LINES; ++i) {
        float coord = -GRID_EXTENT + i * STEP;
        // East-West Roadway
        DrawCubeV(Vector3{0.0f, 0.01f, coord}, Vector3{1200.0f, 0.02f, 16.0f}, Color{45, 48, 56, 255});
        // Center Yellow Dash
        DrawCubeV(Vector3{0.0f, 0.02f, coord}, Vector3{1200.0f, 0.02f, 0.4f}, Color{255, 204, 0, 200});

        // North-South Roadway
        DrawCubeV(Vector3{coord, 0.01f, 0.0f}, Vector3{16.0f, 0.02f, 1200.0f}, Color{45, 48, 56, 255});
        // Center Yellow Dash
        DrawCubeV(Vector3{coord, 0.02f, 0.0f}, Vector3{0.4f, 0.02f, 1200.0f}, Color{255, 204, 0, 200});
    }

    // 4. RENDER BUILDINGS WITH COMIC CEL-SHADED INK OUTLINES
    for (size_t i = 0; i < buildingCount; ++i) {
        const auto& b = buildings[i];
        if (!b.active) continue;

        float width = b.maxX - b.minX;
        float depth = b.maxZ - b.minZ;
        float centerX = b.minX + width * 0.5f;
        float centerZ = b.minZ + depth * 0.5f;
        float centerY = b.height * 0.5f;

        Vector3 pos{centerX, centerY, centerZ};
        Vector3 size{width, b.height, depth};

        // Solid Body with district coloring
        Color wallColor{b.wallColorR, b.wallColorG, b.wallColorB, 255};
        DrawCubeV(pos, size, wallColor);

        // Roof Accent Slab
        Vector3 roofPos{centerX, b.height + 0.1f, centerZ};
        Vector3 roofSize{width + 0.4f, 0.2f, depth + 0.4f};
        Color roofColor{b.roofColorR, b.roofColorG, b.roofColorB, 255};
        DrawCubeV(roofPos, roofSize, roofColor);

        // Graphic Novel Black Ink Linework (Grand Theft Argon Style)
        if (celShading) {
            DrawCubeWiresV(pos, size, Color{10, 10, 18, 255});
            DrawCubeWiresV(roofPos, roofSize, Color{10, 10, 18, 255});
        }
    }
}

} // namespace RetroEngine
