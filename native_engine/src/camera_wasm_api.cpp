#include "../include/camera_system.h"
#include <cstring>
#include <algorithm>

#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#define WASM_EXPORT EMSCRIPTEN_KEEPALIVE
#else
#define WASM_EXPORT
#endif

namespace {
    RetroEngine::CameraRig g_wasmRig{};
    Camera3D g_dummyCam{};
    std::array<RetroEngine::BuildingInstance, RetroEngine::MAX_BUILDINGS> g_buildingPool{};
    size_t g_buildingCount = 0;
}

extern "C" {

WASM_EXPORT void WasmCamera_Init(int initialMode) {
    RetroEngine::CameraSystem::Init(g_wasmRig, g_dummyCam);
    if (initialMode >= 0 && initialMode <= 4) {
        g_wasmRig.mode = static_cast<RetroEngine::CameraMode>(initialMode);
    }
}

WASM_EXPORT void WasmCamera_SetMode(int mode) {
    if (mode >= 0 && mode <= 4) {
        RetroEngine::CameraSystem::SetMode(g_wasmRig, static_cast<RetroEngine::CameraMode>(mode));
    }
}

WASM_EXPORT int WasmCamera_CycleMode() {
    RetroEngine::CameraSystem::CycleMode(g_wasmRig);
    return static_cast<int>(g_wasmRig.mode);
}

WASM_EXPORT void WasmCamera_AdjustZoom(float delta) {
    RetroEngine::CameraSystem::AdjustZoom(g_wasmRig, delta);
}

WASM_EXPORT void WasmCamera_AddTrauma(float amount) {
    RetroEngine::CameraSystem::AddTrauma(g_wasmRig, amount);
}

WASM_EXPORT void WasmCamera_SetBuildings(const float* aabbData, int count) {
    if (!aabbData || count <= 0) {
        g_buildingCount = 0;
        return;
    }
    size_t num = std::min(static_cast<size_t>(count), RetroEngine::MAX_BUILDINGS);
    for (size_t i = 0; i < num; ++i) {
        size_t idx = i * 6;
        g_buildingPool[i].minX = aabbData[idx + 0];
        g_buildingPool[i].maxX = aabbData[idx + 1];
        g_buildingPool[i].height = aabbData[idx + 3]; // maxY
        g_buildingPool[i].minZ = aabbData[idx + 4];
        g_buildingPool[i].maxZ = aabbData[idx + 5];
        g_buildingPool[i].active = true;
    }
    g_buildingCount = num;
}

WASM_EXPORT void WasmCamera_Update(const RetroEngine::CameraFrameInput* input,
                                   RetroEngine::CameraFrameOutput* output) {
    if (!input || !output) return;
    RetroEngine::CameraSystem::UpdateFrame(
        input->dt,
        g_wasmRig,
        *input,
        *output,
        g_buildingPool,
        g_buildingCount
    );
}

} // extern "C"
