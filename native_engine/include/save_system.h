#pragma once

#include "engine_types.h"

namespace RetroEngine {

class SaveSystem {
public:
    static void InitStorage();
    static bool SaveGame(const GameEngineState& state, 
                         const std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                         const std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                         const std::array<MissionRecord, MAX_MISSIONS>& missions);

    static bool LoadGame(GameEngineState& state,
                         std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                         std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                         std::array<MissionRecord, MAX_MISSIONS>& missions);

    static bool HasSaveFile();
    static const char* GetStoragePath();

private:
    static uint16_t ComputeChecksum(const SaveGameBlob& blob);
    static bool ValidateChecksum(const SaveGameBlob& blob);
};

} // namespace RetroEngine
