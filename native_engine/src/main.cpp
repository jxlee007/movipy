#include <raylib.h>
#include <raymath.h>
#include <cmath>
#include <cstdio>

#include "../include/engine_types.h"
#include "../include/save_system.h"
#include "../include/ui_system.h"
#include "../include/world_proc_gen.h"
#include "../include/world_system.h"
#include "../include/vehicle_system.h"
#include "../include/mission_system.h"
#include "../include/combat_system.h"
#include "../include/economy_system.h"
#include "../include/audio_vfx_system.h"
#include "../include/camera_system.h"

#if defined(__EMSCRIPTEN__)
#include <emscripten.h>
#endif

using namespace RetroEngine;

// ============================================================================
// GLOBAL STATIC LINEAR MEMORY ARENA (~4MB TOTAL FOOTPRINT, ZERO HEAP CHURN)
// ============================================================================
alignas(64) static std::array<BuildingInstance, MAX_BUILDINGS>       g_buildings;
alignas(64) static std::array<RoadWaypoint, MAX_ROAD_WAYPOINTS>     g_waypoints;
alignas(64) static std::array<VehicleInstance, MAX_VEHICLES>         g_vehicles;
alignas(64) static std::array<NPCInstance, MAX_NPCS>                 g_npcs;
alignas(64) static std::array<ProjectileInstance, MAX_PROJECTILES>   g_projectiles;
alignas(64) static std::array<ParticleInstance, MAX_PARTICLES>       g_particles;
alignas(64) static std::array<CommodityRecord, COMMODITY_COUNT>     g_commodities;
alignas(64) static std::array<WeaponRecord, WEAPON_COUNT>           g_weapons;
alignas(64) static std::array<MissionRecord, MAX_MISSIONS>          g_missions;

static size_t          g_buildingCount{0};
static size_t          g_waypointCount{0};
static GameEngineState g_state;
static Camera3D        g_camera{};

// ============================================================================
// INITIALIZATION
// ============================================================================
static void EngineInit() {
    SaveSystem::InitStorage();

    // 1. Procedural 2km² District Generation (Option B)
    WorldProcGen::GenerationParams params{};
    params.seed = 1986;
    params.gridSpacing = 120.0f;
    params.roadWidth = 16.0f;
    params.sidewalkWidth = 3.0f;
    WorldProcGen::GenerateDistrict(params, g_buildings, g_buildingCount, g_waypoints, g_waypointCount);

    // 2. Systems Initialization
    WorldSystem::Init(g_buildings, g_buildingCount);
    VehicleSystem::Init(g_vehicles, g_waypoints, g_waypointCount);
    MissionSystem::Init(g_missions);
    CombatSystem::Init(g_npcs, g_weapons);
    EconomySystem::Init(g_commodities);
    AudioVFXSystem::Init(g_particles);
    UISystem::Init();

    // 3. Setup Initial Camera Rig (Third-Person Free-Look & Orbit Rig)
    CameraSystem::Init(g_state.cameraRig, g_camera);

    // 4. Engine State Defaults
    g_state.uiState = GameUIState::TitleScreen;
    g_state.playerCash = 25400;
    g_state.celShadingEnabled = true;
}

// ============================================================================
// MAIN FRAME LOOP (ZERO ALLOCATIONS IN RUNTIME PASS)
// ============================================================================
static void UpdateDrawFrame() {
    float dt = GetFrameTime();
    if (dt > 0.05f) dt = 0.05f; // Clamp delta to avoid physics explosion
    g_state.sessionTime += dt;

    if (g_state.calloutTimer > 0.0f) {
        g_state.calloutTimer -= dt;
    }

    // 1. UPDATE SIMULATION (Only while in Gameplay)
    if (g_state.uiState == GameUIState::Gameplay) {
        // Toggle pause menu via ESC (automatically unlocks pointer)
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

        // Handle pending load triggered from title screen
        if (g_state.pendingLoadGame) {
            g_state.pendingLoadGame = false;
            bool success = SaveSystem::LoadGame(g_state, g_commodities, g_weapons, g_missions);
            if (success) {
                if (g_vehicles[0].active) {
                    g_vehicles[0].posX = g_state.playerX;
                    g_vehicles[0].posY = g_state.playerY;
                    g_vehicles[0].posZ = g_state.playerZ;
                    g_vehicles[0].rotationY = g_state.playerRotationY;
                }
                std::snprintf(g_state.calloutHeader, sizeof(g_state.calloutHeader), "GAME LOADED");
                std::snprintf(g_state.calloutSub, sizeof(g_state.calloutSub), "SUCCESS");
                g_state.calloutTimer = 2.0f;
                g_state.calloutColorR = 0; g_state.calloutColorG = 229; g_state.calloutColorB = 255;
            } else {
                std::snprintf(g_state.calloutHeader, sizeof(g_state.calloutHeader), "LOAD FAILED");
                std::snprintf(g_state.calloutSub, sizeof(g_state.calloutSub), "CORRUPT OR MISSING");
                g_state.calloutTimer = 2.0f;
                g_state.calloutColorR = 255; g_state.calloutColorG = 100; g_state.calloutColorB = 0;
            }
        }

        // Auto-save hotkey (F5) & Quick-load (F9)
        if (IsKeyPressed(KEY_F5)) {
            bool success = SaveSystem::SaveGame(g_state, g_commodities, g_weapons, g_missions);
            if (success) {
                std::snprintf(g_state.calloutHeader, sizeof(g_state.calloutHeader), "GAME SAVED");
                std::snprintf(g_state.calloutSub, sizeof(g_state.calloutSub), "SYNCED TO STORAGE");
                g_state.calloutTimer = 2.0f;
                g_state.calloutColorR = 0; g_state.calloutColorG = 255; g_state.calloutColorB = 150;
            } else {
                std::snprintf(g_state.calloutHeader, sizeof(g_state.calloutHeader), "SAVE FAILED");
                std::snprintf(g_state.calloutSub, sizeof(g_state.calloutSub), "ERROR");
                g_state.calloutTimer = 2.0f;
                g_state.calloutColorR = 255; g_state.calloutColorG = 0; g_state.calloutColorB = 0;
            }
        }
        if (IsKeyPressed(KEY_F9)) {
            bool success = SaveSystem::LoadGame(g_state, g_commodities, g_weapons, g_missions);
            if (success) {
                if (g_vehicles[0].active) {
                    g_vehicles[0].posX = g_state.playerX;
                    g_vehicles[0].posY = g_state.playerY;
                    g_vehicles[0].posZ = g_state.playerZ;
                    g_vehicles[0].rotationY = g_state.playerRotationY;
                }
                std::snprintf(g_state.calloutHeader, sizeof(g_state.calloutHeader), "GAME LOADED");
                std::snprintf(g_state.calloutSub, sizeof(g_state.calloutSub), "SUCCESS");
                g_state.calloutTimer = 2.0f;
                g_state.calloutColorR = 0; g_state.calloutColorG = 229; g_state.calloutColorB = 255;
            } else {
                std::snprintf(g_state.calloutHeader, sizeof(g_state.calloutHeader), "LOAD FAILED");
                std::snprintf(g_state.calloutSub, sizeof(g_state.calloutSub), "CORRUPT OR MISSING");
                g_state.calloutTimer = 2.0f;
                g_state.calloutColorR = 255; g_state.calloutColorG = 100; g_state.calloutColorB = 0;
            }
        }
        // Toggle Retro Smartphone CyberCell 2001 via [P]
        if (IsKeyPressed(KEY_P)) {
            g_state.uiState = GameUIState::Smartphone;
            UISystem::ToggleSmartphone(g_state);
        }
    } else if (g_state.uiState == GameUIState::Smartphone) {
        // Toggle or close smartphone via [P] or [ESCAPE]
        if (IsKeyPressed(KEY_P) || IsKeyPressed(KEY_ESCAPE)) {
            g_state.uiState = GameUIState::Gameplay;
            UISystem::ToggleSmartphone(g_state);
        }
        // Push delta state sync if values changed
        UISystem::SyncSmartphoneState(g_state, g_commodities, g_missions);
    } else if (g_state.uiState == GameUIState::PauseMenu) {
        // ESC resumes gameplay from Pause menu
        if (IsKeyPressed(KEY_ESCAPE)) {
            g_state.uiState = GameUIState::Gameplay;
        }
    }

    // Third-person camera update (handles Option A pointer lock & building raycasts)
    CameraSystem::Update(dt, g_state.cameraRig, g_camera,
                         g_vehicles[0], g_buildings, g_buildingCount,
                         g_state.uiState == GameUIState::Gameplay);

    // 2. RENDER PIPELINE
    BeginDrawing();
    ClearBackground(Color{25, 12, 40, 255}); // 1980s Deep Vice Violet

    bool renderWorld3D = (g_state.uiState == GameUIState::Gameplay ||
                          g_state.uiState == GameUIState::PauseMenu ||
                          g_state.uiState == GameUIState::Smartphone);
    if (renderWorld3D) {
        BeginMode3D(g_camera);

        // World District Geometry (Asphalt, Water, Cube Buildings & Cel Outlines)
        WorldSystem::Render3D(g_buildings, g_buildingCount, g_camera, g_state.celShadingEnabled);

        // Vehicles & Police Pursuers
        VehicleSystem::Render3D(g_vehicles, g_state.activeVehicleIndex, g_state.celShadingEnabled);

        // Mission Waypoint Beacons
        MissionSystem::Render3D(g_missions, g_state.activeMissionIndex);

        // Combat NPCs & Projectiles
        CombatSystem::Render3D(g_npcs, g_projectiles, g_state.celShadingEnabled);

        // Particle FX
        AudioVFXSystem::Render3D(g_particles);

        EndMode3D();
    }

    // Immediate-Mode UI & HUD Overlay
    UISystem::DrawUI(g_state, g_commodities, g_weapons, g_missions, g_vehicles, g_buildings, g_buildingCount);

    EndDrawing();
}

// ============================================================================
// ENTRY POINT
// ============================================================================
int main() {
    constexpr int SCREEN_WIDTH = 1280;
    constexpr int SCREEN_HEIGHT = 720;

    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_VSYNC_HINT);
    InitWindow(SCREEN_WIDTH, SCREEN_HEIGHT, "Grand Theft Argon (Native C++20 / WebAssembly)");
    SetTargetFPS(60);

    EngineInit();

#if defined(__EMSCRIPTEN__)
    emscripten_set_main_loop(UpdateDrawFrame, 0, 1);
#else
    while (!WindowShouldClose()) {
        UpdateDrawFrame();
    }
#endif

    CloseWindow();
    return 0;
}
