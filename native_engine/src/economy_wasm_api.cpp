#include "../include/economy_system.h"
#include "../include/audio_vfx_system.h"
#include <cstring>
#include <algorithm>

#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#define WASM_EXPORT EMSCRIPTEN_KEEPALIVE
#else
#define WASM_EXPORT
#endif

namespace {
    std::array<RetroEngine::CommodityRecord, RetroEngine::COMMODITY_COUNT> g_wasmCommodities{};
    RetroEngine::GameEngineState g_wasmEconState{};

    struct AudioEvent {
        int32_t sfxId;
        float volume;
        int32_t radioStation;
    };

    constexpr size_t MAX_AUDIO_EVENTS = 32;
    AudioEvent g_audioEventQueue[MAX_AUDIO_EVENTS]{};
    size_t g_audioEventCount = 0;
}

#pragma pack(push, 1)
struct WasmCommodityOutput {
    int16_t briefcaseQty;
    int16_t vaultQty;
    int16_t marketPrice;
    int16_t flags;
    char name[32];
};

struct WasmAudioEventOutput {
    int32_t sfxId;
    float volume;
    int32_t radioStation;
};
#pragma pack(pop)

extern "C" {

WASM_EXPORT void WasmEconomy_Init(int32_t startingCash) {
    RetroEngine::EconomySystem::Init(g_wasmCommodities);
    g_wasmEconState.playerCash = startingCash > 0 ? startingCash : 1000;
}

WASM_EXPORT void WasmEconomy_Update(float timeSeconds) {
    RetroEngine::EconomySystem::UpdatePricesWithTime(timeSeconds, g_wasmCommodities);
}

WASM_EXPORT int WasmEconomy_Buy(int id, int qty) {
    return RetroEngine::EconomySystem::BuyCommodity(id, qty, g_wasmEconState, g_wasmCommodities) ? 1 : 0;
}

WASM_EXPORT int WasmEconomy_Sell(int id, int qty) {
    return RetroEngine::EconomySystem::SellCommodity(id, qty, g_wasmEconState, g_wasmCommodities) ? 1 : 0;
}

WASM_EXPORT int WasmEconomy_TransferVault(int id, int qty) {
    return RetroEngine::EconomySystem::TransferToVault(id, qty, g_wasmCommodities) ? 1 : 0;
}

WASM_EXPORT int WasmEconomy_TransferBriefcase(int id, int qty) {
    return RetroEngine::EconomySystem::TransferToBriefcase(id, qty, g_wasmCommodities) ? 1 : 0;
}

WASM_EXPORT int32_t WasmEconomy_GetCash() {
    return g_wasmEconState.playerCash;
}

WASM_EXPORT void WasmEconomy_SetCash(int32_t cash) {
    g_wasmEconState.playerCash = cash;
}

WASM_EXPORT void WasmEconomy_GetCommodity(int id, WasmCommodityOutput* out) {
    if (!out || id < 0 || id >= (int)RetroEngine::COMMODITY_COUNT) return;
    const auto& c = g_wasmCommodities[id];
    out->briefcaseQty = c.briefcaseQty;
    out->vaultQty = c.vaultQty;
    out->marketPrice = c.marketPrice;
    out->flags = c.flags;
    const char* name = RetroEngine::EconomySystem::GetCommodityName(id);
    std::strncpy(out->name, name, sizeof(out->name) - 1);
    out->name[sizeof(out->name) - 1] = '\0';
}

WASM_EXPORT void WasmAudio_TriggerSFX(int sfxId, float volume) {
    if (g_audioEventCount < MAX_AUDIO_EVENTS) {
        g_audioEventQueue[g_audioEventCount].sfxId = sfxId;
        g_audioEventQueue[g_audioEventCount].volume = volume;
        g_audioEventQueue[g_audioEventCount].radioStation = -1;
        g_audioEventCount++;
    }
}

WASM_EXPORT void WasmAudio_SetRadioStation(int stationId) {
    if (g_audioEventCount < MAX_AUDIO_EVENTS) {
        g_audioEventQueue[g_audioEventCount].sfxId = -1;
        g_audioEventQueue[g_audioEventCount].volume = 1.0f;
        g_audioEventQueue[g_audioEventCount].radioStation = stationId;
        g_audioEventCount++;
    }
}

WASM_EXPORT int WasmAudio_PopEvents(WasmAudioEventOutput* outArray, int maxCount) {
    if (!outArray || maxCount <= 0) return 0;
    int count = std::min(maxCount, (int)g_audioEventCount);
    for (int i = 0; i < count; ++i) {
        outArray[i].sfxId = g_audioEventQueue[i].sfxId;
        outArray[i].volume = g_audioEventQueue[i].volume;
        outArray[i].radioStation = g_audioEventQueue[i].radioStation;
    }
    g_audioEventCount = 0;
    return count;
}

} // extern "C"
