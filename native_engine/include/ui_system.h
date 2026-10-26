#pragma once

#include "engine_types.h"
#include <raylib.h>

namespace RetroEngine {

class UISystem {
public:
    static void Init();
    static void DrawUI(GameEngineState& state,
                       const std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                       const std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                       const std::array<MissionRecord, MAX_MISSIONS>& missions,
                       const std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                       const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                       size_t buildingCount);

    // Retro Smartphone Interface (Argon CyberCell 2001) Bridge API
    static void InitSmartphone();
    static void ToggleSmartphone(GameEngineState& state);
    static void SyncSmartphoneState(const GameEngineState& state,
                                   const std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                                   const std::array<MissionRecord, MAX_MISSIONS>& missions,
                                   bool forceSync = false);
    static void HandleSmartphoneAction(const char* actionJson, GameEngineState& state,
                                       std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                                       std::array<MissionRecord, MAX_MISSIONS>& missions);

    static SmartphoneUIState s_smartphoneState;

private:
    static void DrawTitleScreen(GameEngineState& state);
    static void DrawPauseMenu(GameEngineState& state,
                             const std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                             const std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                             const std::array<MissionRecord, MAX_MISSIONS>& missions);
    static void DrawSettingsScreen(GameEngineState& state);
    static void DrawControlRemapScreen(GameEngineState& state);
    static void DrawGameOverScreen(GameEngineState& state);
    static void DrawVictoryScreen(GameEngineState& state);
    static void DrawGameplayHUD(const GameEngineState& state,
                                const std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                                const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                                size_t buildingCount);

    static void DrawRadarMinimap(const GameEngineState& state,
                                 const std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                                 float mapCenterX, float mapCenterY, float radius);
};

} // namespace RetroEngine
