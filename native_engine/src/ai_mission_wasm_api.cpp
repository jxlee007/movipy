#include "../include/vehicle_system.h"
#include "../include/mission_system.h"
#include <cstring>
#include <algorithm>

#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#define WASM_EXPORT EMSCRIPTEN_KEEPALIVE
#else
#define WASM_EXPORT
#endif

namespace {
    std::array<RetroEngine::MissionRecord, RetroEngine::MAX_MISSIONS> g_wasmMissions{};
    RetroEngine::GameEngineState g_wasmMissionState{};
}

#pragma pack(push, 1)
struct WasmMissionOutput {
    int32_t activeMissionIndex;
    uint8_t type;
    uint8_t state;
    uint8_t padding[2];
    float targetX;
    float targetZ;
    float timeLimit;
    float elapsed;
};
#pragma pack(pop)

extern "C" {

WASM_EXPORT void WasmMission_Init() {
    RetroEngine::MissionSystem::Init(g_wasmMissions);
    g_wasmMissionState.activeMissionIndex = -1;
}

WASM_EXPORT void WasmMission_Start(int index) {
    RetroEngine::MissionSystem::StartMission(index, g_wasmMissionState, g_wasmMissions);
}

WASM_EXPORT void WasmMission_Complete(int index) {
    RetroEngine::MissionSystem::CompleteMission(index, g_wasmMissionState, g_wasmMissions);
}

WASM_EXPORT void WasmMission_Fail(int index) {
    RetroEngine::MissionSystem::FailMission(index, g_wasmMissionState, g_wasmMissions);
}

WASM_EXPORT void WasmMission_GetState(WasmMissionOutput* out) {
    if (!out) return;
    out->activeMissionIndex = g_wasmMissionState.activeMissionIndex;
    if (g_wasmMissionState.activeMissionIndex >= 0 && g_wasmMissionState.activeMissionIndex < (int)RetroEngine::MAX_MISSIONS) {
        const auto& m = g_wasmMissions[g_wasmMissionState.activeMissionIndex];
        out->type = m.type;
        out->state = m.state;
        out->targetX = m.targetX;
        out->targetZ = m.targetZ;
        out->timeLimit = m.timeLimit;
        out->elapsed = m.elapsed;
    } else {
        out->type = 0;
        out->state = 0;
        out->targetX = 0.0f;
        out->targetZ = 0.0f;
        out->timeLimit = 0.0f;
        out->elapsed = 0.0f;
    }
}

WASM_EXPORT int WasmMission_GetAll(WasmMissionOutput* outArray, int maxCount) {
    if (!outArray || maxCount <= 0) return 0;
    int count = std::min(maxCount, (int)RetroEngine::MAX_MISSIONS);
    for (int i = 0; i < count; ++i) {
        const auto& m = g_wasmMissions[i];
        outArray[i].activeMissionIndex = (i == g_wasmMissionState.activeMissionIndex) ? i : -1;
        outArray[i].type = m.type;
        outArray[i].state = m.state;
        outArray[i].targetX = m.targetX;
        outArray[i].targetZ = m.targetZ;
        outArray[i].timeLimit = m.timeLimit;
        outArray[i].elapsed = m.elapsed;
    }
    return count;
}

} // extern "C"
