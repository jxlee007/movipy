#include "../include/combat_system.h"
#include <cmath>

namespace RetroEngine {

void CombatSystem::Init(std::array<NPCInstance, MAX_NPCS>& npcs,
                        std::array<WeaponRecord, WEAPON_COUNT>& weapons) {
    for (auto& npc : npcs) {
        npc = NPCInstance{};
    }

    // Weapons Catalog Initial State
    // 0: Brass Knuckles (always unlocked)
    weapons[0].unlocked = 1;
    weapons[0].ammo = 999;
    // 1: Katana
    weapons[1].unlocked = 1;
    weapons[1].ammo = 999;
    // 2: Colt Python
    weapons[2].unlocked = 1;
    weapons[2].ammo = 48;
    // 3: Micro Uzi
    weapons[3].unlocked = 1;
    weapons[3].ammo = 180;
    // 4..8: Other weapons initially locked
    for (size_t i = 4; i < WEAPON_COUNT; ++i) {
        weapons[i].unlocked = 0;
        weapons[i].ammo = 0;
    }
}

void CombatSystem::Update(float dt,
                          GameEngineState& state,
                          std::array<NPCInstance, MAX_NPCS>& npcs,
                          std::array<ProjectileInstance, MAX_PROJECTILES>& projectiles,
                          std::array<WeaponRecord, WEAPON_COUNT>&) {
    // Update active projectiles
    for (auto& p : projectiles) {
        if (!p.active) continue;
        p.lifeTimer -= dt;
        if (p.lifeTimer <= 0.0f) {
            p.active = 0;
            continue;
        }
        p.posX += p.vx * dt;
        p.posZ += p.vz * dt;
    }

    // Update NPCs
    for (auto& npc : npcs) {
        if (!npc.active) continue;
        npc.stateTimer -= dt;
        if (npc.stateTimer <= 0.0f) {
            npc.stateTimer = 3.0f;
            npc.rotationY += 0.5f;
        }
        npc.posX += npc.vx * dt;
        npc.posZ += npc.vz * dt;
    }
}

void CombatSystem::Render3D(const std::array<NPCInstance, MAX_NPCS>& npcs,
                            const std::array<ProjectileInstance, MAX_PROJECTILES>& projectiles,
                            bool celShading) {
    // Render NPCs
    for (const auto& npc : npcs) {
        if (!npc.active) continue;
        Vector3 pos{npc.posX, 0.9f, npc.posZ};
        DrawCubeV(pos, Vector3{0.6f, 1.8f, 0.6f}, Color{220, 180, 140, 255});
        if (celShading) {
            DrawCubeWiresV(pos, Vector3{0.6f, 1.8f, 0.6f}, Color{10, 10, 15, 255});
        }
    }

    // Render Projectiles
    for (const auto& p : projectiles) {
        if (!p.active) continue;
        DrawSphere(Vector3{p.posX, 1.0f, p.posZ}, 0.25f, Color{255, 220, 50, 255});
    }
}

} // namespace RetroEngine
