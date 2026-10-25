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
    // Fletcher-16: Compute on payload (exclude SaveHeader)
    uint32_t sum1 = 0, sum2 = 0;
    const uint8_t* data = reinterpret_cast<const uint8_t*>(&blob) + sizeof(SaveHeader);
    size_t len = sizeof(SaveGameBlob) - sizeof(SaveHeader);

    for (size_t i = 0; i < len; ++i) {
        sum1 = (sum1 + data[i]) % 255;
        sum2 = (sum2 + sum1) % 255;
    }

    return static_cast<uint16_t>((sum2 << 8) | sum1);
}

bool SaveSystem::ValidateChecksum(const SaveGameBlob& blob) {
    uint16_t expected = blob.header.checksum;
    uint16_t computed = ComputeChecksum(blob);
    return expected == computed;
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

    // Compute checksum over payload
    blob.header.checksum = ComputeChecksum(blob);

    const char* path = GetStoragePath();
    FILE* file = std::fopen(path, "wb");
    if (!file) {
        std::fprintf(stderr, "[SAVE] Failed to open %s for writing\n", path);
        return false;
    }

    size_t written = std::fwrite(&blob, sizeof(SaveGameBlob), 1, file);
    std::fclose(file);

    if (written != 1) {
        std::fprintf(stderr, "[SAVE] Failed to write SaveGameBlob to %s\n", path);
        return false;
    }

#if defined(__EMSCRIPTEN__)
    EM_ASM(
        FS.syncfs(false, function (err) {
            if (err) {
                console.error('[IDBFS] save sync error:', err);
            } else {
                console.log('[IDBFS] Save data flushed into browser IndexedDB');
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
    FILE* file = std::fopen(path, "rb");
    if (!file) {
        std::fprintf(stderr, "[LOAD] Save file not found: %s\n", path);
        return false;
    }

    SaveGameBlob blob{};
    size_t readCount = std::fread(&blob, sizeof(SaveGameBlob), 1, file);
    std::fclose(file);

    if (readCount != 1) {
        std::fprintf(stderr, "[LOAD] Failed to read SaveGameBlob (incomplete file: %s)\n", path);
        return false;
    }

    // Verify magic header and version
    if (blob.header.magic != SAVE_MAGIC) {
        std::fprintf(stderr, "[LOAD] Invalid save magic: 0x%08X (expected 0x%08X)\n", blob.header.magic, SAVE_MAGIC);
        return false;
    }

    if (blob.header.version != SAVE_VERSION) {
        std::fprintf(stderr, "[LOAD] Save version mismatch: %u (expected %u)\n", blob.header.version, SAVE_VERSION);
        return false;
    }

    if (!ValidateChecksum(blob)) {
        std::fprintf(stderr, "[LOAD] Checksum validation failed (corrupted save)\n");
        return false;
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
    FILE* file = std::fopen(path, "rb");
    if (!file) return false;

    SaveHeader header{};
    size_t readCount = std::fread(&header, sizeof(SaveHeader), 1, file);
    std::fclose(file);

    return (readCount == 1 && header.magic == SAVE_MAGIC && header.version == SAVE_VERSION);
}

} // namespace RetroEngine
