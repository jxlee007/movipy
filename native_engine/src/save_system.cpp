#include "../include/save_system.h"
#include <fstream>
#include <cstring>
#include <cstdio>

#if defined(__EMSCRIPTEN__)
#include <emscripten.h>
#endif

namespace RetroEngine {

static constexpr const char* DEFAULT_SAVE_PATH = "save.dat";
static constexpr const char* IDBFS_SAVE_PATH   = "/save/save.dat";

const char* SaveSystem::GetStoragePath() {
#if defined(__EMSCRIPTEN__)
    return IDBFS_SAVE_PATH;
#else
    return DEFAULT_SAVE_PATH;
#endif
}

void SaveSystem::InitStorage() {
#if defined(__EMSCRIPTEN__)
    EM_ASM(
        FS.mkdir('/save');
        FS.mount(IDBFS, {}, '/save');
        FS.syncfs(true, function (err) {
            if (err) {
                console.error('IDBFS mount sync error:', err);
            } else {
                console.log('IDBFS storage mounted successfully at /save');
            }
        });
    );
#endif
}

uint16_t SaveSystem::ComputeChecksum(const SaveGameBlob& blob) {
    const uint8_t* bytes = reinterpret_cast<const uint8_t*>(&blob);
    // Exclude checksum field itself from sum
    size_t checksumOffset = offsetof(SaveHeader, checksum);
    uint16_t sum = 0xAA55;
    for (size_t i = 0; i < sizeof(SaveGameBlob); ++i) {
        if (i == checksumOffset || i == checksumOffset + 1) continue;
        sum = static_cast<uint16_t>((sum << 1) | (sum >> 15));
        sum ^= bytes[i];
    }
    return sum;
}

bool SaveSystem::SaveGame(const GameEngineState& state,
                         const std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                         const std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                         const std::array<MissionRecord, MAX_MISSIONS>& missions) {
    SaveGameBlob blob{};
    blob.header.magic = SAVE_MAGIC;
    blob.header.version = SAVE_VERSION;

    // Player data
    blob.player.posX = state.playerX;
    blob.player.posY = state.playerY;
    blob.player.posZ = state.playerZ;
    blob.player.rotationY = state.playerRotationY;
    blob.player.health = state.playerHealth;
    blob.player.armor = state.playerArmor;
    blob.player.cash = state.playerCash;
    blob.player.wantedStars = state.wantedStars;
    blob.player.currentWeapon = state.currentWeaponSlot;

    // Commodities & weapons & missions
    std::memcpy(blob.commodities, commodities.data(), sizeof(blob.commodities));
    std::memcpy(blob.weapons, weapons.data(), sizeof(blob.weapons));
    std::memcpy(blob.missions, missions.data(), sizeof(blob.missions));
    blob.playTimeSeconds = static_cast<uint32_t>(state.sessionTime);

    blob.header.checksum = ComputeChecksum(blob);

    const char* path = GetStoragePath();
    std::ofstream out(path, std::ios::binary | std::ios::trunc);
    if (!out.is_open()) {
        return false;
    }

    out.write(reinterpret_cast<const char*>(&blob), sizeof(SaveGameBlob));
    out.flush();
    out.close();

#if defined(__EMSCRIPTEN__)
    EM_ASM(
        FS.syncfs(false, function (err) {
            if (err) {
                console.error('IDBFS save sync error:', err);
            } else {
                console.log('Save data flushed into browser IndexedDB');
            }
        });
    );
#endif

    return true;
}

bool SaveSystem::LoadGame(GameEngineState& state,
                         std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                         std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                         std::array<MissionRecord, MAX_MISSIONS>& missions) {
    const char* path = GetStoragePath();
    std::ifstream in(path, std::ios::binary);
    if (!in.is_open()) {
        return false;
    }

    SaveGameBlob blob{};
    in.read(reinterpret_cast<char*>(&blob), sizeof(SaveGameBlob));
    if (!in.good() && !in.eof()) {
        return false;
    }
    in.close();

    // Verify magic header and checksum
    if (blob.header.magic != SAVE_MAGIC || blob.header.version != SAVE_VERSION) {
        return false;
    }

    uint16_t expectedChecksum = ComputeChecksum(blob);
    if (blob.header.checksum != expectedChecksum) {
        return false; // Corrupted save
    }

    // Apply player state
    state.playerX = blob.player.posX;
    state.playerY = blob.player.posY;
    state.playerZ = blob.player.posZ;
    state.playerRotationY = blob.player.rotationY;
    state.playerHealth = blob.player.health;
    state.playerArmor = blob.player.armor;
    state.playerCash = blob.player.cash;
    state.wantedStars = blob.player.wantedStars;
    state.currentWeaponSlot = blob.player.currentWeapon;
    state.sessionTime = static_cast<float>(blob.playTimeSeconds);

    std::memcpy(commodities.data(), blob.commodities, sizeof(blob.commodities));
    std::memcpy(weapons.data(), blob.weapons, sizeof(blob.weapons));
    std::memcpy(missions.data(), blob.missions, sizeof(blob.missions));

    return true;
}

bool SaveSystem::HasSaveFile() {
    const char* path = GetStoragePath();
    std::ifstream in(path, std::ios::binary);
    if (!in.is_open()) return false;
    
    SaveHeader header{};
    in.read(reinterpret_cast<char*>(&header), sizeof(SaveHeader));
    return (header.magic == SAVE_MAGIC && header.version == SAVE_VERSION);
}

} // namespace RetroEngine
