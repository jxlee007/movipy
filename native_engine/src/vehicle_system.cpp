#include "../include/vehicle_system.h"
#include "../include/world_system.h"
#include <raymath.h>
#include <cmath>
#include <cstring>

namespace RetroEngine {

// ============================================================================
// VEHICLE CATALOG (MATCHING GRAND THEFT ARGON SPECIFICATIONS)
// ============================================================================
static constexpr VehicleSpec S_VEHICLE_SPECS[] = {
    // 0: Cheetah GT
    {"Cheetah GT", 44.0f, 16.0f, 30.0f, 38.0f, 3.50f, 0.92f, 1.25f, 2.1f, 4.5f, 1.22f, 160, false, false},
    // 1: Infernus V12
    {"Infernus V12", 45.0f, 16.0f, 31.0f, 38.0f, 3.25f, 0.91f, 1.30f, 2.15f, 4.6f, 1.20f, 145, false, false},
    // 2: Police Cruiser
    {"ACPD Cruiser", 38.0f, 15.0f, 26.0f, 34.0f, 3.15f, 0.93f, 1.35f, 2.05f, 4.65f, 1.48f, 100, true, false},
    // 3: Police Cheetah
    {"ACPD Cheetah", 44.0f, 16.0f, 30.0f, 38.0f, 3.50f, 0.92f, 1.30f, 2.1f, 4.5f, 1.25f, 110, true, false},
    // 4: SWAT Enforcer
    {"SWAT Enforcer", 31.0f, 12.0f, 21.0f, 32.0f, 2.45f, 0.95f, 2.50f, 2.35f, 5.4f, 2.15f, 160, true, false},
    // 5: Cuban Hermes
    {"Cuban Hermes", 35.0f, 14.0f, 23.0f, 32.0f, 2.95f, 0.90f, 1.45f, 2.05f, 4.7f, 1.42f, 120, false, false},
    // 6: Kaufman Cab
    {"Kaufman Cab", 34.0f, 14.0f, 22.0f, 33.0f, 3.05f, 0.92f, 1.30f, 2.0f, 4.55f, 1.48f, 105, false, false},
    // 7: Superbike
    {"PCJ-600", 46.0f, 12.0f, 35.0f, 40.0f, 4.10f, 0.90f, 0.65f, 0.95f, 2.35f, 1.18f, 90, false, false},
    // 8: Speedboat
    {"Cigarette 38", 48.0f, 14.0f, 29.0f, 26.0f, 2.85f, 0.94f, 1.60f, 2.5f, 7.4f, 1.45f, 150, false, true}
};

const VehicleSpec& VehicleSystem::GetSpec(uint8_t typeId) {
    if (typeId >= static_cast<uint8_t>(VehicleType::Count)) {
        return S_VEHICLE_SPECS[0];
    }
    return S_VEHICLE_SPECS[typeId];
}

void VehicleSystem::Init(std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                         const std::array<RoadWaypoint, MAX_ROAD_WAYPOINTS>& waypoints,
                         size_t waypointCount) {
    for (auto& v : vehicles) {
        v = VehicleInstance{};
    }

    // Slot 0 is always the Player's starting Cheetah GT
    VehicleInstance& playerCar = vehicles[0];
    playerCar.active = 1;
    playerCar.typeId = static_cast<uint8_t>(VehicleType::Cheetah);
    playerCar.posX = 0.0f;
    playerCar.posY = 0.0f;
    playerCar.posZ = 10.0f;
    playerCar.rotationY = 0.0f;
    playerCar.health = 160;
    playerCar.maxHealth = 160;
    playerCar.paletteColorIndex = 0; // Red

    // Spawn 15 initial ambient traffic cars on road waypoints
    size_t trafficToSpawn = std::min(size_t(15), waypointCount);
    for (size_t i = 1; i <= trafficToSpawn; ++i) {
        VehicleInstance& v = vehicles[i];
        v.active = 1;
        // Distribute types: Infernus, Kaufman Cab, Cuban Hermes
        v.typeId = (i % 3 == 0) ? static_cast<uint8_t>(VehicleType::Infernus) :
                   (i % 3 == 1) ? static_cast<uint8_t>(VehicleType::KaufmanCab) :
                                  static_cast<uint8_t>(VehicleType::CubanHermes);
        
        size_t wpIdx = (i * 3) % waypointCount;
        v.posX = waypoints[wpIdx].posX;
        v.posZ = waypoints[wpIdx].posZ;
        v.rotationY = std::atan2(waypoints[wpIdx].dirX, waypoints[wpIdx].dirZ);
        v.forwardSpeed = 16.0f;
        v.currentWaypointIndex = static_cast<uint32_t>(wpIdx);
        v.health = 100;
        v.maxHealth = 100;
        v.paletteColorIndex = static_cast<uint8_t>(i % 4);
    }
}

void VehicleSystem::TriggerHeat(GameEngineState& state, uint8_t stars) {
    if (state.wantedStars < stars) {
        state.wantedStars = stars;
        state.pursuitGraceTimer = 2.0f; // 2-sec spawn SLA
        state.evasionTimer = 0.0f;
        std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "WANTED LEVEL %d!", stars);
        std::snprintf(state.calloutSub, sizeof(state.calloutSub), "ACPD DISPATCHED");
        state.calloutTimer = 3.0f;
        state.calloutColorR = 255; state.calloutColorG = 42; state.calloutColorB = 133; // Neon pink
    }
}

void VehicleSystem::Update(float dt,
                          GameEngineState& state,
                          std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                          const std::array<RoadWaypoint, MAX_ROAD_WAYPOINTS>& waypoints,
                          size_t waypointCount,
                          const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                          size_t buildingCount) {
    if (vehicles[0].active) {
        UpdatePlayerCar(dt, state, vehicles[0], buildings, buildingCount);
        // Sync player state position
        state.playerX = vehicles[0].posX;
        state.playerZ = vehicles[0].posZ;
        state.playerRotationY = vehicles[0].rotationY;
        state.activeVehicleIndex = 0;
    }

    // Update traffic cars (slots 1 to 15)
    for (size_t i = 1; i <= 15; ++i) {
        if (vehicles[i].active && !vehicles[i].isPolice) {
            UpdateTrafficCar(dt, vehicles[i], waypoints, waypointCount, vehicles);
        }
    }

    // Manage Police Pursuit Spawning (Grace Timer & 2s SLA)
    if (state.wantedStars > 0) {
        if (state.pursuitGraceTimer > 0.0f) {
            state.pursuitGraceTimer -= dt;
            if (state.pursuitGraceTimer <= 0.0f) {
                SpawnCopPursuitWave(state, vehicles);
            }
        }

        // Count active pursuit cops
        uint8_t copCount = 0;
        for (size_t i = 16; i < MAX_VEHICLES; ++i) {
            if (vehicles[i].active && vehicles[i].isPolice && vehicles[i].isPursuitCop) {
                copCount++;
                UpdatePoliceCar(dt, state, vehicles[i], vehicles[0], buildings, buildingCount);
            }
        }
        state.activeCopsCount = copCount;

        // Evasion check: If player is > 120m from all active cops, tick evasion timer
        bool copNearby = false;
        for (size_t i = 16; i < MAX_VEHICLES; ++i) {
            if (vehicles[i].active && vehicles[i].isPolice && vehicles[i].isPursuitCop) {
                float dist = std::hypot(vehicles[i].posX - vehicles[0].posX, 
                                        vehicles[i].posZ - vehicles[0].posZ);
                if (dist < 120.0f) {
                    copNearby = true;
                    break;
                }
            }
        }

        if (!copNearby) {
            state.evasionTimer += dt;
            if (state.evasionTimer >= 30.0f) { // 30s escape condition
                state.wantedStars = 0;
                state.evasionTimer = 0.0f;
                std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "PURSUIT EVADED!");
                std::snprintf(state.calloutSub, sizeof(state.calloutSub), "HEAT CLEARED");
                state.calloutTimer = 4.0f;
                state.calloutColorR = 0; state.calloutColorG = 229; state.calloutColorB = 255;
            }
        } else {
            state.evasionTimer = 0.0f;
        }
    }

    // Vehicle-to-Vehicle Collisions & Near-Miss Detection
    HandleInteractions(dt, state, vehicles);
}

void VehicleSystem::SpawnCopPursuitWave(GameEngineState& state,
                                       std::array<VehicleInstance, MAX_VEHICLES>& vehicles) {
    uint8_t desiredCops = std::min(uint8_t(state.wantedStars * 2), uint8_t(6));
    float px = vehicles[0].posX;
    float pz = vehicles[0].posZ;
    float rot = vehicles[0].rotationY;

    // Slots 16 to 21 are dedicated police units
    for (size_t i = 16; i < 16 + desiredCops; ++i) {
        if (!vehicles[i].active || !vehicles[i].isPursuitCop) {
            VehicleInstance& cop = vehicles[i];
            cop.active = 1;
            cop.typeId = (state.wantedStars >= 4 && (i % 2 == 1)) 
                         ? static_cast<uint8_t>(VehicleType::PoliceCheetah) 
                         : static_cast<uint8_t>(VehicleType::PoliceCruiser);
            cop.isPolice = 1;
            cop.isPursuitCop = 1;

            // Spawn 60m to 90m behind/to the side of the player
            float spawnDist = 65.0f + (i - 16) * 15.0f;
            float sideOffset = ((i % 2 == 0) ? 1.0f : -1.0f) * 18.0f;
            cop.posX = px - std::sin(rot) * spawnDist + std::cos(rot) * sideOffset;
            cop.posZ = pz - std::cos(rot) * spawnDist - std::sin(rot) * sideOffset;
            cop.rotationY = rot;
            cop.forwardSpeed = 20.0f;
            cop.health = 100;
            cop.maxHealth = 100;
            cop.aiSteerBias = (i % 2 == 0) ? 1.0f : -1.0f;
        }
    }
}

void VehicleSystem::UpdatePlayerCar(float dt, GameEngineState& state, VehicleInstance& v,
                                    const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                                    size_t buildingCount) {
    const VehicleSpec& spec = GetSpec(v.typeId);

    // Read Input
    float throttle = 0.0f;
    float steer = 0.0f;
    bool handbrake = IsKeyDown(KEY_SPACE);

    if (IsKeyDown(KEY_W) || IsKeyDown(KEY_UP)) throttle += 1.0f;
    if (IsKeyDown(KEY_S) || IsKeyDown(KEY_DOWN)) throttle -= 1.0f;
    if (IsKeyDown(KEY_A) || IsKeyDown(KEY_LEFT)) steer += 1.0f;
    if (IsKeyDown(KEY_D) || IsKeyDown(KEY_RIGHT)) steer -= 1.0f;

    // 1. Throttle / Brake / Natural Coasting Drag
    float fwdSpeed = v.forwardSpeed;
    if (throttle > 0.0f) {
        float accelRate = (fwdSpeed < 0.0f) ? spec.brake * 1.35f : spec.accel;
        fwdSpeed = std::min(spec.maxSpeed, fwdSpeed + throttle * accelRate * dt);
    } else if (throttle < 0.0f) {
        float decelRate = (fwdSpeed > 0.5f) ? spec.brake * 1.35f : spec.accel * 1.48f;
        fwdSpeed = std::max(-spec.reverseSpeed, fwdSpeed + throttle * decelRate * dt);
    } else {
        float drag = 8.5f * dt;
        if (std::abs(fwdSpeed) <= drag) fwdSpeed = 0.0f;
        else fwdSpeed -= (fwdSpeed > 0.0f ? 1.0f : -1.0f) * drag;
    }

    // Handbrake
    if (handbrake) {
        if (throttle <= 0.0f) {
            float hbDecel = spec.brake * 0.85f * dt;
            if (std::abs(fwdSpeed) <= hbDecel) fwdSpeed = 0.0f;
            else fwdSpeed -= (fwdSpeed > 0.0f ? 1.0f : -1.0f) * hbDecel;
        } else {
            fwdSpeed *= std::pow(0.92f, dt);
        }
    }
    v.forwardSpeed = fwdSpeed;

    // 2. Speed-Dependent Steering Authority
    float speedAbs = std::abs(fwdSpeed);
    bool hasMotion = speedAbs > 0.12f || std::abs(throttle) > 0.05f;
    float steerAuthority = std::max(0.82f, std::clamp(speedAbs / 2.0f, 0.0f, 1.0f)) 
                         * (1.0f - std::clamp(speedAbs / 110.0f, 0.0f, 0.22f));
    float reverseSign = (fwdSpeed < -0.25f || (fwdSpeed <= 0.05f && throttle < -0.05f)) ? -1.0f : 1.0f;
    float driftTurnMult = handbrake ? 1.45f : 1.0f;

    v.steerAngle = steer * 0.46f;
    if (hasMotion && std::abs(steer) > 0.01f) {
        v.rotationY += steer * reverseSign * spec.turnSpeed * driftTurnMult * steerAuthority * dt;
    }

    // 3. Drift Physics & Lateral Slip Integration
    bool isDrifting = handbrake && speedAbs > 6.5f && std::abs(steer) > 0.05f;
    if (isDrifting) {
        v.driftAngle += (-steer * 0.54f - v.driftAngle) * std::min(1.0f, 9.5f * dt);
        v.driftTimer += dt;
        if (v.driftTimer >= 0.55f) {
            v.driftTimer = -0.5f;
            state.playerCash += 150;
            std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "DRIFT BONUS! +$150");
            std::snprintf(state.calloutSub, sizeof(state.calloutSub), "STYLISH POWER-SLIDE");
            state.calloutTimer = 2.0f;
            state.calloutColorR = 255; state.calloutColorG = 42; state.calloutColorB = 133;
        }
    } else {
        v.driftAngle *= std::pow(0.02f, dt);
        v.driftTimer = std::max(0.0f, v.driftTimer - dt * 2.0f);
    }

    float gripRate = isDrifting ? 5.2f : 16.0f;
    float targetVx = std::sin(v.rotationY) * fwdSpeed;
    float targetVz = std::cos(v.rotationY) * fwdSpeed;
    v.vx += (targetVx - v.vx) * std::min(1.0f, gripRate * dt);
    v.vz += (targetVz - v.vz) * std::min(1.0f, gripRate * dt);

    v.posX += v.vx * dt;
    v.posZ += v.vz * dt;

    // Building Collision
    float pushX = 0.0f, pushZ = 0.0f;
    if (WorldSystem::CheckBuildingCollision(v.posX, v.posZ, spec.width * 0.55f, buildings, buildingCount, pushX, pushZ)) {
        v.posX += pushX;
        v.posZ += pushZ;
        v.forwardSpeed *= 0.3f;
        v.vx *= 0.2f;
        v.vz *= 0.2f;
    }
}

void VehicleSystem::UpdateTrafficCar(float dt, VehicleInstance& v,
                                     const std::array<RoadWaypoint, MAX_ROAD_WAYPOINTS>& waypoints,
                                     size_t waypointCount,
                                     const std::array<VehicleInstance, MAX_VEHICLES>& vehicles) {
    if (waypointCount == 0) return;

    // Player distance check & dynamic respawn pooling (keeps city lively)
    const auto& player = vehicles[0];
    if (player.active) {
        float distToPlayer = std::hypot(v.posX - player.posX, v.posZ - player.posZ);
        if (distToPlayer > 150.0f) {
            float fwdX = -std::sin(player.rotationY);
            float fwdZ =  std::cos(player.rotationY);
            float targetSpawnX = player.posX + fwdX * 75.0f;
            float targetSpawnZ = player.posZ + fwdZ * 75.0f;

            size_t bestWp = 0;
            float bestDistSq = 1e9f;
            for (size_t w = 0; w < waypointCount; ++w) {
                float dX = waypoints[w].posX - targetSpawnX;
                float dZ = waypoints[w].posZ - targetSpawnZ;
                float dSq = dX * dX + dZ * dZ;
                if (dSq < bestDistSq) {
                    bestDistSq = dSq;
                    bestWp = w;
                }
            }
            v.posX = waypoints[bestWp].posX;
            v.posZ = waypoints[bestWp].posZ;
            v.currentWaypointIndex = static_cast<uint32_t>(bestWp);
            v.rotationY = std::atan2(waypoints[bestWp].dirX, waypoints[bestWp].dirZ);
            v.forwardSpeed = waypoints[bestWp].speedLimit;
            v.health = v.maxHealth;
            v.isWrecked = 0;
            return;
        }
    }

    const RoadWaypoint& wp = waypoints[v.currentWaypointIndex % waypointCount];
    float dx = wp.posX - v.posX;
    float dz = wp.posZ - v.posZ;
    float distSq = dx * dx + dz * dz;

    if (distSq < 16.0f) { // Within 4m of waypoint, advance
        v.currentWaypointIndex = wp.nextIndices[0] % waypointCount;
    }

    float targetAngle = std::atan2(dx, dz);
    float angleDiff = targetAngle - v.rotationY;
    while (angleDiff > PI)  angleDiff -= 2.0f * PI;
    while (angleDiff < -PI) angleDiff += 2.0f * PI;

    v.rotationY += std::clamp(angleDiff, -2.5f * dt, 2.5f * dt);

    // Yield/Proximity Check: Brake if vehicle ahead
    float targetSpeed = wp.speedLimit;
    for (size_t i = 0; i < MAX_VEHICLES; ++i) {
        if (&vehicles[i] == &v || !vehicles[i].active) continue;
        float odx = vehicles[i].posX - v.posX;
        float odz = vehicles[i].posZ - v.posZ;
        float odist = std::hypot(odx, odz);
        if (odist < 14.0f) {
            float fwdX = std::sin(v.rotationY);
            float fwdZ = std::cos(v.rotationY);
            float dot = (odx * fwdX + odz * fwdZ) / odist;
            if (dot > 0.7f) {
                targetSpeed = 0.0f; // Yield brake
                break;
            }
        }
    }

    if (v.forwardSpeed < targetSpeed) v.forwardSpeed += 14.0f * dt;
    else if (v.forwardSpeed > targetSpeed) v.forwardSpeed -= 22.0f * dt;

    v.vx = std::sin(v.rotationY) * v.forwardSpeed;
    v.vz = std::cos(v.rotationY) * v.forwardSpeed;
    v.posX += v.vx * dt;
    v.posZ += v.vz * dt;
}

void VehicleSystem::UpdatePoliceCar(float dt, GameEngineState& state, VehicleInstance& v,
                                    const VehicleInstance& playerCar,
                                    const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                                    size_t buildingCount) {
    if (state.wantedStars == 0) {
        v.isPursuitCop = 0;
        return;
    }

    const VehicleSpec& spec = GetSpec(v.typeId);

    // Handle Rammed Knockback
    if (v.rammedByPlayerTimer > 0.0f) {
        v.rammedByPlayerTimer -= dt;
        v.posX += v.vx * dt;
        v.posZ += v.vz * dt;
        float pushX = 0.0f, pushZ = 0.0f;
        if (WorldSystem::CheckBuildingCollision(v.posX, v.posZ, spec.width * 0.5f, buildings, buildingCount, pushX, pushZ)) {
            // Slam Takedown!
            v.active = 0;
            state.playerCash += 500;
            std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "COP TAKEDOWN! +$500");
            std::snprintf(state.calloutSub, sizeof(state.calloutSub), "WALL SLAM");
            state.calloutTimer = 2.5f;
            state.calloutColorR = 0; state.calloutColorG = 229; state.calloutColorB = 255;
            return;
        }
        return;
    }

    // Aim for PIT maneuver flanking offset
    float aimX = playerCar.posX + playerCar.vx * 0.35f;
    float aimZ = playerCar.posZ + playerCar.vz * 0.35f;
    if (state.wantedStars >= 2) {
        float flank = v.aiSteerBias;
        aimX += -std::sin(playerCar.rotationY) * 1.9f + std::cos(playerCar.rotationY) * flank * 1.35f;
        aimZ += -std::cos(playerCar.rotationY) * 1.9f - std::sin(playerCar.rotationY) * flank * 1.35f;
    }

    float targetAngle = std::atan2(aimX - v.posX, aimZ - v.posZ);
    float angleDiff = targetAngle - v.rotationY;
    while (angleDiff > PI)  angleDiff -= 2.0f * PI;
    while (angleDiff < -PI) angleDiff += 2.0f * PI;

    float turnRate = spec.turnSpeed * (0.95f + state.wantedStars * 0.06f);
    v.rotationY += std::clamp(angleDiff, -turnRate * dt, turnRate * dt);

    // Speed Caps by star level
    constexpr float STAR_SPEED_CAPS[] = {0.0f, 18.5f, 21.5f, 25.0f, 28.5f, 31.0f};
    float maxChaseSpeed = STAR_SPEED_CAPS[std::min(int(state.wantedStars), 5)];

    v.forwardSpeed += 18.0f * dt;
    if (v.forwardSpeed > maxChaseSpeed) v.forwardSpeed = maxChaseSpeed;

    float targetVx = std::sin(v.rotationY) * v.forwardSpeed;
    float targetVz = std::cos(v.rotationY) * v.forwardSpeed;
    v.vx += (targetVx - v.vx) * std::min(1.0f, 5.0f * dt);
    v.vz += (targetVz - v.vz) * std::min(1.0f, 5.0f * dt);

    v.posX += v.vx * dt;
    v.posZ += v.vz * dt;

    float pushX = 0.0f, pushZ = 0.0f;
    if (WorldSystem::CheckBuildingCollision(v.posX, v.posZ, spec.width * 0.5f, buildings, buildingCount, pushX, pushZ)) {
        v.posX += pushX;
        v.posZ += pushZ;
        v.forwardSpeed *= 0.5f;
    }
}

void VehicleSystem::HandleInteractions(float dt, GameEngineState& state,
                                       std::array<VehicleInstance, MAX_VEHICLES>& vehicles) {
    for (size_t i = 0; i < MAX_VEHICLES; ++i) {
        if (!vehicles[i].active) continue;
        VehicleInstance& a = vehicles[i];
        const VehicleSpec& specA = GetSpec(a.typeId);

        for (size_t j = i + 1; j < MAX_VEHICLES; ++j) {
            if (!vehicles[j].active) continue;
            VehicleInstance& b = vehicles[j];
            const VehicleSpec& specB = GetSpec(b.typeId);

            float dx = b.posX - a.posX;
            float dz = b.posZ - a.posZ;
            float distSq = dx * dx + dz * dz;
            if (distSq > 100.0f) continue; // > 10m away

            float dist = std::sqrt(distSq);
            float latSep = (specA.width + specB.width) * 0.48f;
            float lonSep = (specA.length + specB.length) * 0.46f;

            float fwdX = std::sin(a.rotationY);
            float fwdZ = std::cos(a.rotationY);
            float ux = dist > 0.001f ? dx / dist : 0.0f;
            float uz = dist > 0.001f ? dz / dist : 1.0f;
            float lonFactor = std::abs(ux * fwdX + uz * fwdZ);
            float minSep = latSep + (lonSep - latSep) * (lonFactor * lonFactor);

            bool involvesPlayer = (i == 0 || j == 0);

            // Near Miss Check
            if (involvesPlayer && dist >= minSep && dist <= minSep + 3.2f) {
                VehicleInstance& other = (i == 0) ? b : a;
                if (std::abs(vehicles[0].forwardSpeed) > 17.0f && other.nearMissCooldown <= 0.0f) {
                    other.nearMissCooldown = 4.0f;
                    state.playerCash += 100;
                    std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "NEAR MISS +$100");
                    std::snprintf(state.calloutSub, sizeof(state.calloutSub), "HIGH-SPEED THREAD");
                    state.calloutTimer = 2.0f;
                    state.calloutColorR = 0; state.calloutColorG = 229; state.calloutColorB = 255;
                }
            }

            // Physical Collision
            if (dist < minSep && dist > 0.001f) {
                float nx = dx / dist;
                float nz = dz / dist;
                float overlap = minSep - dist;

                // Player Dominance (80% push to NPC)
                float aShare = (i == 0) ? 0.2f : (j == 0) ? 0.8f : 0.5f;
                float bShare = 1.0f - aShare;

                a.posX -= nx * overlap * aShare;
                a.posZ -= nz * overlap * aShare;
                b.posX += nx * overlap * bShare;
                b.posZ += nz * overlap * bShare;

                // Collision with traffic causes Heat if hit hard
                if (involvesPlayer) {
                    float relSpeed = std::hypot(a.vx - b.vx, a.vz - b.vz);
                    if (relSpeed > 8.0f) {
                        TriggerHeat(state, 1);
                        VehicleInstance& npc = (i == 0) ? b : a;
                        if (npc.isPolice) {
                            TriggerHeat(state, 2);
                            npc.rammedByPlayerTimer = 2.0f;
                            // Impart player momentum to cop for wall slam
                            npc.vx = vehicles[0].vx * 1.5f;
                            npc.vz = vehicles[0].vz * 1.5f;
                        }
                    }
                }
            }
        }
    }
}

void VehicleSystem::Render3D(const std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                             int32_t activeVehicleIndex,
                             bool celShading) {
    for (size_t i = 0; i < MAX_VEHICLES; ++i) {
        const auto& v = vehicles[i];
        if (!v.active) continue;

        const VehicleSpec& spec = GetSpec(v.typeId);

        rlPushMatrix();
        rlTranslatef(v.posX, v.posY + spec.height * 0.5f, v.posZ);
        rlRotatef(v.rotationY * RAD2DEG, 0.0f, 1.0f, 0.0f);
        if (std::abs(v.driftAngle) > 0.01f) {
            rlRotatef(v.driftAngle * RAD2DEG * 0.5f, 0.0f, 1.0f, 0.0f);
        }

        // Palette Colors
        Color bodyColor{230, 25, 46, 255}; // Red (Cheetah default)
        if (v.isPolice) {
            bodyColor = Color{20, 25, 35, 255}; // ACPD Dark Cruiser
        } else if (v.typeId == static_cast<uint8_t>(VehicleType::Infernus)) {
            bodyColor = Color{255, 42, 133, 255}; // Hot Pink
        } else if (v.typeId == static_cast<uint8_t>(VehicleType::KaufmanCab)) {
            bodyColor = Color{255, 204, 0, 255}; // Yellow
        } else if (v.typeId == static_cast<uint8_t>(VehicleType::CubanHermes)) {
            bodyColor = Color{183, 28, 28, 255}; // Deep Crimson
        }

        // Chassis Lower
        Vector3 chassisSize{spec.width, spec.height * 0.55f, spec.length};
        DrawCubeV(Vector3{0.0f, -spec.height * 0.15f, 0.0f}, chassisSize, bodyColor);

        // Cabin Greenhouse / Roof
        Vector3 cabinSize{spec.width * 0.78f, spec.height * 0.45f, spec.length * 0.55f};
        Color glassColor{40, 50, 70, 255};
        DrawCubeV(Vector3{0.0f, spec.height * 0.32f, -spec.length * 0.08f}, cabinSize, glassColor);

        // Police Siren Strobes (Zero PointLight overhead, pure emissive)
        if (v.isPolice) {
            float blink = std::sin(GetTime() * 16.0f);
            Color sirenColor = (blink > 0.0f) ? Color{255, 0, 50, 255} : Color{0, 150, 255, 255};
            DrawCubeV(Vector3{0.0f, spec.height * 0.6f, -spec.length * 0.08f}, Vector3{0.6f, 0.2f, 0.3f}, sirenColor);
        }

        // Headlights
        DrawCubeV(Vector3{-spec.width * 0.35f, -spec.height * 0.1f, spec.length * 0.48f}, Vector3{0.3f, 0.2f, 0.1f}, Color{255, 255, 200, 255});
        DrawCubeV(Vector3{spec.width * 0.35f, -spec.height * 0.1f, spec.length * 0.48f}, Vector3{0.3f, 0.2f, 0.1f}, Color{255, 255, 200, 255});

        // Cel-Shading Outlines
        if (celShading) {
            DrawCubeWiresV(Vector3{0.0f, -spec.height * 0.15f, 0.0f}, chassisSize, Color{10, 10, 15, 255});
            DrawCubeWiresV(Vector3{0.0f, spec.height * 0.32f, -spec.length * 0.08f}, cabinSize, Color{10, 10, 15, 255});
        }

        rlPopMatrix();
    }
}

} // namespace RetroEngine
