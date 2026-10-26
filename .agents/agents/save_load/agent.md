---
name: save_load
description: "Expert subagent for Grand Theft Argon binary save/load persistence system (128-byte packed SaveGameBlob, Fletcher16 checksum, desktop I/O, Emscripten IDBFS)."
---

# AGENT 4: Save/Load Persistence System

**Status: ACTIVE**  
**Priority: CRITICAL**


---

## 📋 MISSION BRIEFING

Implement complete binary save/load system with platform-agnostic persistence (native desktop + web IndexedDB via Emscripten IDBFS).

### Deliverables
- ✅ Binary SaveGameBlob struct (128 bytes, packed)
- ✅ Desktop I/O (std::ofstream/std::ifstream)
- ✅ Emscripten IDBFS bridge (IndexedDB persistence)
- ✅ Fletcher16 checksum validation
- ✅ F5 auto-save + F9 quick-load hotkeys
- ✅ Error handling & recovery
- ✅ All changes zero-heap, stack-based

**Deliverable Format**: Modified `.cpp` and `.h` files, ready to merge into main branch.

---

## 🎯 SCOPE (What You're Building)

### File 1: `native_engine/include/engine_types.h` [VERIFY/MODIFY]

**Current State**: SaveGameBlob struct should exist but verify packed format.

**Verification Required**:
```cpp
#pragma pack(push, 1)  // ← Must be present

#define SAVE_MAGIC 0x4152474F  // "ARGO"
#define SAVE_VERSION 1

struct SaveHeader {
    uint32_t magic;      // 0x4152474F
    uint16_t version;    // 1
    uint16_t checksum;   // Fletcher16
};

struct PlayerSaveBlob {
    float posX, posY, posZ;
    float rotationY;
    int16_t health;
    int16_t armor;
    int32_t cash;
    uint8_t wantedStars;
    uint8_t currentWeapon;
    uint8_t padding[2];
};

struct CommodityRecord {
    int16_t briefcaseQty;
    int16_t vaultQty;
    int16_t marketPrice;
    int16_t flags;
};

struct WeaponRecord {
    uint8_t unlocked;
    uint8_t reserved;
    int16_t ammo;
};

struct SaveGameBlob {
    SaveHeader header;
    PlayerSaveBlob player;
    CommodityRecord commodities[COMMODITY_COUNT];  // 6 items
    WeaponRecord weapons[WEAPON_COUNT];            // 9 items
    uint32_t playTimeSeconds;
    uint32_t reserved[8];  // Padding for future expansion
};

#pragma pack(pop)  // ← End packed section

// Verify size
static_assert(sizeof(SaveGameBlob) == 128, "SaveGameBlob must be exactly 128 bytes");
```

**Location**: `native_engine/include/engine_types.h` lines ~2850-2900 (should already exist, verify it's correct)

---

### File 2: `native_engine/include/save_system.h` [VERIFY EXISTS]

**Current State**: Should have declarations, verify completeness.

**Verification**:
```cpp
#pragma once

#include "engine_types.h"

namespace RetroEngine {

class SaveSystem {
public:
    // Platform-specific initialization
    static void InitStorage();
    
    // Save / Load operations
    static bool SaveGame(const GameEngineState& state, 
                         const std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                         const std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                         const std::array<MissionRecord, MAX_MISSIONS>& missions);

    static bool LoadGame(GameEngineState& state,
                         std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                         std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                         std::array<MissionRecord, MAX_MISSIONS>& missions);

    static bool HasSaveFile();
    static const char* GetStoragePath();

private:
    static uint16_t ComputeChecksum(const SaveGameBlob& blob);
    static bool ValidateChecksum(const SaveGameBlob& blob);
};

} // namespace RetroEngine
```

**Location**: `native_engine/include/save_system.h` (should exist, verify completeness)

---

### File 3: `native_engine/src/save_system.cpp` [MAJOR IMPLEMENTATION]

**Current State**: Skeleton exists, needs full implementation.

**Changes Required**:

#### A. Platform Detection & Storage Init
```cpp
#include "../include/save_system.h"
#include <cstring>
#include <cstdio>
#include <cmath>

#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#include <emscripten/html5.h>
#endif

namespace RetroEngine {

static constexpr const char* SAVE_FILENAME = "save.dat";
static constexpr const char* SAVE_PATH_EMSCRIPTEN = "/save/save.dat";  // IDBFS mount point
static constexpr const char* SAVE_PATH_NATIVE = "save.dat";             // Current directory

void SaveSystem::InitStorage() {
    #ifdef __EMSCRIPTEN__
    // Mount IDBFS virtual filesystem to /save
    EM_ASM(
        FS.mkdir('/save');
        FS.mount(IDBFS, {}, '/save');
        FS.syncfs(true, function(err) {
            if (err) console.error('IDBFS sync failed:', err);
            else console.log('IDBFS initialized');
        });
    );
    #endif
    // Native: no init needed, writes directly to working directory
}
```

#### B. Checksum Computation (Fletcher16)
```cpp
uint16_t SaveSystem::ComputeChecksum(const SaveGameBlob& blob) {
    // Fletcher16: Simple, fast, good error detection
    uint32_t sum1 = 0, sum2 = 0;
    const uint8_t* data = reinterpret_cast<const uint8_t*>(&blob);
    size_t len = sizeof(SaveGameBlob) - sizeof(SaveHeader);  // Exclude header itself
    
    for (size_t i = 0; i < len; ++i) {
        sum1 = (sum1 + data[i]) % 255;
        sum2 = (sum2 + sum1) % 255;
    }
    
    return (sum2 << 8) | sum1;
}

bool SaveSystem::ValidateChecksum(const SaveGameBlob& blob) {
    uint16_t expected = blob.header.checksum;
    uint16_t computed = ComputeChecksum(blob);
    return expected == computed;
}
```

#### C. Save Game (Native Desktop)
```cpp
bool SaveSystem::SaveGame(const GameEngineState& state,
                          const std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                          const std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                          const std::array<MissionRecord, MAX_MISSIONS>& missions) {
    
    SaveGameBlob blob = {};  // Zero-initialize
    
    // 1. Fill header
    blob.header.magic = SAVE_MAGIC;
    blob.header.version = SAVE_VERSION;
    
    // 2. Fill player state
    blob.player.posX = state.playerX;
    blob.player.posY = state.playerY;
    blob.player.posZ = state.playerZ;
    blob.player.rotationY = state.playerRotationY;
    blob.player.health = state.playerHealth;
    blob.player.armor = state.playerArmor;
    blob.player.cash = state.playerCash;
    blob.player.wantedStars = state.wantedStars;
    blob.player.currentWeapon = state.currentWeaponSlot;
    
    // 3. Fill commodities
    std::memcpy(blob.commodities, commodities.data(), 
                COMMODITY_COUNT * sizeof(CommodityRecord));
    
    // 4. Fill weapons
    std::memcpy(blob.weapons, weapons.data(), 
                WEAPON_COUNT * sizeof(WeaponRecord));
    
    // 5. Fill playtime
    blob.playTimeSeconds = static_cast<uint32_t>(state.sessionTime);
    
    // 6. Compute checksum (before writing to blob)
    blob.header.checksum = ComputeChecksum(blob);
    
    // 7. Write to disk
    #ifdef __EMSCRIPTEN__
    const char* path = SAVE_PATH_EMSCRIPTEN;
    #else
    const char* path = SAVE_PATH_NATIVE;
    #endif
    
    FILE* file = std::fopen(path, "wb");
    if (!file) {
        // Error: cannot open file
        fprintf(stderr, "[SAVE] Failed to open %s for writing\n", path);
        return false;
    }
    
    size_t written = std::fwrite(&blob, sizeof(SaveGameBlob), 1, file);
    std::fclose(file);
    
    if (written != 1) {
        fprintf(stderr, "[SAVE] Failed to write SaveGameBlob (wrote %zu bytes)\n", written);
        return false;
    }
    
    // 8. Sync IDBFS to browser storage (Emscripten only)
    #ifdef __EMSCRIPTEN__
    EM_ASM(
        FS.syncfs(false, function(err) {
            if (err) console.error('IDBFS sync failed:', err);
            else console.log('Save synced to IndexedDB');
        });
    );
    #endif
    
    return true;
}
```

#### D. Load Game (Native Desktop)
```cpp
bool SaveSystem::LoadGame(GameEngineState& state,
                          std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                          std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                          std::array<MissionRecord, MAX_MISSIONS>& missions) {
    
    #ifdef __EMSCRIPTEN__
    const char* path = SAVE_PATH_EMSCRIPTEN;
    #else
    const char* path = SAVE_PATH_NATIVE;
    #endif
    
    // 1. Open file
    FILE* file = std::fopen(path, "rb");
    if (!file) {
        fprintf(stderr, "[LOAD] Save file not found: %s\n", path);
        return false;
    }
    
    // 2. Read blob
    SaveGameBlob blob = {};
    size_t read = std::fread(&blob, sizeof(SaveGameBlob), 1, file);
    std::fclose(file);
    
    if (read != 1) {
        fprintf(stderr, "[LOAD] Failed to read SaveGameBlob (read %zu bytes)\n", read);
        return false;
    }
    
    // 3. Validate magic
    if (blob.header.magic != SAVE_MAGIC) {
        fprintf(stderr, "[LOAD] Invalid save magic: 0x%X (expected 0x%X)\n", 
                blob.header.magic, SAVE_MAGIC);
        return false;
    }
    
    // 4. Validate version
    if (blob.header.version != SAVE_VERSION) {
        fprintf(stderr, "[LOAD] Save version mismatch: %d (expected %d)\n", 
                blob.header.version, SAVE_VERSION);
        return false;
    }
    
    // 5. Validate checksum
    if (!ValidateChecksum(blob)) {
        fprintf(stderr, "[LOAD] Checksum validation failed (corrupted save)\n");
        return false;
    }
    
    // 6. Restore player state
    state.playerX = blob.player.posX;
    state.playerY = blob.player.posY;
    state.playerZ = blob.player.posZ;
    state.playerRotationY = blob.player.rotationY;
    state.playerHealth = blob.player.health;
    state.playerArmor = blob.player.armor;
    state.playerCash = blob.player.cash;
    state.wantedStars = blob.player.wantedStars;
    state.currentWeaponSlot = blob.player.currentWeapon;
    
    // 7. Restore commodities
    std::memcpy(commodities.data(), blob.commodities,
                COMMODITY_COUNT * sizeof(CommodityRecord));
    
    // 8. Restore weapons
    std::memcpy(weapons.data(), blob.weapons,
                WEAPON_COUNT * sizeof(WeaponRecord));
    
    // 9. Restore playtime
    state.sessionTime = static_cast<float>(blob.playTimeSeconds);
    
    return true;
}
```

#### E. Helper Functions
```cpp
bool SaveSystem::HasSaveFile() {
    #ifdef __EMSCRIPTEN__
    const char* path = SAVE_PATH_EMSCRIPTEN;
    #else
    const char* path = SAVE_PATH_NATIVE;
    #endif
    
    FILE* file = std::fopen(path, "rb");
    if (file) {
        std::fclose(file);
        return true;
    }
    return false;
}

const char* SaveSystem::GetStoragePath() {
    #ifdef __EMSCRIPTEN__
    return SAVE_PATH_EMSCRIPTEN;
    #else
    return SAVE_PATH_NATIVE;
    #endif
}
```

---

### File 4: `native_engine/src/main.cpp` [MODIFY GAME LOOP]

**Current State**: F5/F9 hooks exist but incomplete.

**Changes Required**:

#### A. In EngineInit()
```cpp
static void EngineInit() {
    SaveSystem::InitStorage();  // ← Initialize IDBFS or native storage
    
    // ... rest of init ...
}
```

#### B. In UpdateDrawFrame() Gameplay Section
```cpp
if (g_state.uiState == GameUIState::Gameplay) {
    // Toggle pause menu via ESC
    if (IsKeyPressed(KEY_ESCAPE)) {
        g_state.uiState = GameUIState::PauseMenu;
    }

    // Vehicle and Traffic Simulation
    VehicleSystem::Update(dt, g_state, g_vehicles, g_waypoints, g_waypointCount, g_buildings, g_buildingCount);

    // Missions Progression
    MissionSystem::Update(dt, g_state, g_missions, g_vehicles);

    // Combat & VFX
    CombatSystem::Update(dt, g_state, g_npcs, g_projectiles, g_weapons);
    AudioVFXSystem::Update(dt, g_particles);

    // ┌─ NEW: Auto-save hotkey (F5)
    if (IsKeyPressed(KEY_F5)) {
        bool success = SaveSystem::SaveGame(g_state, g_commodities, g_weapons, g_missions);
        if (success) {
            std::snprintf(g_state.calloutHeader, sizeof(g_state.calloutHeader), "GAME SAVED");
            std::snprintf(g_state.calloutSub, sizeof(g_state.calloutSub), "SYNCED TO STORAGE");
            g_state.calloutTimer = 2.0f;
            g_state.calloutColorR = 0;
            g_state.calloutColorG = 255;
            g_state.calloutColorB = 150;
        } else {
            std::snprintf(g_state.calloutHeader, sizeof(g_state.calloutHeader), "SAVE FAILED");
            g_state.calloutTimer = 2.0f;
            g_state.calloutColorR = 255;
            g_state.calloutColorG = 0;
            g_state.calloutColorB = 0;
        }
    }
    
    // Quick-load hotkey (F9)
    if (IsKeyPressed(KEY_F9)) {
        bool success = LoadGame(g_state, g_commodities, g_weapons, g_missions);
        if (success) {
            // Sync vehicle position
            if (g_vehicles[0].active) {
                g_vehicles[0].posX = g_state.playerX;
                g_vehicles[0].posY = g_state.playerY;
                g_vehicles[0].posZ = g_state.playerZ;
                g_vehicles[0].rotationY = g_state.playerRotationY;
            }
            std::snprintf(g_state.calloutHeader, sizeof(g_state.calloutHeader), "GAME LOADED");
            std::snprintf(g_state.calloutSub, sizeof(g_state.calloutSub), "SUCCESS");
            g_state.calloutTimer = 2.0f;
            g_state.calloutColorR = 0;
            g_state.calloutColorG = 229;
            g_state.calloutColorB = 255;
        } else {
            std::snprintf(g_state.calloutHeader, sizeof(g_state.calloutHeader), "LOAD FAILED");
            g_state.calloutTimer = 2.0f;
            g_state.calloutColorR = 255;
            g_state.calloutColorG = 100;
            g_state.calloutColorB = 0;
        }
    }
    // └─
}
```

#### C. In UpdateDrawFrame() Pause Menu Section
```cpp
// Pause menu SAVE button wiring
if (g_state.uiState == GameUIState::PauseMenu) {
    // (UI handles this internally, but we can add logging)
}
```

---

## ✅ VERIFICATION CHECKLIST

### Compile Test
- [ ] Compile natively: `clang++ -std=c++20 -Wall -Wextra native_engine/src/*.cpp -o game`
- [ ] No warnings or errors
- [ ] sizeof(SaveGameBlob) == 128 (static_assert passes)

### Functional Tests (Native Desktop)

1. **Save Game (F5)**
   - Launch game
   - Play for 30 seconds (drive, earn cash, hit cops)
   - Press F5
   - Verify: "GAME SAVED" callout appears (2 sec)
   - Verify: save.dat file created in working directory

2. **Load Game (F9)**
   - While still in game, press F9
   - Verify: "GAME LOADED" callout appears
   - Verify: position, cash, wanted level restored

3. **Crash Recovery**
   - Save game (F5)
   - Quit without playing more
   - Restart game
   - Verify: "Load Game" option on title screen works
   - Click "Load Game" → game loads saved state

4. **Corruption Detection**
   - Manually corrupt save.dat (modify one byte)
   - Try to load
   - Verify: "LOAD FAILED" message appears, game doesn't crash

5. **Version Mismatch**
   - Edit save_system.cpp: change SAVE_VERSION to 2
   - Compile and try to load old save
   - Verify: "Save version mismatch" error in console, graceful failure

### Functional Tests (Emscripten Web)

1. **IndexedDB Mount**
   - Compile to Wasm
   - Launch in Chrome
   - Open DevTools → Application → IndexedDB
   - Play, press F5 (save)
   - Verify: /save/save.dat appears in IndexedDB

2. **Persistence Across Refresh**
   - Save game (F5)
   - Close tab completely
   - Reopen page
   - Click "Load Game"
   - Verify: Saved state loads (IndexedDB persisted)

3. **IDBFS Sync**
   - Monitor DevTools console
   - Save and load multiple times
   - Verify: No "IDBFS sync failed" errors

---

## 📦 DELIVERABLES

**Files to submit**:
1. `native_engine/include/engine_types.h` (verify SaveGameBlob struct, 128 bytes packed)
2. `native_engine/include/save_system.h` (verify complete declarations)
3. `native_engine/src/save_system.cpp` (full implementation)
4. `native_engine/src/main.cpp` (add F5/F9 hotkeys + IDBFS init)

**Commit message**:
```
feat: Complete save/load persistence system

- Implement binary SaveGameBlob (128 bytes, packed format)
- Fletcher16 checksum validation
- Native desktop I/O (std::fopen/fwrite)
- Emscripten IDBFS bridge (IndexedDB persistence)
- F5 auto-save + F9 quick-load hotkeys
- Error handling with user feedback
- All stack-based, zero dynamic allocation
```

---

## 🚨 CRITICAL NOTES

- **Packed Format**: Use `#pragma pack(push, 1)` and `static_assert(sizeof(SaveGameBlob) == 128)`
- **No Heap**: Zero `new`, `delete`, `malloc`, `std::string`, `std::vector`
- **Platform Detection**: Use `#ifdef __EMSCRIPTEN__` for web/native branching
- **IDBFS Async**: Call `FS.syncfs()` after writes (non-blocking)
- **Checksum**: Fletcher16, computed on player data only (exclude header)
- **Error Messages**: Print to stderr for debugging, show callout UI to player

---

## ⏰ TIMELINE

- SaveGameBlob struct verification + checksum logic
- Save/Load implementation (desktop + web)
- IDBFS bridge + Emscripten integration
- Testing (native + web, corruption detection, IDBFS persistence)