#include "../include/mission_system.h"
#include <cmath>
#include <cstdio>

namespace RetroEngine {

void MissionSystem::Init(std::array<MissionRecord, MAX_MISSIONS>& missions) {
    // Mission 0: Reach Zone (Downtown Checkpoint)
    missions[0].type = static_cast<uint8_t>(MissionType::ReachZone);
    missions[0].state = static_cast<uint8_t>(MissionState::Inactive);
    missions[0].targetX = 180.0f;
    missions[0].targetZ = 120.0f;
    missions[0].timeLimit = 180.0f;
    missions[0].elapsed = 0.0f;

    // Mission 1: Follow Target (Tail the Courier)
    missions[1].type = static_cast<uint8_t>(MissionType::FollowTarget);
    missions[1].state = static_cast<uint8_t>(MissionState::Inactive);
    missions[1].targetX = -150.0f;
    missions[1].targetZ = 200.0f;
    missions[1].timeLimit = 90.0f;
    missions[1].elapsed = 0.0f;

    // Mission 2: Timed Delivery (Drop off Contraband to Port Marina)
    missions[2].type = static_cast<uint8_t>(MissionType::TimedDelivery);
    missions[2].state = static_cast<uint8_t>(MissionState::Inactive);
    missions[2].targetX = -240.0f;
    missions[2].targetZ = -180.0f;
    missions[2].timeLimit = 120.0f;
    missions[2].elapsed = 0.0f;
}

void MissionSystem::StartMission(int index, GameEngineState& state, std::array<MissionRecord, MAX_MISSIONS>& missions) {
    if (index < 0 || index >= static_cast<int>(MAX_MISSIONS)) return;

    state.activeMissionIndex = index;
    missions[index].state = static_cast<uint8_t>(MissionState::Active);
    missions[index].elapsed = 0.0f;

    const char* titles[] = {
        "MISSION 1: VICE RUN",
        "MISSION 2: TAIL THE COURIER",
        "MISSION 3: TIMED CONTRABAND DROP"
    };

    std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "%s", titles[index]);
    std::snprintf(state.calloutSub, sizeof(state.calloutSub), "OBJECTIVE ACTIVE");
    state.calloutTimer = 3.5f;
    state.calloutColorR = 255; state.calloutColorG = 204; state.calloutColorB = 0;
}

void MissionSystem::CompleteMission(int index, GameEngineState& state, std::array<MissionRecord, MAX_MISSIONS>& missions) {
    if (index < 0 || index >= static_cast<int>(MAX_MISSIONS)) return;

    missions[index].state = static_cast<uint8_t>(MissionState::Completed);
    state.activeMissionIndex = -1;
    state.playerCash += 5000;
    state.uiState = GameUIState::Victory;
}

void MissionSystem::FailMission(int index, GameEngineState& state, std::array<MissionRecord, MAX_MISSIONS>& missions) {
    if (index < 0 || index >= static_cast<int>(MAX_MISSIONS)) return;

    missions[index].state = static_cast<uint8_t>(MissionState::Failed);
    state.activeMissionIndex = -1;
    state.uiState = GameUIState::GameOver;
}

void MissionSystem::Update(float dt,
                          GameEngineState& state,
                          std::array<MissionRecord, MAX_MISSIONS>& missions,
                          std::array<VehicleInstance, MAX_VEHICLES>& vehicles) {
    float px = vehicles[0].posX;
    float pz = vehicles[0].posZ;

    // Check for mission prompt / accept when player is near a mission trigger (if none active)
    if (state.activeMissionIndex == -1) {
        for (size_t i = 0; i < MAX_MISSIONS; ++i) {
            if (missions[i].state == static_cast<uint8_t>(MissionState::Inactive)) {
                float dist = std::hypot(px - missions[i].targetX, pz - missions[i].targetZ);
                if (dist < 30.0f) {
                    std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "PRESS [E] TO ACCEPT");
                    std::snprintf(state.calloutSub, sizeof(state.calloutSub), "MISSION CONTRACT");
                    state.calloutTimer = 0.5f;
                    state.calloutColorR = 0; state.calloutColorG = 229; state.calloutColorB = 255;

                    if (IsKeyPressed(KEY_E)) {
                        StartMission(static_cast<int>(i), state, missions);
                    }
                    break;
                }
            }
        }
        return;
    }

    // Active Mission Tracking
    int idx = state.activeMissionIndex;
    MissionRecord& m = missions[idx];
    m.elapsed += dt;

    // Time Limit Check
    if (m.timeLimit > 0.0f && m.elapsed >= m.timeLimit) {
        FailMission(idx, state, missions);
        return;
    }

    // Objective Conditions
    if (m.type == static_cast<uint8_t>(MissionType::ReachZone) ||
        m.type == static_cast<uint8_t>(MissionType::TimedDelivery)) {
        float distToZone = std::hypot(px - m.targetX, pz - m.targetZ);
        if (distToZone < 10.0f) {
            CompleteMission(idx, state, missions);
        }
    } else if (m.type == static_cast<uint8_t>(MissionType::FollowTarget)) {
        // NPC car 1 is the courier target
        float targetX = vehicles[1].posX;
        float targetZ = vehicles[1].posZ;
        float dist = std::hypot(px - targetX, pz - targetZ);

        if (dist > 70.0f) {
            // Lost target!
            FailMission(idx, state, missions);
        } else if (m.elapsed > 45.0f && dist < 35.0f) {
            // Tailed successfully for 45 seconds
            CompleteMission(idx, state, missions);
        }
    }
}

void MissionSystem::Render3D(const std::array<MissionRecord, MAX_MISSIONS>& missions,
                             int32_t activeMissionIndex) {
    float time = static_cast<float>(GetTime());
    float pulse = std::sin(time * 4.0f) * 0.4f + 1.0f;

    if (activeMissionIndex >= 0 && activeMissionIndex < static_cast<int>(MAX_MISSIONS)) {
        const auto& m = missions[activeMissionIndex];
        // Render 3D destination beacon
        Vector3 pos{m.targetX, 4.0f, m.targetZ};
        DrawCylinder(pos, 4.0f * pulse, 4.0f * pulse, 8.0f, 16, Color{255, 42, 133, 140}); // Magenta beacon
        DrawCylinderWires(pos, 4.2f * pulse, 4.2f * pulse, 8.2f, 16, Color{255, 255, 255, 200});
    } else {
        // Draw unaccepted mission markers
        for (size_t i = 0; i < MAX_MISSIONS; ++i) {
            if (missions[i].state == static_cast<uint8_t>(MissionState::Inactive)) {
                Vector3 pos{missions[i].targetX, 2.0f, missions[i].targetZ};
                DrawSphere(pos, 2.5f * pulse, Color{0, 229, 255, 160});
                DrawSphereWires(pos, 2.7f * pulse, 8, 8, Color{255, 255, 255, 220});
            }
        }
    }
}

} // namespace RetroEngine
