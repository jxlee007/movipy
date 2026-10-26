#include "../include/ui_system.h"
#include "../include/save_system.h"
#include "../include/economy_system.h"
#include "../include/mission_system.h"
#include <cstdio>
#include <cmath>
#include <cstring>
#include <cstdlib>

#if defined(__EMSCRIPTEN__)
#include <emscripten.h>

EM_JS(void, JS_ToggleSmartphone, (int open), {
    if (window.ArgonSmartphone && typeof window.ArgonSmartphone.setOpen === 'function') {
        window.ArgonSmartphone.setOpen(!!open);
    }
});

EM_JS(void, JS_SyncSmartphoneState, (const char* jsonStr), {
    if (window.ArgonSmartphone && typeof window.ArgonSmartphone.syncState === 'function') {
        window.ArgonSmartphone.syncState(UTF8ToString(jsonStr));
    }
});
#else
static inline void JS_ToggleSmartphone(int open) { (void)open; }
static inline void JS_SyncSmartphoneState(const char* jsonStr) { (void)jsonStr; }
#endif

namespace RetroEngine {

static GameUIState s_lastSettingsCaller = GameUIState::TitleScreen;
static GameEngineState* s_pEngineState = nullptr;
static std::array<CommodityRecord, COMMODITY_COUNT>* s_pCommodities = nullptr;
static std::array<MissionRecord, MAX_MISSIONS>* s_pMissions = nullptr;

SmartphoneUIState UISystem::s_smartphoneState{};

void UISystem::Init() {
    // Zero dynamic allocations
    InitSmartphone();
}

void UISystem::DrawUI(GameEngineState& state,
                      const std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                      const std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                      const std::array<MissionRecord, MAX_MISSIONS>& missions,
                      const std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                      const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                      size_t buildingCount) {
    s_pEngineState = &state;
    s_pCommodities = const_cast<std::array<CommodityRecord, COMMODITY_COUNT>*>(&commodities);
    s_pMissions = const_cast<std::array<MissionRecord, MAX_MISSIONS>*>(&missions);

    switch (state.uiState) {
        case GameUIState::TitleScreen:
            DrawTitleScreen(state);
            break;
        case GameUIState::Gameplay:
            DrawGameplayHUD(state, vehicles, buildings, buildingCount);
            break;
        case GameUIState::Smartphone:
            // Render gameplay HUD with dark cinematic scrim behind HTML smartphone
            DrawGameplayHUD(state, vehicles, buildings, buildingCount);
            DrawRectangle(0, 0, GetScreenWidth(), GetScreenHeight(), Color{5, 8, 15, 140});
            break;
        case GameUIState::PauseMenu:
            DrawPauseMenu(state, commodities, weapons, missions);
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
            // Strict branching: never draw gameplay HUD or title on unspecified states
            break;
    }
}

void UISystem::DrawTitleScreen(GameEngineState& state) {
    int screenW = GetScreenWidth();
    int screenH = GetScreenHeight();

    // Dark Synthwave Vignette Background
    DrawRectangleGradientV(0, 0, screenW, screenH, Color{25, 12, 40, 255}, Color{10, 8, 20, 255});

    // 1980s Retro Title Logo
    const char* title = "GRAND THEFT ARGON";
    const char* subtitle = "VICE CITY STORIES - 2KM OPEN-WORLD POC";
    int titleW = MeasureText(title, 48);
    int subW = MeasureText(subtitle, 18);

    // Neon drop shadow
    DrawText(title, screenW / 2 - titleW / 2 + 3, screenH / 4 + 3, 48, Color{255, 42, 133, 200});
    DrawText(title, screenW / 2 - titleW / 2, screenH / 4, 48, Color{0, 229, 255, 255});
    DrawText(subtitle, screenW / 2 - subW / 2, screenH / 4 + 55, 18, Color{255, 204, 0, 240});

    // Menu Buttons
    int btnW = 280;
    int btnH = 46;
    int btnX = screenW / 2 - btnW / 2;
    int startY = screenH / 2 - 20;

    Vector2 mouse = GetMousePosition();

    // 1. NEW GAME
    Rectangle rectNew{static_cast<float>(btnX), static_cast<float>(startY), static_cast<float>(btnW), static_cast<float>(btnH)};
    bool hoverNew = CheckCollisionPointRec(mouse, rectNew);
    DrawRectangleRec(rectNew, hoverNew ? Color{255, 42, 133, 220} : Color{40, 25, 60, 200});
    DrawRectangleLinesEx(rectNew, 2, hoverNew ? Color{255, 255, 255, 255} : Color{0, 229, 255, 200});
    DrawText("NEW GAME", btnX + 75, startY + 12, 22, Color{255, 255, 255, 255});
    if (hoverNew && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
        state.uiState = GameUIState::Gameplay;
    }

    // 2. LOAD GAME (With save status)
    bool hasSave = SaveSystem::HasSaveFile();
    Rectangle rectLoad{static_cast<float>(btnX), static_cast<float>(startY + 60), static_cast<float>(btnW), static_cast<float>(btnH)};
    bool hoverLoad = CheckCollisionPointRec(mouse, rectLoad) && hasSave;
    DrawRectangleRec(rectLoad, hoverLoad ? Color{255, 42, 133, 220} : Color{40, 25, 60, 200});
    DrawRectangleLinesEx(rectLoad, 2, hoverLoad ? Color{255, 255, 255, 255} : Color{0, 229, 255, hasSave ? (unsigned char)200 : (unsigned char)70});
    DrawText(hasSave ? "LOAD GAME" : "NO SAVE FOUND", btnX + (hasSave ? 72 : 55), startY + 72, 20, hasSave ? Color{255, 255, 255, 255} : Color{120, 120, 140, 255});
    if (hoverLoad && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
        state.pendingLoadGame = true;
        state.uiState = GameUIState::Gameplay;
    }

    // 3. SETTINGS
    Rectangle rectSet{static_cast<float>(btnX), static_cast<float>(startY + 120), static_cast<float>(btnW), static_cast<float>(btnH)};
    bool hoverSet = CheckCollisionPointRec(mouse, rectSet);
    DrawRectangleRec(rectSet, hoverSet ? Color{255, 42, 133, 220} : Color{40, 25, 60, 200});
    DrawRectangleLinesEx(rectSet, 2, hoverSet ? Color{255, 255, 255, 255} : Color{0, 229, 255, 200});
    DrawText("SETTINGS", btnX + 85, startY + 132, 22, Color{255, 255, 255, 255});
    if (hoverSet && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
        s_lastSettingsCaller = GameUIState::TitleScreen;
        state.uiState = GameUIState::AudioVideoSettings;
    }

    // Footer info
    DrawText("C++20 Native Engine | Raylib 5.0 | WebAssembly 64MB Arena", screenW / 2 - 240, screenH - 40, 16, Color{150, 150, 170, 200});
}

void UISystem::DrawPauseMenu(GameEngineState& state,
                             const std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                             const std::array<WeaponRecord, WEAPON_COUNT>& weapons,
                             const std::array<MissionRecord, MAX_MISSIONS>& missions) {
    int screenW = GetScreenWidth();
    int screenH = GetScreenHeight();

    // Dark translucent backdrop over the frozen 3D scene
    DrawRectangle(0, 0, screenW, screenH, Color{10, 10, 20, 215});

    const char* title = "GAME PAUSED";
    int titleW = MeasureText(title, 42);
    DrawText(title, screenW / 2 - titleW / 2 + 2, screenH / 4 + 2, 42, Color{255, 42, 133, 200});
    DrawText(title, screenW / 2 - titleW / 2, screenH / 4, 42, Color{0, 229, 255, 255});

    int btnW = 260;
    int btnH = 44;
    int btnX = screenW / 2 - btnW / 2;
    int startY = screenH / 2 - 40;
    Vector2 mouse = GetMousePosition();

    // 1. RESUME
    Rectangle rectResume{static_cast<float>(btnX), static_cast<float>(startY), static_cast<float>(btnW), static_cast<float>(btnH)};
    bool hoverResume = CheckCollisionPointRec(mouse, rectResume);
    DrawRectangleRec(rectResume, hoverResume ? Color{255, 42, 133, 220} : Color{40, 25, 60, 200});
    DrawRectangleLinesEx(rectResume, 2, hoverResume ? Color{255, 255, 255, 255} : Color{0, 229, 255, 200});
    DrawText("RESUME", btnX + 85, startY + 12, 20, Color{255, 255, 255, 255});
    if (hoverResume && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
        state.uiState = GameUIState::Gameplay;
    }

    // 2. SETTINGS
    Rectangle rectSet{static_cast<float>(btnX), static_cast<float>(startY + 55), static_cast<float>(btnW), static_cast<float>(btnH)};
    bool hoverSet = CheckCollisionPointRec(mouse, rectSet);
    DrawRectangleRec(rectSet, hoverSet ? Color{255, 42, 133, 220} : Color{40, 25, 60, 200});
    DrawRectangleLinesEx(rectSet, 2, hoverSet ? Color{255, 255, 255, 255} : Color{0, 229, 255, 200});
    DrawText("SETTINGS", btnX + 80, startY + 67, 20, Color{255, 255, 255, 255});
    if (hoverSet && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
        s_lastSettingsCaller = GameUIState::PauseMenu;
        state.uiState = GameUIState::AudioVideoSettings;
    }

    // 3. SAVE GAME
    Rectangle rectSave{static_cast<float>(btnX), static_cast<float>(startY + 110), static_cast<float>(btnW), static_cast<float>(btnH)};
    bool hoverSave = CheckCollisionPointRec(mouse, rectSave);
    DrawRectangleRec(rectSave, hoverSave ? Color{255, 42, 133, 220} : Color{40, 25, 60, 200});
    DrawRectangleLinesEx(rectSave, 2, hoverSave ? Color{255, 255, 255, 255} : Color{0, 229, 255, 200});
    DrawText("SAVE GAME", btnX + 72, startY + 122, 20, Color{255, 255, 255, 255});
    if (hoverSave && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
        bool ok = SaveSystem::SaveGame(state, commodities, weapons, missions);
        if (ok) {
            std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "GAME SAVED");
            std::snprintf(state.calloutSub, sizeof(state.calloutSub), "SYNCED TO STORAGE");
            state.calloutTimer = 2.5f;
            state.calloutColorR = 0; state.calloutColorG = 255; state.calloutColorB = 150;
        } else {
            std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "SAVE FAILED");
            std::snprintf(state.calloutSub, sizeof(state.calloutSub), "ERROR");
            state.calloutTimer = 2.5f;
            state.calloutColorR = 255; state.calloutColorG = 0; state.calloutColorB = 0;
        }
    }

    // 4. QUIT TO TITLE
    Rectangle rectQuit{static_cast<float>(btnX), static_cast<float>(startY + 165), static_cast<float>(btnW), static_cast<float>(btnH)};
    bool hoverQuit = CheckCollisionPointRec(mouse, rectQuit);
    DrawRectangleRec(rectQuit, hoverQuit ? Color{255, 42, 133, 220} : Color{40, 25, 60, 200});
    DrawRectangleLinesEx(rectQuit, 2, hoverQuit ? Color{255, 255, 255, 255} : Color{0, 229, 255, 200});
    DrawText("QUIT TO TITLE", btnX + 60, startY + 177, 20, Color{255, 255, 255, 255});
    if (hoverQuit && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
        state.uiState = GameUIState::TitleScreen;
    }
}

void UISystem::DrawSettingsScreen(GameEngineState& state) {
    int screenW = GetScreenWidth();
    int screenH = GetScreenHeight();

    DrawRectangle(0, 0, screenW, screenH, Color{15, 12, 25, 245});
    DrawText("SETTINGS", screenW / 2 - 80, 80, 36, Color{0, 229, 255, 255});

    int startY = 160;
    Vector2 mouse = GetMousePosition();

    // 1. Radio Station Selector
    const char* stations[] = {"WAVE 103 (Synthwave)", "FLASH FM (Pop Hits)", "EMOTION 98.3 (Power Ballads)", "V-ROCK (Heavy Metal)"};
    DrawText("RADIO STATION:", screenW / 2 - 200, startY, 20, Color{255, 255, 255, 255});
    Rectangle rectRadio{static_cast<float>(screenW / 2 - 200), static_cast<float>(startY + 30), 400.0f, 40.0f};
    bool hoverRadio = CheckCollisionPointRec(mouse, rectRadio);
    DrawRectangleRec(rectRadio, hoverRadio ? Color{255, 42, 133, 200} : Color{45, 30, 60, 200});
    DrawRectangleLinesEx(rectRadio, 2, Color{0, 229, 255, 255});
    DrawText(stations[state.currentRadioStation % 4], screenW / 2 - 180, startY + 40, 18, Color{255, 255, 255, 255});
    if (hoverRadio && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
        state.currentRadioStation = (state.currentRadioStation + 1) % 4;
    }

    // 2. Cel-Shading Comic Outline Toggle
    startY += 100;
    DrawText("CEL-SHADED INK OUTLINE:", screenW / 2 - 200, startY, 20, Color{255, 255, 255, 255});
    Rectangle rectCel{static_cast<float>(screenW / 2 + 100), static_cast<float>(startY - 5), 100.0f, 34.0f};
    bool hoverCel = CheckCollisionPointRec(mouse, rectCel);
    DrawRectangleRec(rectCel, state.celShadingEnabled ? Color{0, 229, 255, 220} : Color{60, 60, 70, 200});
    DrawRectangleLinesEx(rectCel, 2, Color{255, 255, 255, 255});
    DrawText(state.celShadingEnabled ? "ON" : "OFF", screenW / 2 + 135, startY + 2, 18, Color{10, 10, 20, 255});
    if (hoverCel && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
        state.celShadingEnabled = !state.celShadingEnabled;
    }

    // Back Button (returns to whichever screen opened settings)
    Rectangle rectBack{static_cast<float>(screenW / 2 - 100), static_cast<float>(screenH - 120), 200.0f, 45.0f};
    bool hoverBack = CheckCollisionPointRec(mouse, rectBack);
    DrawRectangleRec(rectBack, hoverBack ? Color{255, 42, 133, 220} : Color{40, 30, 60, 200});
    DrawRectangleLinesEx(rectBack, 2, Color{0, 229, 255, 255});
    DrawText("BACK", screenW / 2 - 30, screenH - 108, 22, Color{255, 255, 255, 255});
    if (hoverBack && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
        state.uiState = s_lastSettingsCaller;
    }
}

void UISystem::DrawControlRemapScreen(GameEngineState& state) {
    // Quick controller layout overview
    int screenW = GetScreenWidth();
    int screenH = GetScreenHeight();
    DrawRectangle(0, 0, screenW, screenH, Color{15, 12, 25, 245});
    DrawText("CONTROLS", screenW / 2 - 80, 80, 36, Color{0, 229, 255, 255});

    DrawText("W / UP ARROW: Accelerate", screenW / 2 - 180, 160, 20, Color{255, 255, 255, 255});
    DrawText("S / DOWN ARROW: Brake / Reverse", screenW / 2 - 180, 195, 20, Color{255, 255, 255, 255});
    DrawText("A / D: Steer Left / Right", screenW / 2 - 180, 230, 20, Color{255, 255, 255, 255});
    DrawText("SPACEBAR: Handbrake Power-Slide", screenW / 2 - 180, 265, 20, Color{255, 255, 255, 255});
    DrawText("C: Toggle Camera (Locked Follow <-> Free Orbit)", screenW / 2 - 180, 300, 20, Color{0, 229, 255, 255});
    DrawText("V: Cycle Orbit Distance (6m / 14m / 24m)", screenW / 2 - 180, 335, 20, Color{0, 229, 255, 255});
    DrawText("E: Accept Mission", screenW / 2 - 180, 370, 20, Color{255, 255, 255, 255});
    DrawText("ESC: Pause Game / Menu", screenW / 2 - 180, 405, 20, Color{255, 204, 0, 255});

    // Back Button
    Rectangle rectBack{static_cast<float>(screenW / 2 - 100), static_cast<float>(screenH - 100), 200.0f, 45.0f};
    bool hoverBack = CheckCollisionPointRec(GetMousePosition(), rectBack);
    DrawRectangleRec(rectBack, hoverBack ? Color{255, 42, 133, 220} : Color{40, 30, 60, 200});
    DrawRectangleLinesEx(rectBack, 2, Color{0, 229, 255, 255});
    DrawText("BACK", screenW / 2 - 30, screenH - 88, 22, Color{255, 255, 255, 255});
    if ((hoverBack && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) || IsKeyPressed(KEY_ESCAPE)) {
        state.uiState = s_lastSettingsCaller;
    }
}

void UISystem::DrawGameOverScreen(GameEngineState& state) {
    int screenW = GetScreenWidth();
    int screenH = GetScreenHeight();

    DrawRectangle(0, 0, screenW, screenH, Color{120, 10, 25, 180}); // Crimson vignette

    const char* text = "WASTED";
    int textW = MeasureText(text, 64);
    DrawText(text, screenW / 2 - textW / 2 + 4, screenH / 3 + 4, 64, Color{0, 0, 0, 255});
    DrawText(text, screenW / 2 - textW / 2, screenH / 3, 64, Color{255, 42, 60, 255});

    Rectangle rectRespawn{static_cast<float>(screenW / 2 - 110), static_cast<float>(screenH / 2 + 40), 220.0f, 46.0f};
    bool hover = CheckCollisionPointRec(GetMousePosition(), rectRespawn);
    DrawRectangleRec(rectRespawn, hover ? Color{255, 255, 255, 255} : Color{20, 20, 20, 220});
    DrawRectangleLinesEx(rectRespawn, 2, Color{255, 42, 60, 255});
    DrawText("RESPAWN", screenW / 2 - 55, screenH / 2 + 52, 22, hover ? Color{20, 20, 20, 255} : Color{255, 255, 255, 255});

    if (hover && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
        state.playerHealth = 100;
        state.wantedStars = 0;
        state.uiState = GameUIState::Gameplay;
    }
}

void UISystem::DrawVictoryScreen(GameEngineState& state) {
    int screenW = GetScreenWidth();
    int screenH = GetScreenHeight();

    DrawRectangle(0, 0, screenW, screenH, Color{10, 45, 60, 180}); // Teal vignette

    const char* text = "MISSION PASSED!";
    int textW = MeasureText(text, 54);
    DrawText(text, screenW / 2 - textW / 2, screenH / 3, 54, Color{255, 204, 0, 255});
    DrawText("+$5,000", screenW / 2 - 60, screenH / 3 + 70, 36, Color{0, 255, 150, 255});

    Rectangle rectCont{static_cast<float>(screenW / 2 - 110), static_cast<float>(screenH / 2 + 60), 220.0f, 46.0f};
    bool hover = CheckCollisionPointRec(GetMousePosition(), rectCont);
    DrawRectangleRec(rectCont, hover ? Color{255, 255, 255, 255} : Color{20, 20, 20, 220});
    DrawRectangleLinesEx(rectCont, 2, Color{0, 229, 255, 255});
    DrawText("CONTINUE", screenW / 2 - 60, screenH / 2 + 72, 22, hover ? Color{20, 20, 20, 255} : Color{255, 255, 255, 255});

    if (hover && IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
        state.uiState = GameUIState::Gameplay;
    }
}

void UISystem::DrawGameplayHUD(const GameEngineState& state,
                               const std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                               const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                               size_t buildingCount) {
    int screenW = GetScreenWidth();

    // 1. TOP-RIGHT CLUSTER: CASH COUNTER & WANTED STARS
    char cashBuf[32];
    std::snprintf(cashBuf, sizeof(cashBuf), "$%d", state.playerCash);
    int cashW = MeasureText(cashBuf, 32);
    DrawText(cashBuf, screenW - cashW - 25 + 2, 22, 32, Color{10, 10, 10, 220});
    DrawText(cashBuf, screenW - cashW - 25, 20, 32, Color{255, 204, 0, 255}); // Gold

    // 5 Wanted Stars
    for (int star = 0; star < 5; ++star) {
        int starX = screenW - 190 + star * 34;
        int starY = 62;
        bool active = (star < state.wantedStars);
        Color starColor = active ? Color{255, 204, 0, 255} : Color{70, 70, 85, 140};
        DrawPoly(Vector2{static_cast<float>(starX), static_cast<float>(starY)}, 5, 12.0f, 0.0f, starColor);
        DrawPolyLines(Vector2{static_cast<float>(starX), static_cast<float>(starY)}, 5, 13.0f, 0.0f, Color{10, 10, 15, 255});
    }

    // 2. TOP-LEFT ARCADE CALLOUT FEED
    if (state.calloutTimer > 0.0f) {
        Color c{state.calloutColorR, state.calloutColorG, state.calloutColorB, 255};
        DrawText(state.calloutHeader, 28, 26, 26, c);
        DrawText(state.calloutSub, 28, 56, 16, Color{255, 255, 255, 200});
    }

    // 3. BOTTOM-LEFT CIRCULAR RADAR MINIMAP (168px diameter, 84px radius)
    DrawRadarMinimap(state, vehicles, 110.0f, static_cast<float>(GetScreenHeight() - 110), 84.0f);
}

void UISystem::DrawRadarMinimap(const GameEngineState& state,
                                const std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                                float mapCenterX, float mapCenterY, float radius) {
    // Charcoal minimap backing disc
    DrawCircle(static_cast<int>(mapCenterX), static_cast<int>(mapCenterY), radius, Color{30, 32, 40, 235});

    // Health Left Arc (Green) & Armor Right Arc (Cyan)
    DrawRing(Vector2{mapCenterX, mapCenterY}, radius - 4.0f, radius, 180.0f, 360.0f, 32, Color{0, 255, 120, 220});
    DrawRing(Vector2{mapCenterX, mapCenterY}, radius - 4.0f, radius, 0.0f, 180.0f, 32, Color{0, 229, 255, 220});

    // Outer Comic Rim
    DrawCircleLines(static_cast<int>(mapCenterX), static_cast<int>(mapCenterY), radius, Color{10, 10, 15, 255});

    float scale = 0.28f; // Radar scale (meters to pixels)
    float px = vehicles[0].posX;
    float pz = vehicles[0].posZ;
    float pRot = vehicles[0].rotationY;

    // Draw Nearby Vehicles on Minimap
    for (size_t i = 1; i < MAX_VEHICLES; ++i) {
        if (!vehicles[i].active) continue;
        float rx = (vehicles[i].posX - px) * scale;
        float rz = (vehicles[i].posZ - pz) * scale;

        // Rotate relative to player heading
        float cosR = std::cos(-pRot);
        float sinR = std::sin(-pRot);
        float mapX = mapCenterX + (rx * cosR - rz * sinR);
        float mapY = mapCenterY + (rx * sinR + rz * cosR);

        if (std::hypot(mapX - mapCenterX, mapY - mapCenterY) < radius - 8.0f) {
            Color blipColor = vehicles[i].isPolice ? Color{255, 40, 60, 255} : Color{255, 255, 255, 200};
            DrawCircle(static_cast<int>(mapX), static_cast<int>(mapY), 3.5f, blipColor);
        }
    }

    // Player Direction Arrow at Center
    Vector2 v1{mapCenterX, mapCenterY - 7.0f};
    Vector2 v2{mapCenterX - 5.0f, mapCenterY + 6.0f};
    Vector2 v3{mapCenterX + 5.0f, mapCenterY + 6.0f};
    DrawTriangle(v1, v2, v3, Color{0, 229, 255, 255});
    DrawTriangleLines(v1, v2, v3, Color{10, 10, 15, 255});
}

// ============================================================================
// RETRO SMARTPHONE INTERFACE (ARGON CYBERCELL 2001) BRIDGE IMPLEMENTATION
// ============================================================================

static int ExtractIntParam(const char* json, const char* key, int defaultVal = 0) {
    if (!json || !key) return defaultVal;
    const char* p = std::strstr(json, key);
    if (!p) return defaultVal;
    p += std::strlen(key);
    while (*p == ' ' || *p == ':' || *p == '"') ++p;
    return std::atoi(p);
}

static float ExtractFloatParam(const char* json, const char* key, float defaultVal = 0.0f) {
    if (!json || !key) return defaultVal;
    const char* p = std::strstr(json, key);
    if (!p) return defaultVal;
    p += std::strlen(key);
    while (*p == ' ' || *p == ':' || *p == '"') ++p;
    return static_cast<float>(std::atof(p));
}

static int ResolveCommodityIndex(const char* json) {
    if (!json) return -1;
    if (std::strstr(json, "miami_snow") || std::strstr(json, "snow")) return 0;
    if (std::strstr(json, "starfish_dust") || std::strstr(json, "dust")) return 1;
    if (std::strstr(json, "voodoo_herb") || std::strstr(json, "herb")) return 2;
    if (std::strstr(json, "synth_tabs") || std::strstr(json, "synth")) return 3;
    if (std::strstr(json, "cohiba_crates") || std::strstr(json, "cohiba")) return 4;
    if (std::strstr(json, "gold_bullion") || std::strstr(json, "gold")) return 5;
    return -1;
}

void UISystem::InitSmartphone() {
    s_smartphoneState.isOpen = false;
    s_smartphoneState.activeScreen = 0;
    s_smartphoneState.notificationsOpen = false;
    s_smartphoneState.unreadNotifications = 3;
    s_smartphoneState.isDirty = true;
    s_smartphoneState.lastSyncedCash = 0;
    s_smartphoneState.lastSyncedHeat = 0;
}

void UISystem::ToggleSmartphone(GameEngineState& state) {
    if (state.uiState == GameUIState::Smartphone) {
        s_smartphoneState.isOpen = true;
        JS_ToggleSmartphone(1);
        if (s_pCommodities && s_pMissions) {
            SyncSmartphoneState(state, *s_pCommodities, *s_pMissions, true);
        }
    } else {
        s_smartphoneState.isOpen = false;
        JS_ToggleSmartphone(0);
    }
}

void UISystem::SyncSmartphoneState(const GameEngineState& state,
                                   const std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                                   const std::array<MissionRecord, MAX_MISSIONS>& missions,
                                   bool forceSync) {
    bool dirty = forceSync || s_smartphoneState.isDirty ||
                 (state.playerCash != s_smartphoneState.lastSyncedCash) ||
                 (state.wantedStars != s_smartphoneState.lastSyncedHeat);

    if (!dirty) return;

    int briefcaseUsed = 0;
    int vaultUsed = 0;
    for (size_t i = 0; i < COMMODITY_COUNT; ++i) {
        briefcaseUsed += commodities[i].briefcaseQty;
        vaultUsed += commodities[i].vaultQty;
    }

    static const char* COMM_IDS[COMMODITY_COUNT] = {
        "miami_snow", "starfish_dust", "voodoo_herb", "synth_tabs", "cohiba_crates", "gold_bullion"
    };
    static const char* COMM_NAMES[COMMODITY_COUNT] = {
        "Miami Snow", "Starfish Dust", "Haitian Voodoo Herb", "Vice Synth-Tabs", "Cuban Cohiba Crates", "Gold Bullion"
    };
    static const int COMM_AVG[COMMODITY_COUNT] = {
        1800, 950, 420, 620, 310, 3200
    };
    static const char* COMM_TAGS[COMMODITY_COUNT] = {
        "FIRE SALE", "STEADY", "STEADY", "DUMP", "SURGE", "STEADY"
    };

    // Static 4KB JSON serialization buffer (zero heap allocation)
    static char s_jsonBuffer[4096];
    int offset = std::snprintf(s_jsonBuffer, sizeof(s_jsonBuffer),
        "{"
        "\"player\":{\"cash\":%d,\"heat\":%u,\"turf\":\"OCEAN BEACH / 86.5\",\"time\":\"14:37\"},"
        "\"inventory\":{\"briefcaseUsed\":%d,\"briefcaseCap\":50,\"vaultUsed\":%d,\"vaultCap\":500},"
        "\"commodities\":[",
        state.playerCash,
        static_cast<unsigned int>(state.wantedStars),
        briefcaseUsed,
        vaultUsed
    );

    for (size_t i = 0; i < COMMODITY_COUNT; ++i) {
        float diffPct = ((float)commodities[i].marketPrice - (float)COMM_AVG[i]) / (float)COMM_AVG[i] * 100.0f;
        offset += std::snprintf(s_jsonBuffer + offset, sizeof(s_jsonBuffer) - offset,
            "{\"id\":\"%s\",\"name\":\"%s\",\"price\":%d,\"avg\":%d,\"diff\":%.1f,\"owned\":%d,\"vault\":%d,\"tag\":\"%s\"}%s",
            COMM_IDS[i],
            COMM_NAMES[i],
            commodities[i].marketPrice,
            COMM_AVG[i],
            diffPct,
            commodities[i].briefcaseQty,
            commodities[i].vaultQty,
            COMM_TAGS[i],
            (i + 1 < COMMODITY_COUNT) ? "," : ""
        );
    }

    int activeM = state.activeMissionIndex >= 0 ? state.activeMissionIndex : 0;
    float mDist = 5.2f;
    if (activeM < static_cast<int>(MAX_MISSIONS)) {
        float dx = missions[activeM].targetX - state.playerX;
        float dz = missions[activeM].targetZ - state.playerZ;
        mDist = std::hypot(dx, dz) * 0.001f;
    }

    offset += std::snprintf(s_jsonBuffer + offset, sizeof(s_jsonBuffer) - offset,
        "],"
        "\"mission\":{\"id\":%d,\"title\":\"Narco Bust\",\"boss\":\"KEN ROSENBERG / 03\",\"distance\":%.1f,\"reward\":5000,\"xp\":5,\"status\":\"%s\"},"
        "\"notifications\":["
        "{\"id\":1,\"type\":\"alert\",\"title\":\"HEAT LEVEL %d\",\"time\":\"JUST NOW\",\"body\":\"Wanted level is %d star(s). Avoid ACPD patrol units.\"},"
        "{\"id\":2,\"type\":\"market\",\"title\":\"MARKET REPORT\",\"time\":\"15 MIN AGO\",\"body\":\"Miami Snow is moving across Ocean Beach turf.\"},"
        "{\"id\":3,\"type\":\"info\",\"title\":\"STARFISH VAULT\",\"time\":\"1 HR AGO\",\"body\":\"Safehouse vault storage link active at 86.5 MHz.\"}"
        "]}",
        activeM + 1,
        mDist,
        (state.activeMissionIndex >= 0) ? "active" : "available",
        state.wantedStars,
        state.wantedStars
    );

    JS_SyncSmartphoneState(s_jsonBuffer);

    s_smartphoneState.lastSyncedCash = state.playerCash;
    s_smartphoneState.lastSyncedHeat = state.wantedStars;
    s_smartphoneState.isDirty = false;
}

void UISystem::HandleSmartphoneAction(const char* actionJson, GameEngineState& state,
                                      std::array<CommodityRecord, COMMODITY_COUNT>& commodities,
                                      std::array<MissionRecord, MAX_MISSIONS>& missions) {
    if (!actionJson) return;

    if (std::strstr(actionJson, "\"action\":\"buy\"") || std::strstr(actionJson, "\"action\": \"buy\"")) {
        int idx = ResolveCommodityIndex(actionJson);
        int qty = ExtractIntParam(actionJson, "\"qty\"", 1);
        if (qty <= 0) qty = 1;
        if (idx >= 0 && idx < static_cast<int>(COMMODITY_COUNT)) {
            bool success = EconomySystem::BuyCommodity(idx, qty, state, commodities);
            if (success) {
                std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "PURCHASE SUCCESS");
                std::snprintf(state.calloutSub, sizeof(state.calloutSub), "ADDED TO BRIEFCASE");
                state.calloutTimer = 2.0f;
                state.calloutColorR = 56; state.calloutColorG = 242; state.calloutColorB = 140;
            } else {
                std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "PURCHASE FAILED");
                std::snprintf(state.calloutSub, sizeof(state.calloutSub), "INSUFFICIENT FUNDS OR CAP");
                state.calloutTimer = 2.0f;
                state.calloutColorR = 255; state.calloutColorG = 0; state.calloutColorB = 110;
            }
            s_smartphoneState.isDirty = true;
        }
    }
    else if (std::strstr(actionJson, "\"action\":\"sell\"") || std::strstr(actionJson, "\"action\": \"sell\"")) {
        int idx = ResolveCommodityIndex(actionJson);
        int qty = ExtractIntParam(actionJson, "\"qty\"", 1);
        if (qty <= 0) qty = 1;
        if (idx >= 0 && idx < static_cast<int>(COMMODITY_COUNT)) {
            bool success = EconomySystem::SellCommodity(idx, qty, state, commodities);
            if (success) {
                std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "SALE COMPLETE");
                std::snprintf(state.calloutSub, sizeof(state.calloutSub), "CASH CREDITED");
                state.calloutTimer = 2.0f;
                state.calloutColorR = 0; state.calloutColorG = 229; state.calloutColorB = 255;
            }
            s_smartphoneState.isDirty = true;
        }
    }
    else if (std::strstr(actionJson, "\"action\":\"vault_transfer\"") || std::strstr(actionJson, "\"action\": \"vault_transfer\"")) {
        int idx = ResolveCommodityIndex(actionJson);
        int qty = ExtractIntParam(actionJson, "\"qty\"", 1);
        if (qty <= 0) qty = 1;
        if (idx >= 0 && idx < static_cast<int>(COMMODITY_COUNT)) {
            bool toVault = std::strstr(actionJson, "to_vault") != nullptr;
            if (toVault) {
                int vaultUsed = 0;
                for (size_t i = 0; i < COMMODITY_COUNT; ++i) vaultUsed += commodities[i].vaultQty;
                int freeVault = std::max(0, 500 - vaultUsed);
                int moveCount = std::min({qty, freeVault, (int)commodities[idx].briefcaseQty});
                if (moveCount > 0) {
                    commodities[idx].briefcaseQty = static_cast<int16_t>(commodities[idx].briefcaseQty - moveCount);
                    commodities[idx].vaultQty = static_cast<int16_t>(commodities[idx].vaultQty + moveCount);
                    std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "VAULT DEPOSIT");
                    std::snprintf(state.calloutSub, sizeof(state.calloutSub), "TRANSFERRED TO VAULT");
                    state.calloutTimer = 2.0f;
                    state.calloutColorR = 255; state.calloutColorG = 214; state.calloutColorB = 10;
                }
            } else {
                int caseUsed = 0;
                for (size_t i = 0; i < COMMODITY_COUNT; ++i) caseUsed += commodities[i].briefcaseQty;
                int freeCase = std::max(0, 50 - caseUsed);
                int moveCount = std::min({qty, freeCase, (int)commodities[idx].vaultQty});
                if (moveCount > 0) {
                    commodities[idx].vaultQty = static_cast<int16_t>(commodities[idx].vaultQty - moveCount);
                    commodities[idx].briefcaseQty = static_cast<int16_t>(commodities[idx].briefcaseQty + moveCount);
                    std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "VAULT WITHDRAW");
                    std::snprintf(state.calloutSub, sizeof(state.calloutSub), "TRANSFERRED TO CASE");
                    state.calloutTimer = 2.0f;
                    state.calloutColorR = 0; state.calloutColorG = 229; state.calloutColorB = 255;
                }
            }
            s_smartphoneState.isDirty = true;
        }
    }
    else if (std::strstr(actionJson, "\"action\":\"set_gps\"") || std::strstr(actionJson, "\"action\": \"set_gps\"")) {
        float x = ExtractFloatParam(actionJson, "\"x\"", 0.0f);
        float z = ExtractFloatParam(actionJson, "\"z\"", 0.0f);
        (void)x; (void)z;
        std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "GPS WAYPOINT");
        std::snprintf(state.calloutSub, sizeof(state.calloutSub), "BEACON LOCKED");
        state.calloutTimer = 2.5f;
        state.calloutColorR = 0; state.calloutColorG = 229; state.calloutColorB = 255;
    }
    else if (std::strstr(actionJson, "\"action\":\"mission_action\"") || std::strstr(actionJson, "\"action\": \"mission_action\"")) {
        int mId = ExtractIntParam(actionJson, "\"missionId\"", 1) - 1;
        if (mId >= 0 && mId < static_cast<int>(MAX_MISSIONS)) {
            state.activeMissionIndex = mId;
            missions[mId].state = static_cast<uint8_t>(MissionState::Active);
            std::snprintf(state.calloutHeader, sizeof(state.calloutHeader), "MISSION ACCEPTED");
            std::snprintf(state.calloutSub, sizeof(state.calloutSub), "DRIVE TO OBJECTIVE");
            state.calloutTimer = 3.0f;
            state.calloutColorR = 255; state.calloutColorG = 214; state.calloutColorB = 10;
            s_smartphoneState.isDirty = true;
        }
    }
    else if (std::strstr(actionJson, "\"action\":\"close_phone\"") || std::strstr(actionJson, "\"action\": \"close_phone\"")) {
        state.uiState = GameUIState::Gameplay;
        ToggleSmartphone(state);
    }

    SyncSmartphoneState(state, commodities, missions, true);
}

} // namespace RetroEngine

// ============================================================================
// EXTERN "C" DISPATCHER FOR JAVASCRIPT / EMSCRIPTEN BRIDGE
// ============================================================================
extern "C" {
#if defined(__EMSCRIPTEN__)
EMSCRIPTEN_KEEPALIVE
#endif
void DispatchSmartphoneAction(const char* actionJson) {
    if (RetroEngine::s_pEngineState && RetroEngine::s_pCommodities && RetroEngine::s_pMissions) {
        RetroEngine::UISystem::HandleSmartphoneAction(
            actionJson,
            *RetroEngine::s_pEngineState,
            *RetroEngine::s_pCommodities,
            *RetroEngine::s_pMissions
        );
    }
}
}
