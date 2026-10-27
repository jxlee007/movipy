#pragma once

#include "engine_types.h"
#include <raylib.h>

namespace RetroEngine {

class CombatSystem {
public:
    static void Init(std::array<NPCInstance, MAX_NPCS>& npcs,
                     std::array<WeaponRecord, WEAPON_COUNT>& weapons);

    static void Update(float dt,
                       GameEngineState& state,
                       std::array<NPCInstance, MAX_NPCS>& npcs,
                       std::array<ProjectileInstance, MAX_PROJECTILES>& projectiles,
                       std::array<WeaponRecord, WEAPON_COUNT>& weapons);

    static bool FireWeapon(int weaponId,
                           float originX, float originY, float originZ,
                           float dirX, float dirZ,
                           bool fromPlayer,
                           std::array<ProjectileInstance, MAX_PROJECTILES>& projectiles,
                           std::array<NPCInstance, MAX_NPCS>& npcs,
                           GameEngineState& state);

    static void DamageNPC(int npcIndex, int16_t damage, float knockbackX, float knockbackZ,
                          std::array<NPCInstance, MAX_NPCS>& npcs,
                          GameEngineState& state);

    static void DamagePlayer(int16_t damage, GameEngineState& state);

    static void Render3D(const std::array<NPCInstance, MAX_NPCS>& npcs,
                         const std::array<ProjectileInstance, MAX_PROJECTILES>& projectiles,
                         bool celShading);
};

} // namespace RetroEngine
