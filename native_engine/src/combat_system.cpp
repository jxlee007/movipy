#include "../include/combat_system.h"
#include <cmath>
#include <cstdlib>

namespace RetroEngine {

void CombatSystem::Init(std::array<NPCInstance, MAX_NPCS>& npcs,
                        std::array<WeaponRecord, WEAPON_COUNT>& weapons) {
    // Weapons Catalog Initial State
    // 0: Brass Knuckles / Fists (always unlocked)
    weapons[0].unlocked = 1;
    weapons[0].ammo = 999;
    // 1: Katana
    weapons[1].unlocked = 1;
    weapons[1].ammo = 999;
    // 2: Colt Python
    weapons[2].unlocked = 1;
    weapons[2].ammo = 48;
    // 3: Shotgun
    weapons[3].unlocked = 1;
    weapons[3].ammo = 64;
    // 4: Micro Uzi / MAC-10
    weapons[4].unlocked = 1;
    weapons[4].ammo = 240;
    // 5: M16A1
    weapons[5].unlocked = 1;
    weapons[5].ammo = 180;
    // 6: Stun Baton
    weapons[6].unlocked = 1;
    weapons[6].ammo = 999;
    // 7: Flamethrower
    weapons[7].unlocked = 1;
    weapons[7].ammo = 100;
    // 8: RPG-7
    weapons[8].unlocked = 1;
    weapons[8].ammo = 12;

    // Initialize 64 NPCs distributed systematically across districts
    for (size_t i = 0; i < MAX_NPCS; ++i) {
        NPCInstance& npc = npcs[i];
        npc.active = 1;
        npc.state = 1; // wandering
        npc.health = 100;
        npc.maxHealth = 100;
        npc.respawnTimer = 0.0f;
        npc.shootCooldown = 1.0f + static_cast<float>(i % 5) * 0.4f;

        // Determine district & faction distribution
        // 0..23 (24): Civilians in Ocean Beach & Downtown
        // 24..35 (12): ACPD Officers
        // 36..45 (10): Cartel (Downtown & Starfish)
        // 46..55 (10): Cubans (Little Haiti)
        // 56..63 (8): Sharks (Port Marina)
        float spawnRadius = 35.0f + static_cast<float>(i * 3.5f);
        float angle = (static_cast<float>(i) * 6.28318f) / static_cast<float>(MAX_NPCS);

        if (i < 24) {
            npc.faction = 0; // Civilian
            npc.equippedWeapon = 0; // Fists
            npc.isCop = 0;
        } else if (i < 36) {
            npc.faction = 1; // ACPD
            npc.equippedWeapon = (i % 2 == 0) ? 2 : 4; // Revolver or MAC-10
            npc.isCop = 1;
        } else if (i < 46) {
            npc.faction = 2; // Cartel
            npc.equippedWeapon = (i % 2 == 0) ? 4 : 1; // MAC-10 or Katana
            npc.isCop = 0;
        } else if (i < 56) {
            npc.faction = 3; // Cubans
            npc.equippedWeapon = (i % 2 == 0) ? 3 : 1; // Shotgun or Katana
            npc.isCop = 0;
        } else {
            npc.faction = 4; // Sharks
            npc.equippedWeapon = (i % 2 == 0) ? 2 : 0; // Revolver or Fists
            npc.isCop = 0;
        }

        npc.posX = std::cos(angle) * spawnRadius;
        npc.posY = 0.5f;
        npc.posZ = std::sin(angle) * spawnRadius;
        npc.spawnX = npc.posX;
        npc.spawnZ = npc.posZ;
        npc.vx = std::cos(angle + 1.57f) * 1.4f;
        npc.vz = std::sin(angle + 1.57f) * 1.4f;
        npc.rotationY = angle + 1.57f;
        npc.stateTimer = 3.0f + static_cast<float>(i % 4);
    }
}

void CombatSystem::Update(float dt,
                          GameEngineState& state,
                          std::array<NPCInstance, MAX_NPCS>& npcs,
                          std::array<ProjectileInstance, MAX_PROJECTILES>& projectiles,
                          std::array<WeaponRecord, WEAPON_COUNT>&) {
    const float px = state.playerX;
    const float pz = state.playerZ;

    // 1. UPDATE ACTIVE PROJECTILES & BALLISTICS
    for (auto& p : projectiles) {
        if (!p.active) continue;

        p.lifeTimer -= dt;
        if (p.lifeTimer <= 0.0f) {
            p.active = 0;
            continue;
        }

        p.posX += p.vx * dt;
        p.posY += p.vy * dt;
        p.posZ += p.vz * dt;

        // Arc gravity for lobbed throwables
        if (p.weaponType == 7) { // Flamethrower drops slightly
            p.vy -= 4.0f * dt;
        } else if (p.weaponType == 8) { // RPG straight rocket
            // maintain trajectory
        }

        // Projectile-to-Entity collision checks
        if (p.fromPlayer) {
            // Check collision against all NPCs
            for (size_t i = 0; i < MAX_NPCS; ++i) {
                NPCInstance& npc = npcs[i];
                if (!npc.active || npc.state == 4) continue; // dead

                float dx = npc.posX - p.posX;
                float dz = npc.posZ - p.posZ;
                float distSq = dx * dx + dz * dz;

                if (distSq < 1.44f) { // 1.2m radius hit
                    float hitDist = std::sqrt(distSq);
                    float dirX = (hitDist > 0.001f) ? (dx / hitDist) : 0.0f;
                    float dirZ = (hitDist > 0.001f) ? (dz / hitDist) : 1.0f;

                    DamageNPC(static_cast<int>(i), p.damage, dirX * 6.0f, dirZ * 6.0f, npcs, state);
                    p.active = 0; // consumed
                    break;
                }
            }
        } else {
            // Check collision against Player
            float dx = px - p.posX;
            float dz = pz - p.posZ;
            float distSq = dx * dx + dz * dz;

            if (distSq < 1.0f) { // 1.0m radius hit
                DamagePlayer(p.damage, state);
                p.active = 0; // consumed
            }
        }
    }

    // 2. UPDATE NPCS & AI BEHAVIOR
    for (size_t i = 0; i < MAX_NPCS; ++i) {
        NPCInstance& npc = npcs[i];
        if (!npc.active) continue;

        // Dead NPC respawn countdown
        if (npc.state == 4) { // dead
            npc.respawnTimer -= dt;
            if (npc.respawnTimer <= 0.0f) {
                npc.state = 1; // wander
                npc.health = npc.maxHealth;
                // Respawn on sidewalk ahead of player
                float respawnAngle = static_cast<float>(rand() % 628) * 0.01f;
                float respawnDist = 45.0f + static_cast<float>(rand() % 35);
                npc.posX = px + std::cos(respawnAngle) * respawnDist;
                npc.posZ = pz + std::sin(respawnAngle) * respawnDist;
                npc.posY = 0.5f;
                npc.vx = 0.0f;
                npc.vz = 0.0f;
            }
            continue;
        }

        // Infinite World Pedestrian Streaming Recycling (> 175m)
        float distToPlayerSq = (npc.posX - px) * (npc.posX - px) + (npc.posZ - pz) * (npc.posZ - pz);
        if (distToPlayerSq > 30625.0f) { // 175m squared
            float spawnAngle = static_cast<float>(rand() % 628) * 0.01f;
            float spawnDist = 40.0f + static_cast<float>(rand() % 40);
            npc.posX = px + std::cos(spawnAngle) * spawnDist;
            npc.posZ = pz + std::sin(spawnAngle) * spawnDist;
            npc.posY = 0.5f;
            npc.health = npc.maxHealth;
            npc.state = 1; // wander
        }

        float distToPlayer = std::sqrt(distToPlayerSq);

        // Hostility evaluation:
        // ACPD officers attack if player has wanted stars
        // Gang members attack if provoked or nearby combat
        bool shouldAttack = false;
        if (npc.faction == 1 && state.wantedStars > 0) {
            shouldAttack = true;
        } else if (npc.faction > 1 && npc.state == 3) {
            shouldAttack = true;
        }

        if (shouldAttack && distToPlayer < 28.0f) {
            npc.state = 3; // attacking
            float angleToPlayer = std::atan2(px - npc.posX, pz - npc.posZ);
            npc.rotationY = angleToPlayer;

            if (distToPlayer > 10.0f || npc.equippedWeapon == 1 || npc.equippedWeapon == 0) {
                // Chase player
                float chaseSpeed = (npc.equippedWeapon == 1) ? 5.8f : 3.8f;
                npc.vx = std::sin(angleToPlayer) * chaseSpeed;
                npc.vz = std::cos(angleToPlayer) * chaseSpeed;
            } else {
                // Tactical strafe
                float strafeSign = (i % 2 == 0) ? 1.0f : -1.0f;
                npc.vx = std::cos(angleToPlayer) * 2.0f * strafeSign;
                npc.vz = -std::sin(angleToPlayer) * 2.0f * strafeSign;
            }

            // Fire weapon at player
            npc.shootCooldown -= dt;
            if (npc.shootCooldown <= 0.0f && distToPlayer < 24.0f) {
                npc.shootCooldown = (npc.faction == 2) ? 0.9f : 1.4f;
                float dirX = std::sin(angleToPlayer);
                float dirZ = std::cos(angleToPlayer);
                FireWeapon(npc.equippedWeapon, npc.posX, npc.posY + 0.8f, npc.posZ, dirX, dirZ, false, projectiles, npcs, state);
            }
        } else if (npc.state == 2) { // fleeing
            npc.stateTimer -= dt;
            if (npc.stateTimer <= 0.0f) {
                npc.state = 1; // return to wandering
            }
            float fleeAngle = std::atan2(npc.posX - px, npc.posZ - pz);
            npc.vx = std::sin(fleeAngle) * 5.2f;
            npc.vz = std::cos(fleeAngle) * 5.2f;
            npc.rotationY = fleeAngle;
        } else { // wandering
            npc.stateTimer -= dt;
            if (npc.stateTimer <= 0.0f) {
                npc.stateTimer = 2.5f + static_cast<float>(rand() % 4);
                npc.rotationY += ((rand() % 100) * 0.01f - 0.5f) * 1.57f;
                npc.vx = std::sin(npc.rotationY) * 1.3f;
                npc.vz = std::cos(npc.rotationY) * 1.3f;
            }
        }

        // Apply velocities
        npc.posX += npc.vx * dt;
        npc.posZ += npc.vz * dt;
    }
}

bool CombatSystem::FireWeapon(int weaponId,
                             float originX, float originY, float originZ,
                             float dirX, float dirZ,
                             bool fromPlayer,
                             std::array<ProjectileInstance, MAX_PROJECTILES>& projectiles,
                             std::array<NPCInstance, MAX_NPCS>& npcs,
                             GameEngineState& state) {
    if (weaponId < 0 || weaponId >= WEAPON_COUNT) return false;

    // Melee weapons (0: Fists, 1: Katana, 6: Stun Baton)
    if (weaponId == 0 || weaponId == 1 || weaponId == 6) {
        float reach = (weaponId == 1) ? 3.6f : 2.6f;
        int16_t dmg = (weaponId == 1) ? 90 : ((weaponId == 6) ? 45 : 34);

        if (fromPlayer) {
            for (size_t i = 0; i < MAX_NPCS; ++i) {
                NPCInstance& npc = npcs[i];
                if (!npc.active || npc.state == 4) continue;

                float dx = npc.posX - originX;
                float dz = npc.posZ - originZ;
                float distSq = dx * dx + dz * dz;

                if (distSq < reach * reach) {
                    float dot = (dx * dirX + dz * dirZ) / std::max(0.1f, std::sqrt(distSq));
                    if (dot > 0.5f) { // in front of player
                        DamageNPC(static_cast<int>(i), dmg, dirX * 8.0f, dirZ * 8.0f, npcs, state);
                        return true;
                    }
                }
            }
        } else {
            float dx = state.playerX - originX;
            float dz = state.playerZ - originZ;
            float distSq = dx * dx + dz * dz;
            if (distSq < reach * reach) {
                DamagePlayer(dmg, state);
                return true;
            }
        }
        return true;
    }

    // Ranged projectile weapon specs
    float speed = 80.0f;
    float life = 0.4f;
    int16_t dmg = 25;
    int pellets = 1;
    float spread = 0.0f;

    switch (weaponId) {
        case 2: // Revolver (.357 Colt Python)
            speed = 90.0f; life = 0.35f; dmg = 95; pellets = 1; spread = 0.02f;
            break;
        case 3: // Shotgun
            speed = 70.0f; life = 0.28f; dmg = 30; pellets = 5; spread = 0.18f;
            break;
        case 4: // MAC-10
            speed = 85.0f; life = 0.32f; dmg = 24; pellets = 1; spread = 0.06f;
            break;
        case 5: // M16A1
            speed = 95.0f; life = 0.38f; dmg = 38; pellets = 1; spread = 0.03f;
            break;
        case 7: // Flamethrower
            speed = 22.0f; life = 0.65f; dmg = 18; pellets = 2; spread = 0.14f;
            break;
        case 8: // RPG-7
            speed = 48.0f; life = 0.85f; dmg = 250; pellets = 1; spread = 0.01f;
            break;
        default:
            break;
    }

    for (int p = 0; p < pellets; ++p) {
        // Find inactive projectile slot
        for (auto& proj : projectiles) {
            if (!proj.active) {
                proj.active = 1;
                proj.weaponType = static_cast<uint8_t>(weaponId);
                proj.fromPlayer = fromPlayer ? 1 : 0;
                proj.posX = originX;
                proj.posY = originY;
                proj.posZ = originZ;

                float pSpread = (pellets > 1 || spread > 0.001f)
                    ? ((static_cast<float>(rand() % 100) * 0.01f - 0.5f) * spread)
                    : 0.0f;

                float baseAngle = std::atan2(dirX, dirZ) + pSpread;
                proj.vx = std::sin(baseAngle) * speed;
                proj.vy = 0.0f;
                proj.vz = std::cos(baseAngle) * speed;
                proj.lifeTimer = life;
                proj.damage = dmg;
                break;
            }
        }
    }
    return true;
}

void CombatSystem::DamageNPC(int npcIndex, int16_t damage, float knockbackX, float knockbackZ,
                             std::array<NPCInstance, MAX_NPCS>& npcs,
                             GameEngineState& state) {
    if (npcIndex < 0 || npcIndex >= static_cast<int>(MAX_NPCS)) return;

    NPCInstance& npc = npcs[npcIndex];
    if (!npc.active || npc.state == 4) return;

    npc.health -= damage;
    npc.vx += knockbackX;
    npc.vz += knockbackZ;

    // Provocation: If civilian or gang is hit, alert nearby group
    if (npc.faction > 1) {
        npc.state = 3; // attack player
    } else if (npc.faction == 0) {
        npc.state = 2; // flee
        npc.stateTimer = 6.0f;
    }

    if (npc.health <= 0) {
        npc.health = 0;
        npc.state = 4; // dead
        npc.respawnTimer = 12.0f;
        npc.vx = 0.0f;
        npc.vz = 0.0f;

        // Player reward & wanted level escalation
        if (npc.faction == 1) { // killed cop
            state.wantedStars = std::min<uint8_t>(5, state.wantedStars + 2);
        } else if (npc.faction == 0) { // killed civilian
            state.wantedStars = std::min<uint8_t>(5, state.wantedStars + 1);
            state.playerCash += 150;
        } else { // killed gangster
            state.playerCash += 350;
        }
    }
}

void CombatSystem::DamagePlayer(int16_t damage, GameEngineState& state) {
    if (damage <= 0) return;

    if (state.playerArmor > 0) {
        int16_t armorAbsorb = std::min(state.playerArmor, damage);
        state.playerArmor -= armorAbsorb;
        damage -= armorAbsorb;
    }

    if (damage > 0) {
        state.playerHealth = std::max<int16_t>(0, state.playerHealth - damage);
    }
}

void CombatSystem::Render3D(const std::array<NPCInstance, MAX_NPCS>& npcs,
                            const std::array<ProjectileInstance, MAX_PROJECTILES>& projectiles,
                            bool celShading) {
    // Render NPCs
    for (const auto& npc : npcs) {
        if (!npc.active) continue;
        if (npc.state == 4) { // dead: draw prone
            Vector3 pos{npc.posX, 0.2f, npc.posZ};
            DrawCubeV(pos, Vector3{1.6f, 0.3f, 0.6f}, Color{140, 140, 140, 255});
            continue;
        }

        Vector3 pos{npc.posX, npc.posY + 0.9f, npc.posZ};
        Color factionColor{220, 180, 140, 255};
        if (npc.faction == 1) factionColor = Color{40, 70, 140, 255}; // ACPD blue
        else if (npc.faction == 2) factionColor = Color{255, 60, 120, 255}; // Cartel pink
        else if (npc.faction == 3) factionColor = Color{240, 200, 50, 255}; // Cubans yellow
        else if (npc.faction == 4) factionColor = Color{140, 40, 200, 255}; // Sharks purple

        DrawCubeV(pos, Vector3{0.6f, 1.8f, 0.6f}, factionColor);
        if (celShading) {
            DrawCubeWiresV(pos, Vector3{0.6f, 1.8f, 0.6f}, Color{10, 10, 15, 255});
        }
    }

    // Render Projectiles
    for (const auto& p : projectiles) {
        if (!p.active) continue;
        Color bulletColor{255, 220, 50, 255};
        float sphereRadius = 0.25f;
        if (p.weaponType == 7) { // flamethrower
            bulletColor = Color{255, 90, 20, 255};
            sphereRadius = 0.45f;
        } else if (p.weaponType == 8) { // RPG
            bulletColor = Color{255, 40, 40, 255};
            sphereRadius = 0.35f;
        }
        DrawSphere(Vector3{p.posX, p.posY, p.posZ}, sphereRadius, bulletColor);
    }
}

} // namespace RetroEngine
