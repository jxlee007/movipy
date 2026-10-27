// ==============================================================================
// Grand Theft Argon - WebAssembly C-ABI Export: Combat & Pedestrian Engine
// Exposes NPC AI crowd simulation, ballistics, and damage pipelines to WebAssembly
// ==============================================================================

#include "../include/engine_types.h"
#include "../include/combat_system.h"
#include <algorithm>
#include <cstring>

namespace {
    // Zero-heap static engine state mirrors for WebAssembly execution
    RetroEngine::GameEngineState s_CombatEngineState;
    std::array<RetroEngine::NPCInstance, RetroEngine::MAX_NPCS> s_Npcs;
    std::array<RetroEngine::ProjectileInstance, RetroEngine::MAX_PROJECTILES> s_Projectiles;
    std::array<RetroEngine::WeaponRecord, RetroEngine::WEAPON_COUNT> s_Weapons;
    bool s_CombatInitialized = false;
}

#pragma pack(push, 1)
struct WasmNPCOutput {
    uint8_t  active;
    uint8_t  state;      // 0=idle, 1=wandering, 2=fleeing, 3=attacking, 4=dead
    uint8_t  faction;    // 0=civilian, 1=acpd, 2=cartel, 3=cubans, 4=sharks
    uint8_t  weaponId;   // 0=fists, 1=katana, 2=revolver, 3=shotgun, 4=mac10, 5=m16, etc.
    float    posX, posY, posZ;
    float    rotationY;
    int16_t  health;
    int16_t  maxHealth;
};

struct WasmProjectileOutput {
    uint8_t  active;
    uint8_t  type;       // 0=fists, 1=katana, 2=revolver, etc.
    uint8_t  fromPlayer;
    uint8_t  padding;
    float    posX, posY, posZ;
    float    vx, vy, vz;
    float    lifeTimer;
    int16_t  damage;
};
#pragma pack(pop)

extern "C" {

void WasmCombat_Init() {
    RetroEngine::CombatSystem::Init(s_Npcs, s_Weapons);
    for (auto& p : s_Projectiles) {
        p = RetroEngine::ProjectileInstance{};
    }
    s_CombatEngineState.playerHealth = 100;
    s_CombatEngineState.playerArmor = 100;
    s_CombatEngineState.playerCash = 25400;
    s_CombatInitialized = true;
}

void WasmCombat_Update(float dt, float pX, float pY, float pZ, float pRot, int wantedStars, int isPlayerInVehicle) {
    if (!s_CombatInitialized) {
        WasmCombat_Init();
    }

    s_CombatEngineState.playerX = pX;
    s_CombatEngineState.playerY = pY;
    s_CombatEngineState.playerZ = pZ;
    s_CombatEngineState.playerRotationY = pRot;
    s_CombatEngineState.wantedStars = static_cast<uint8_t>(wantedStars);
    s_CombatEngineState.activeVehicleIndex = isPlayerInVehicle ? 0 : -1;

    RetroEngine::CombatSystem::Update(dt, s_CombatEngineState, s_Npcs, s_Projectiles, s_Weapons);
}

int WasmCombat_FireWeapon(int weaponId, float originX, float originY, float originZ, float dirX, float dirZ, int fromPlayer) {
    if (!s_CombatInitialized) return 0;
    bool success = RetroEngine::CombatSystem::FireWeapon(
        weaponId, originX, originY, originZ, dirX, dirZ, fromPlayer != 0,
        s_Projectiles, s_Npcs, s_CombatEngineState
    );
    return success ? 1 : 0;
}

void WasmCombat_DamageNPC(int id, int damage, float knockbackX, float knockbackZ) {
    if (!s_CombatInitialized) return;
    RetroEngine::CombatSystem::DamageNPC(id, static_cast<int16_t>(damage), knockbackX, knockbackZ, s_Npcs, s_CombatEngineState);
}

int WasmCombat_GetNPCs(WasmNPCOutput* outBuffer, int maxCount) {
    if (!s_CombatInitialized || !outBuffer || maxCount <= 0) return 0;

    int count = std::min<int>(maxCount, static_cast<int>(RetroEngine::MAX_NPCS));
    for (int i = 0; i < count; ++i) {
        const auto& npc = s_Npcs[i];
        outBuffer[i].active = npc.active;
        outBuffer[i].state = npc.state;
        outBuffer[i].faction = npc.faction;
        outBuffer[i].weaponId = npc.equippedWeapon;
        outBuffer[i].posX = npc.posX;
        outBuffer[i].posY = npc.posY;
        outBuffer[i].posZ = npc.posZ;
        outBuffer[i].rotationY = npc.rotationY;
        outBuffer[i].health = npc.health;
        outBuffer[i].maxHealth = npc.maxHealth;
    }
    return count;
}

int WasmCombat_GetProjectiles(WasmProjectileOutput* outBuffer, int maxCount) {
    if (!s_CombatInitialized || !outBuffer || maxCount <= 0) return 0;

    int written = 0;
    for (size_t i = 0; i < RetroEngine::MAX_PROJECTILES && written < maxCount; ++i) {
        const auto& p = s_Projectiles[i];
        if (!p.active) continue;

        outBuffer[written].active = p.active;
        outBuffer[written].type = p.weaponType;
        outBuffer[written].fromPlayer = p.fromPlayer;
        outBuffer[written].padding = 0;
        outBuffer[written].posX = p.posX;
        outBuffer[written].posY = p.posY;
        outBuffer[written].posZ = p.posZ;
        outBuffer[written].vx = p.vx;
        outBuffer[written].vy = p.vy;
        outBuffer[written].vz = p.vz;
        outBuffer[written].lifeTimer = p.lifeTimer;
        outBuffer[written].damage = p.damage;
        written++;
    }
    return written;
}

int WasmCombat_GetPlayerHealth() {
    return s_CombatEngineState.playerHealth;
}

int WasmCombat_GetPlayerArmor() {
    return s_CombatEngineState.playerArmor;
}

void WasmCombat_SetPlayerHealth(int health, int armor) {
    s_CombatEngineState.playerHealth = static_cast<int16_t>(health);
    s_CombatEngineState.playerArmor = static_cast<int16_t>(armor);
}

} // extern "C"
