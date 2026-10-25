#pragma once

#include "engine_types.h"
#include <raylib.h>

namespace RetroEngine {

class MissionSystem {
public:
    static void Init(std::array<MissionRecord, MAX_MISSIONS>& missions);
    static void Update(float dt,
                       GameEngineState& state,
                       std::array<MissionRecord, MAX_MISSIONS>& missions,
                       std::array<VehicleInstance, MAX_VEHICLES>& vehicles);

    static void Render3D(const std::array<MissionRecord, MAX_MISSIONS>& missions,
                         int32_t activeMissionIndex);

    static void StartMission(int index, GameEngineState& state, std::array<MissionRecord, MAX_MISSIONS>& missions);
    static void CompleteMission(int index, GameEngineState& state, std::array<MissionRecord, MAX_MISSIONS>& missions);
    static void FailMission(int index, GameEngineState& state, std::array<MissionRecord, MAX_MISSIONS>& missions);
};

} // namespace RetroEngine
