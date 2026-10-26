#include "../include/vehicle_system.h"
#include <cstring>
#include <algorithm>

#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#define WASM_EXPORT EMSCRIPTEN_KEEPALIVE
#else
#define WASM_EXPORT
#endif

namespace {
    std::array<RetroEngine::VehicleInstance, RetroEngine::MAX_VEHICLES> g_wasmVehicles{};
    std::array<RetroEngine::RoadWaypoint, RetroEngine::MAX_ROAD_WAYPOINTS> g_wasmWaypoints{};
    size_t g_wasmWaypointCount = 0;
    std::array<RetroEngine::BuildingInstance, RetroEngine::MAX_BUILDINGS> g_wasmBuildingPool{};
    size_t g_wasmBuildingCount = 0;
    RetroEngine::GameEngineState g_wasmState{};
}

#pragma pack(push, 1)
struct WasmVehicleInput {
    float dt;
    float throttle;
    float steer;
    uint8_t handbrake;
    uint8_t padding[3];
};

struct WasmVehicleOutput {
    float posX, posY, posZ;
    float vx, vy, vz;
    float rotationY;
    float forwardSpeed;
    float steerAngle;
    float driftAngle;
    int16_t health;
    uint8_t active;
    uint8_t typeId;
    uint8_t isPolice;
    uint8_t isWrecked;
    uint8_t isExploded;
    uint8_t padding;
};
#pragma pack(pop)

extern "C" {

WASM_EXPORT void WasmVehicle_Init() {
    RetroEngine::VehicleSystem::Init(g_wasmVehicles, g_wasmWaypoints, g_wasmWaypointCount);
    g_wasmState = RetroEngine::GameEngineState{};
}

WASM_EXPORT void WasmVehicle_Update(float dt) {
    RetroEngine::VehicleSystem::Update(
        dt,
        g_wasmState,
        g_wasmVehicles,
        g_wasmWaypoints,
        g_wasmWaypointCount,
        g_wasmBuildingPool,
        g_wasmBuildingCount
    );
}

WASM_EXPORT void WasmVehicle_GetPlayer(WasmVehicleOutput* out) {
    if (!out) return;
    const auto& v = g_wasmVehicles[0];
    out->posX = v.posX;
    out->posY = v.posY;
    out->posZ = v.posZ;
    out->vx = v.vx;
    out->vy = v.vy;
    out->vz = v.vz;
    out->rotationY = v.rotationY;
    out->forwardSpeed = v.forwardSpeed;
    out->steerAngle = v.steerAngle;
    out->driftAngle = v.driftAngle;
    out->health = v.health;
    out->active = v.active;
    out->typeId = v.typeId;
    out->isPolice = v.isPolice;
    out->isWrecked = v.isWrecked;
    out->isExploded = v.isExploded;
    out->padding = 0;
}

WASM_EXPORT int WasmVehicle_GetAll(WasmVehicleOutput* outArray, int maxCount) {
    if (!outArray || maxCount <= 0) return 0;
    int count = 0;
    int limit = std::min(maxCount, (int)RetroEngine::MAX_VEHICLES);
    for (int i = 0; i < limit; ++i) {
        const auto& v = g_wasmVehicles[i];
        if (!v.active) continue;
        auto& out = outArray[count++];
        out.posX = v.posX;
        out.posY = v.posY;
        out.posZ = v.posZ;
        out.vx = v.vx;
        out.vy = v.vy;
        out.vz = v.vz;
        out.rotationY = v.rotationY;
        out.forwardSpeed = v.forwardSpeed;
        out.steerAngle = v.steerAngle;
        out.driftAngle = v.driftAngle;
        out.health = v.health;
        out.active = v.active;
        out.typeId = v.typeId;
        out.isPolice = v.isPolice;
        out.isWrecked = v.isWrecked;
        out.isExploded = v.isExploded;
        out.padding = 0;
    }
    return count;
}

WASM_EXPORT void WasmVehicle_Damage(int vehicleId, int16_t amount) {
    if (vehicleId >= 0 && vehicleId < (int)RetroEngine::MAX_VEHICLES) {
        auto& v = g_wasmVehicles[vehicleId];
        if (v.active && !v.isExploded) {
            v.health = std::max((int16_t)0, (int16_t)(v.health - amount));
            if (v.health == 0) {
                v.isWrecked = 1;
            }
        }
    }
}

WASM_EXPORT void WasmVehicle_ApplyForce(int vehicleId, float fx, float fz) {
    if (vehicleId >= 0 && vehicleId < (int)RetroEngine::MAX_VEHICLES) {
        auto& v = g_wasmVehicles[vehicleId];
        if (v.active) {
            v.vx += fx;
            v.vz += fz;
        }
    }
}

} // extern "C"
