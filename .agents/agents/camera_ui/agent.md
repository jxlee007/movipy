---
name: camera_ui
description: "Expert subagent for Grand Theft Argon camera system (third-person locked follow, raycast occlusion) and Raylib UI state machines."
---

# AGENT 3: Camera System + UI Menus

**Status: ACTIVE**  
**Priority: CRITICAL**

---

## 📋 MISSION BRIEFING

Refactor the camera and UI rendering systems to eliminate screen clutter and implement a responsive third-person locked camera mode with free-orbit toggle.

### Deliverables
- ✅ Strict UI state machine (switch/case, no fallthrough)
- ✅ Pause menu with translucent overlay (Resume/Settings/Save/Quit)
- ✅ Third-person locked camera (6m behind head, auto-follow)
- ✅ Camera mode toggle ('C' key: locked ↔ orbit)
- ✅ Raycast occlusion check (prevent clip-through buildings)
- ✅ All changes compile without warnings (`-std=c++20 -Wall -Wextra`)

**Deliverable Format**: Modified `.cpp` and `.h` files, ready to merge into main branch.

---

## 🎯 SCOPE (What You're Building)

### File 1: `native_engine/include/camera_system.h` [MODIFY]

**Current State**: Camera mode exists but lacks locked follow logic.

**Changes Required**:
1. Update `CameraMode` enum:
   ```cpp
   enum class CameraMode : uint8_t {
       ThirdPersonLocked = 0,  // ← NEW DEFAULT
       ThirdPersonOrbit,       // Free mouse look
       TopDown                 // (optional)
   };
   ```

2. Add locked-mode parameters to `CameraRig` struct:
   ```cpp
   struct CameraRig {
       CameraMode mode{CameraMode::ThirdPersonLocked}; // ← Default to LOCKED
       
       // Locked follow params (NEW)
       float lockDistance{6.0f};      // 6m behind head
       float lockHeight{1.8f};        // Eye level offset
       float lockSmoothing{0.15f};    // Lerp factor
       
       // ... existing orbit params ...
   };
   ```

**Reference**: `native_engine/include/engine_types.h` (existing CameraRig struct)

---

### File 2: `native_engine/src/camera_system.cpp` [MODIFY]

**Current State**: Orbit logic exists, locked mode missing.

**Changes Required**:

#### A. Mode Toggle Input (Main Loop Integration)
```cpp
void CameraSystem::Update(float dt, CameraRig& rig, Camera3D& cam,
                         const VehicleInstance& player,
                         const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                         size_t buildingCount,
                         bool isGameplay) {
    
    // ┌─ NEW: Toggle camera mode with 'C' key
    if (isGameplay && IsKeyPressed(KEY_C)) {
        rig.mode = (rig.mode == CameraMode::ThirdPersonLocked)
                   ? CameraMode::ThirdPersonOrbit
                   : CameraMode::ThirdPersonLocked;
    }
    // └─
    
    // Mode-specific logic below...
}
```

#### B. ThirdPersonLocked Implementation
```cpp
if (rig.mode == CameraMode::ThirdPersonLocked) {
    // 1. Target position: 6m behind player heading
    float heading = player.rotationY;
    float targetCamX = player.posX - std::sin(heading) * rig.lockDistance;
    float targetCamY = player.posY + rig.lockHeight;
    float targetCamZ = player.posZ - std::cos(heading) * rig.lockDistance;
    
    // 2. Look-at point: chest level (1.1m above vehicle center)
    float chestX = player.posX;
    float chestY = player.posY + 1.1f;
    float chestZ = player.posZ;
    
    // 3. Raycast occlusion check (prevent clipping through walls)
    float hitDist = RaycastOcclusionDistance(chestX, chestY, chestZ,
                                             targetCamX, targetCamY, targetCamZ,
                                             rig.lockDistance, buildings, buildingCount);
    
    if (hitDist < rig.lockDistance) {
        // Pull camera closer if it hits a wall
        float scale = std::max(1.8f, hitDist - 0.4f) / rig.lockDistance;
        targetCamX = chestX + (targetCamX - chestX) * scale;
        targetCamY = chestY + (targetCamY - chestY) * scale;
        targetCamZ = chestZ + (targetCamZ - chestZ) * scale;
    }
    
    // 4. Smooth interpolation (framerate-independent exponential lerp)
    float lerp = 1.0f - std::exp(-dt / rig.lockSmoothing);
    rig.smoothPosX += (targetCamX - rig.smoothPosX) * lerp;
    rig.smoothPosY += (targetCamY - rig.smoothPosY) * lerp;
    rig.smoothPosZ += (targetCamZ - rig.smoothPosZ) * lerp;
    
    rig.smoothTargetX += (chestX - rig.smoothTargetX) * lerp;
    rig.smoothTargetY += (chestY - rig.smoothTargetY) * lerp;
    rig.smoothTargetZ += (chestZ - rig.smoothTargetZ) * lerp;
    
    // 5. Update camera
    cam.position = Vector3{rig.smoothPosX, rig.smoothPosY, rig.smoothPosZ};
    cam.target   = Vector3{rig.smoothTargetX, rig.smoothTargetY, rig.smoothTargetZ};
    
} else if (rig.mode == CameraMode::ThirdPersonOrbit) {
    // EXISTING: Free orbit logic (mouse look + V distance toggle)
    // ... keep current implementation ...
}
```

#### C. Helper Function: Raycast Occlusion
```cpp
static float RaycastOcclusionDistance(float fromX, float fromY, float fromZ,
                                      float toX, float toY, float toZ,
                                      float maxDist,
                                      const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                                      size_t buildingCount) {
    // Simple raycast: check if any building blocks the camera path
    float dirX = toX - fromX, dirY = toY - fromY, dirZ = toZ - fromZ;
    float len = std::sqrt(dirX*dirX + dirY*dirY + dirZ*dirZ);
    if (len < 0.001f) return maxDist;
    
    dirX /= len; dirY /= len; dirZ /= len;
    
    float minDist = maxDist;
    for (size_t i = 0; i < buildingCount; ++i) {
        const auto& b = buildings[i];
        if (!b.active) continue;
        
        // Simple sphere-ray test (building center + radius)
        float dx = b.centerX - fromX;
        float dy = b.centerY - fromY;
        float dz = b.centerZ - fromZ;
        
        float t = dx*dirX + dy*dirY + dz*dirZ;
        t = std::max(0.0f, std::min(len, t));
        
        float closest_x = fromX + dirX * t;
        float closest_y = fromY + dirY * t;
        float closest_z = fromZ + dirZ * t;
        
        float distToBuild = std::sqrt((b.centerX - closest_x)*(b.centerX - closest_x) +
                                      (b.centerY - closest_y)*(b.centerY - closest_y) +
                                      (b.centerZ - closest_z)*(b.centerZ - closest_z));
        
        if (distToBuild < (b.halfWidth + 0.5f)) {
            minDist = std::min(minDist, t);
        }
    }
    return minDist;
}
```

**Reference**: `native_engine/src/camera_system.cpp` (Update() implementation)

---

### File 3: `native_engine/include/ui_system.h` [MODIFY]

**Current State**: Function declarations exist, but add PauseMenu.

**Changes Required**:
```cpp
private:
    // ... existing ...
    static void DrawPauseMenu(GameEngineState& state);  // ← NEW
```

---

### File 4: `native_engine/src/ui_system.cpp` [MAJOR REFACTOR]

**Current State**: All UI screens render simultaneously (cluttered).

**Changes Required**:

#### A. Strict State Machine in DrawUI()
```cpp
void UISystem::DrawUI(GameEngineState& state,
                      const std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                      const std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                      const std::array<MissionRecord, MAX_MISSIONS>& missions,
                      const std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                      const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                      size_t buildingCount) {
    
    // ┌─ NEW: Strict switch statement (ONE screen per state)
    switch (state.uiState) {
        case GameUIState::TitleScreen:
            DrawTitleScreen(state);
            break;
            
        case GameUIState::Gameplay:
            DrawGameplayHUD(state, vehicles, buildings, buildingCount);
            break;
            
        case GameUIState::PauseMenu:
            DrawPauseMenu(state);  // ← NEW
            break;
            
        case GameUIState::AudioVideoSettings:
            DrawSettingsScreen(state);
            break;
            
        case GameUIState::ControlRemap:
            DrawControlRemapScreen(state);
            break;
            
        case GameUIState::GameOver:
            DrawGameOverScreen(state);
            break;
            
        case GameUIState::Victory:
            DrawVictoryScreen(state);
            break;
            
        default:
            break;  // Fallthrough: NEVER draw anything on unknown state
    }
    // └─
}
```

#### B. New: DrawPauseMenu() Implementation
```cpp
static void DrawPauseMenu(GameEngineState& state) {
    int screenWidth = GetScreenWidth();
    int screenHeight = GetScreenHeight();
    
    // 1. Translucent dark vignette overlay
    Color vignette = Color{10, 10, 20, 210};  // 82% opacity
    DrawRectangle(0, 0, screenWidth, screenHeight, vignette);
    
    // 2. "PAUSED" header (retro bold font)
    const char* headerText = "PAUSED";
    int headerSize = 80;
    int headerWidth = MeasureText(headerText, headerSize);
    DrawText(headerText, screenWidth/2 - headerWidth/2, screenHeight/4, headerSize, 
             Color{0, 229, 255, 255});  // Neon cyan
    
    // 3. Button positions (centered vertical column)
    int buttonY = screenHeight / 2;
    int buttonSpacing = 60;
    int buttonWidth = 200;
    int buttonHeight = 40;
    int buttonX = screenWidth / 2 - buttonWidth / 2;
    
    // Helper: Draw button with hover detection
    auto drawButton = [&](const char* label, int yPos, bool& clicked) -> bool {
        Vector2 mouse = GetMousePosition();
        Rectangle btnRect = {(float)buttonX, (float)yPos, (float)buttonWidth, (float)buttonHeight};
        bool hovered = CheckCollisionPointRec(mouse, btnRect);
        
        Color btnColor = hovered ? Color{0, 229, 255, 255} : Color{100, 100, 150, 255};
        DrawRectangleRec(btnRect, btnColor);
        DrawRectangleLinesEx(btnRect, 2.0f, Color{255, 255, 255, 200});
        
        int textWidth = MeasureText(label, 20);
        DrawText(label, buttonX + (buttonWidth - textWidth)/2, yPos + 10, 20, 
                 Color{255, 255, 255, 255});
        
        return hovered && IsMouseButtonPressed(MOUSE_BUTTON_LEFT);
    };
    
    // 4. Draw buttons with click detection
    if (drawButton("RESUME", buttonY, state.uiState)) {
        state.uiState = GameUIState::Gameplay;
        return;
    }
    buttonY += buttonSpacing;
    
    if (drawButton("SETTINGS", buttonY, state.uiState)) {
        state.uiState = GameUIState::AudioVideoSettings;
        return;
    }
    buttonY += buttonSpacing;
    
    if (drawButton("SAVE GAME", buttonY, state.uiState)) {
        // Trigger save
        // (SaveSystem call will be wired in main.cpp)
        state.calloutTimer = 2.0f;
        std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "GAME SAVED");
        return;
    }
    buttonY += buttonSpacing;
    
    if (drawButton("QUIT TO TITLE", buttonY, state.uiState)) {
        state.uiState = GameUIState::TitleScreen;
        return;
    }
}
```

#### C. Update native_engine/src/main.cpp Game Loop
```cpp
// In UpdateDrawFrame() in native_engine/src/main.cpp:

// Pause menu toggle (ESC key)
if (g_state.uiState == GameUIState::Gameplay && IsKeyPressed(KEY_ESCAPE)) {
    g_state.uiState = GameUIState::PauseMenu;
    EnableCursor();  // Unlock pointer for UI interaction
} else if (g_state.uiState == GameUIState::PauseMenu && IsKeyPressed(KEY_ESCAPE)) {
    g_state.uiState = GameUIState::Gameplay;
    DisableCursor();  // Re-lock pointer for gameplay
}

// 3D render (draw even during pause so overlay looks crisp)
if (g_state.uiState == GameUIState::Gameplay || g_state.uiState == GameUIState::PauseMenu) {
    BeginMode3D(g_camera);
    // ... render all 3D geometry ...
    EndMode3D();
}

// UI render (only for current state)
UISystem::DrawUI(g_state, g_commodities, g_weapons, g_missions, g_vehicles, g_buildings, g_buildingCount);
```

**Reference**: `native_engine/src/ui_system.cpp`

---

## ✅ VERIFICATION CHECKLIST

### Compile Test
- [ ] Compile natively: `clang++ -std=c++20 -Wall -Wextra src/*.cpp -o game`
- [ ] No warnings or errors
- [ ] Link successfully with Raylib

### Functional Tests
1. **Title Screen Isolation**
   - Launch game
   - Verify Title Screen is clean (no HUD, no minimap, no cash counter)
   - No overlapping UI elements

2. **Locked Camera Default**
   - Click "New Game"
   - Verify camera is locked 6m behind vehicle
   - Drive forward, strafe with A/D
   - Camera smoothly follows rotation (no jank)

3. **Camera Mode Toggle ('C')**
   - Press 'C' → camera switches to free-orbit mode
   - Mouse look rotates camera 360°
   - Press 'C' again → smoothly snaps back to locked follow
   - No stuttering on toggle

4. **Building Occlusion**
   - Drive toward a building
   - Camera pulls forward if it would clip through walls
   - Camera never penetrates building geometry

5. **Pause Menu Flow ('ESC')**
   - During gameplay, press 'ESC'
   - Pause menu appears with [RESUME] [SETTINGS] [SAVE] [QUIT]
   - Cursor unlocks for UI interaction
   - Click [RESUME] → gameplay resumes, cursor re-locks
   - Click [SETTINGS] → settings screen opens (no HUD visible)
   - Click [SAVE GAME] → confirmation appears
   - Click [QUIT TO TITLE] → returns to title screen

6. **Performance**
   - Maintain 60+ FPS in locked camera mode
   - No memory leaks (all stack-based)

---

## 📦 DELIVERABLES

**Files to submit**:
1. `native_engine/include/camera_system.h` (updated)
2. `native_engine/src/camera_system.cpp` (updated)
3. `native_engine/include/ui_system.h` (updated)
4. `native_engine/src/ui_system.cpp` (updated)
5. `native_engine/include/engine_types.h` (updated: CameraMode, GameUIState, CameraRig)

**Commit message**:
```
feat: Camera + UI refactor

- Implement ThirdPersonLocked camera mode (default)
- Add 'C' key toggle between locked/free-orbit
- Add raycast occlusion check for wall clip prevention
- Refactor UI to strict state machine (no fallthrough)
- Add PauseMenu state with Resume/Settings/Save/Quit
- Fix ESC key to toggle Gameplay ↔ PauseMenu
- All changes zero-heap, stack-based
```

---

## 🚨 CRITICAL NOTES

- **Default Mode**: ThirdPersonLocked (NOT orbit)
- **Pointer Lock**: Auto-lock in Gameplay, unlock in PauseMenu
- **No Heap Allocation**: Use only stack arrays and primitives
- **Lerp Formula**: Use exponential `1.0f - std::exp(-dt / lockSmoothing)`, NOT linear
- **Button Clicks**: Must work with mouse when paused
- **3D Render During Pause**: Yes, so overlay looks crisp

---

## ⏰ TIMELINE

- Camera locked mode + raycast occlusion
- UI state machine refactor + pause menu
- Testing + bug fixes
- Polish, documentation, final verification

