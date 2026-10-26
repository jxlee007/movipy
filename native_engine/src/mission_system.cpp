#include "../include/mission_system.h"
#include <cmath>
#include <cstdio>
#include <algorithm>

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

    // Mission 3: Pursuit Evasion (ACPD 3-Star Heat Escape)
    missions[3].type = static_cast<uint8_t>(MissionType::PursuitEvasion);
    missions[3].state = static_cast<uint8_t>(MissionState::Inactive);
    missions[3].targetX = 60.0f;
    missions[3].targetZ = -140.0f;
    missions[3].timeLimit = 150.0f;
    missions[3].elapsed = 0.0f;

    // Mission 4: Taxi Fare (Ocean Beach to Starfish Island VIP)
    missions[4].type = static_cast<uint8_t>(MissionType::TaxiFare);
    missions[4].state = static_cast<uint8_t>(MissionState::Inactive);
    missions[4].targetX = 220.0f;
    missions[4].targetZ = -80.0f;
    missions[4].timeLimit = 100.0f;
    missions[4].elapsed = 0.0f;

    // Mission 5: Turf Defense (Hold Little Haiti Alley)
    missions[5].type = static_cast<uint8_t>(MissionType::TurfDefense);
    missions[5].state = static_cast<uint8_t>(MissionState::Inactive);
    missions[5].targetX = -120.0f;
    missions[5].targetZ = 80.0f;
    missions[5].timeLimit = 75.0f;
    missions[5].elapsed = 0.0f;

    // Mission 6: Stunt Jump (Ocean Drive High-Speed Ramp)
    missions[6].type = static_cast<uint8_t>(MissionType::StuntJump);
    missions[6].state = static_cast<uint8_t>(MissionState::Inactive);
    missions[6].targetX = 140.0f;
    missions[6].targetZ = -220.0f;
    missions[6].timeLimit = 60.0f;
    missions[6].elapsed = 0.0f;

    // Mission 7: Contraband Courier (Cross-Town Smuggle)
    missions[7].type = static_cast<uint8_t>(MissionType::ContrabandCourier);
    missions[7].state = static_cast<uint8_t>(MissionState::Inactive);
    missions[7].targetX = -280.0f;
    missions[7].targetZ = 240.0f;
    missions[7].timeLimit = 140.0f;
    missions[7].elapsed = 0.0f;
}

void MissionSystem::StartMission(int index, GameEngineState& state, std::array<MissionRecord, MAX_MISSIONS>& missions) {
    if (index < 0 || index >= static_cast<int>(MAX_MISSIONS)) return;

    state.activeMissionIndex = index;
    missions[index].state = static_cast<uint8_t>(MissionState::Active);
    missions[index].elapsed = 0.0f;

    const char* titles[] = {
        "MISSION 1: VICE RUN",
        "MISSION 2: TAIL THE COURIER",
        "MISSION 3: TIMED CONTRABAND DROP",
        "MISSION 4: 3-STAR HEAT ESCAPE",
        "MISSION 5: STARFISH ISLAND VIP FARE",
        "MISSION 6: LITTLE HAITI TURF DEFENSE",
        "MISSION 7: OCEAN DRIVE STUNT RAMP",
        "MISSION 8: CROSS-TOWN SMUGGLE"
    };

    if (index == 3) {
        state.wantedStars = 3; // Trigger 3 Stars immediately
    }

    std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "%s", titles[index]);
    std::snprintf(state.calloutSub, sizeof(state.calloutSub), "OBJECTIVE ACTIVE");
    state.calloutTimer = 3.5f;
    state.calloutColorR = 255; state.calloutColorG = 204; state.calloutColorB = 0;
}

void MissionSystem::CompleteMission(int index, GameEngineState& state, std::array<MissionRecord, MAX_MISSIONS>& missions) {
    if (index < 0 || index >= static_cast<int>(MAX_MISSIONS)) return;

    missions[index].state = static_cast<uint8_t>(MissionState::Completed);
    state.activeMissionIndex = -1;

    const int rewards[] = { 2500, 3000, 4500, 6000, 2000, 5000, 3500, 8000 };
    int cashPrize = (index >= 0 && index < 8) ? rewards[index] : 3000;
    state.playerCash += cashPrize;

    std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "CONTRACT PASSED! +$%d", cashPrize);
    std::snprintf(state.calloutSub, sizeof(state.calloutSub), "RESPECT & CASH EARNED");
    state.calloutTimer = 4.0f;
    state.calloutColorR = 0; state.calloutColorG = 255; state.calloutColorB = 150;
}

void MissionSystem::FailMission(int index, GameEngineState& state, std::array<MissionRecord, MAX_MISSIONS>& missions) {
    if (index < 0 || index >= static_cast<int>(MAX_MISSIONS)) return;

    missions[index].state = static_cast<uint8_t>(MissionState::Failed);
    state.activeMissionIndex = -1;

    std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "CONTRACT FAILED!");
    std::snprintf(state.calloutSub, sizeof(state.calloutSub), "TARGET LOST OR TIME EXPIRED");
    state.calloutTimer = 3.5f;
    state.calloutColorR = 255; state.calloutColorG = 42; state.calloutColorB = 133;
}

void MissionSystem::Update(float dt,
                          GameEngineState& state,
                          std::array<MissionRecord, MAX_MISSIONS>& missions,
                          std::array<VehicleInstance, MAX_VEHICLES>& vehicles) {
    float px = vehicles[0].posX;
    float pz = vehicles[0].posZ;
    float speed = std::abs(vehicles[0].forwardSpeed);

    // If player car is wrecked during mission, fail
    if (state.activeMissionIndex != -1 && vehicles[0].isWrecked) {
        FailMission(state.activeMissionIndex, state, missions);
        return;
    }

    // Check for mission prompt / accept when player is near a mission trigger (if none active)
    if (state.activeMissionIndex == -1) {
        for (size_t i = 0; i < MAX_MISSIONS; ++i) {
            if (missions[i].state == static_cast<uint8_t>(MissionState::Inactive)) {
                float dist = std::hypot(px - missions[i].targetX, pz - missions[i].targetZ);
                if (dist < 30.0f) {
                    std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "PRESS [E] TO ACCEPT");
                    std::snprintf(state.calloutSub, sizeof(state.calloutSub), "MISSION CONTRACT %d", (int)(i + 1));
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

    // Objective Conditions by Mission Type
    switch (static_cast<MissionType>(m.type)) {
        case MissionType::ReachZone:
        case MissionType::TimedDelivery:
        case MissionType::TaxiFare:
        case MissionType::ContrabandCourier: {
            float distToZone = std::hypot(px - m.targetX, pz - m.targetZ);
            if (distToZone < 12.0f) {
                CompleteMission(idx, state, missions);
            }
            break;
        }

        case MissionType::FollowTarget: {
            // NPC car 1 is the courier target
            float targetX = vehicles[1].posX;
            float targetZ = vehicles[1].posZ;
            float dist = std::hypot(px - targetX, pz - targetZ);

            if (dist > 75.0f) {
                FailMission(idx, state, missions); // Lost target
            } else if (m.elapsed > 45.0f && dist < 35.0f) {
                CompleteMission(idx, state, missions); // Tailed successfully
            }
            break;
        }

        case MissionType::PursuitEvasion: {
            // Must survive until heat is cleared (0 stars)
            if (state.wantedStars == 0 && m.elapsed > 20.0f) {
                CompleteMission(idx, state, missions);
            }
            break;
        }

        case MissionType::TurfDefense: {
            float distToZone = std::hypot(px - m.targetX, pz - m.targetZ);
            if (distToZone > 45.0f) {
                // Out of defense zone
                std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "RETURN TO TURF ZONE!");
                state.calloutTimer = 1.0f;
            } else if (m.elapsed >= 60.0f) {
                CompleteMission(idx, state, missions);
            }
            break;
        }

        case MissionType::StuntJump: {
            float distToRamp = std::hypot(px - m.targetX, pz - m.targetZ);
            if (distToRamp < 15.0f && speed >= 30.0f) {
                CompleteMission(idx, state, missions);
            }
            break;
        }

        default:
            break;
    }
}

void MissionSystem::Render3D(const std::array<MissionRecord, MAX_MISSIONS>& missions,
                             int32_t activeMissionIndex) {
    float time = static_cast<float>(GetTime());
    float pulse = std::sin(time * 4.0f) * 0.4f + 1.0f;

    if (activeMissionIndex >= 0 && activeMissionIndex < static_cast<int>(MAX_MISSIONS)) {
        const auto& m = missions[activeMissionIndex];
        Vector3 pos{m.targetX, 4.0f, m.targetZ};
        DrawCylinder(pos, 4.0f * pulse, 4.0f * pulse, 8.0f, 16, Color{255, 42, 133, 140}); // Neon pink beacon
        DrawCylinderWires(pos, 4.2f * pulse, 4.2f * pulse, 8.2f, 16, Color{255, 255, 255, 200});
    } else {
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
