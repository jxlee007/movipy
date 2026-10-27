#pragma once

#include <cstdint>
#include <cstddef>
#include <array>
#include <cmath>
#include <algorithm>
#include <string_view>

namespace RetroEngine {

// ============================================================================
// HARD CONSTRAINTS & STATIC POOL CAPACITIES (ZERO-HEAP DISCIPLINE)
// ============================================================================
constexpr size_t MAX_VEHICLES       = 32;   // 1 player + 15 traffic + 6 police + 10 parked
constexpr size_t MAX_NPCS           = 64;   // Pedestrians & hostile gangsters
constexpr size_t MAX_PROJECTILES    = 128;  // Bullets & rockets
constexpr size_t MAX_PARTICLES      = 512;  // Sparks, smoke, fireballs, skid marks
constexpr size_t MAX_BUILDINGS      = 512;  // Procedural block cap (2km² district)
constexpr size_t MAX_ROAD_WAYPOINTS = 256;  // Traffic navigation nodes
constexpr size_t MAX_MISSIONS       = 8;    // Expanded mission types
constexpr size_t COMMODITY_COUNT    = 6;    // Contraband commodities
constexpr size_t WEAPON_COUNT       = 9;    // 9 iconic weapons

// World Dimensions
constexpr float WORLD_SIZE_METERS   = 2000.0f; // 2km x 2km district
constexpr float WORLD_HALF_SIZE     = WORLD_SIZE_METERS * 0.5f;

// Binary Save File Format Constants
constexpr uint32_t SAVE_MAGIC       = 0x4152474F; // "ARGO"
constexpr uint16_t SAVE_VERSION     = 1;

// ============================================================================
// ENUMS & STATE MACHINES
// ============================================================================
enum class GameUIState : uint8_t {
    TitleScreen = 0,
    Gameplay,
    AudioVideoSettings,
    ControlRemap,
    PdaEconomy,
    Smartphone = PdaEconomy, // Retro Smartphone Interface (Argon CyberCell 2001)
    MissionBriefing,
    GameOver,
    Victory,
    PauseMenu
};

struct SmartphoneUIState {
    bool     isOpen{false};
    uint8_t  activeScreen{0}; // 0=Home, 1=Trade, 2=Vault, 3=Rampage, 4=Missions, 5=Settings, 6=Call, 7=Map
    bool     notificationsOpen{false};
    uint8_t  unreadNotifications{3};
    bool     isDirty{true}; // Triggers delta JSON synchronization
    int32_t  lastSyncedCash{0};
    uint8_t  lastSyncedHeat{0};
    uint8_t  lastSyncedWeapon{0};
};

enum class VehicleType : uint8_t {
    Cheetah = 0,
    Infernus,
    PoliceCruiser,
    PoliceCheetah,
    SwatEnforcer,
    CubanHermes,
    KaufmanCab,
    Superbike,
    Speedboat,
    Count
};

enum class MissionType : uint8_t {
    ReachZone = 0,
    FollowTarget,
    TimedDelivery,
    PursuitEvasion,
    TaxiFare,
    TurfDefense,
    StuntJump,
    ContrabandCourier,
    Count
};

enum class MissionState : uint8_t {
    Inactive = 0,
    Briefing,
    Active,
    Completed,
    Failed
};

// ============================================================================
// COMPACT UNALIGNED BINARY SAVE STRUCTURES (EXACT PACKED MEMORY LAYOUT)
// ============================================================================
#pragma pack(push, 1)

struct SaveHeader {
    uint32_t magic;      // 0x4152474F
    uint16_t version;    // 1
    uint16_t checksum;   // Simple XOR verification
};

struct PlayerSaveBlob {
    float    posX, posY, posZ;
    float    rotationY;
    int16_t  health;
    int16_t  armor;
    int32_t  cash;
    uint8_t  wantedStars;
    uint8_t  currentWeapon;
    uint8_t  padding[2];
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

struct MissionRecord {
    uint8_t type;
    uint8_t state;
    float   targetX, targetZ;
    float   timeLimit;
    float   elapsed;
};

struct SaveGameBlob {
    SaveHeader      header;
    PlayerSaveBlob  player;
    CommodityRecord commodities[COMMODITY_COUNT];
    WeaponRecord    weapons[WEAPON_COUNT];
    MissionRecord   missions[MAX_MISSIONS];
    uint32_t        playTimeSeconds;
    uint32_t        reserved[6];
};

#pragma pack(pop)

static_assert(sizeof(SaveGameBlob) <= 512, "SaveGameBlob must remain compact and fit within sector block.");

// ============================================================================
// DATA STRUCTURES FOR GAMEPLAY ENTITIES (PRE-ALLOCATED POOLS)
// ============================================================================
struct Vector2D {
    float x{0.0f}, y{0.0f};
};

struct Vector3D {
    float x{0.0f}, y{0.0f}, z{0.0f};
};

struct VehicleSpec {
    const char* name;
    float maxSpeed;
    float reverseSpeed;
    float accel;
    float brake;
    float turnSpeed;
    float driftGrip;
    float mass;
    float width;
    float length;
    float height;
    int16_t maxHealth;
    bool  isPolice;
    bool  isBoat;
};

struct VehicleInstance {
    uint8_t  active{0};
    uint8_t  typeId{0};
    uint8_t  isPolice{0};
    uint8_t  isPursuitCop{0};
    uint8_t  isParked{0};
    uint8_t  isWrecked{0};
    uint8_t  isExploded{0};
    uint8_t  tiresPopped{0};

    float    posX{0.0f}, posY{0.0f}, posZ{0.0f};
    float    vx{0.0f}, vy{0.0f}, vz{0.0f};
    float    rotationY{0.0f};
    float    forwardSpeed{0.0f};
    float    steerAngle{0.0f};
    float    driftAngle{0.0f};
    float    driftTimer{0.0f};
    float    rammedByPlayerTimer{0.0f};
    float    nearMissCooldown{0.0f};
    float    aiSteerBias{1.0f};

    int16_t  health{100};
    int16_t  maxHealth{100};
    uint32_t currentWaypointIndex{0};

    // Color indices (0-3 for palette variations)
    uint8_t  paletteColorIndex{0};
};

struct NPCInstance {
    uint8_t  active{0};
    uint8_t  state{0}; // 0 = idle, 1 = wandering, 2 = fleeing, 3 = attacking, 4 = dead
    uint8_t  faction{0}; // 0 = civilian, 1 = acpd, 2 = cartel, 3 = cubans, 4 = sharks
    uint8_t  equippedWeapon{0};
    float    posX{0.0f}, posY{0.0f}, posZ{0.0f};
    float    vx{0.0f}, vy{0.0f}, vz{0.0f};
    float    rotationY{0.0f};
    int16_t  health{100};
    int16_t  maxHealth{100};
    float    stateTimer{0.0f};
    float    shootCooldown{0.0f};
    float    spawnX{0.0f}, spawnZ{0.0f};
    float    respawnTimer{0.0f};
    uint8_t  isCop{0};
};

struct ProjectileInstance {
    uint8_t  active{0};
    uint8_t  weaponType{0};
    uint8_t  fromPlayer{0};
    uint8_t  padding{0};
    float    posX{0.0f}, posY{0.0f}, posZ{0.0f};
    float    vx{0.0f}, vy{0.0f}, vz{0.0f};
    float    lifeTimer{0.0f};
    int16_t  damage{25};
};

struct ParticleInstance {
    uint8_t  active{0};
    uint8_t  type{0}; // 0=smoke, 1=spark, 2=fireball, 3=skidmark
    float    posX{0.0f}, posY{0.0f}, posZ{0.0f};
    float    vx{0.0f}, vy{0.0f}, vz{0.0f};
    float    life{0.0f};
    float    maxLife{1.0f};
    float    scale{1.0f};
    uint8_t  colorR{255}, colorG{255}, colorB{255}, colorA{255};
};

struct BuildingInstance {
    uint8_t  active{0};
    uint8_t  districtId{0}; // 0=Downtown, 1=Port, 2=Suburbs, 3=Beach
    float    minX{0.0f}, minZ{0.0f};
    float    maxX{0.0f}, maxZ{0.0f};
    float    height{20.0f};
    uint8_t  roofColorR{120}, roofColorG{120}, roofColorB{140};
    uint8_t  wallColorR{180}, wallColorG{180}, wallColorB{200};
};

struct RoadWaypoint {
    float    posX{0.0f}, posZ{0.0f};
    float    dirX{0.0f}, dirZ{1.0f};
    float    speedLimit{25.0f};
    uint16_t nextIndices[3]{0, 0, 0};
    uint8_t  nextCount{0};
    uint8_t  isIntersection{0};
};

struct KeyBindings {
    int keyForward;
    int keyBackward;
    int keyLeft;
    int keyRight;
    int keyHandbrake;
    int keyInteract;
    int keyFire;
    int keyNextWeapon;
    int keyPrevWeapon;
    int keyMenu;
};

// ============================================================================
// THIRD-PERSON CAMERA RIG (STACK / FLAT DATA LAYOUT)
// ============================================================================
enum class CameraMode : uint8_t {
    ChinatownHigh = 0,    // High-angle isometric-style top-down oblique view (DEFAULT)
    CinematicAngled = 1,  // 3/4 perspective action angle
    StreetChase = 2,      // Low chase cam behind vehicle / character
    ThirdPersonOrbit = 3, // Free mouse look orbit
    ThirdPersonLocked = 4 // Direct lock-on follow behind character
};

enum class CameraRigType : uint8_t {
    Normal = 0,
    CombatAim
};

struct CameraRig {
    CameraMode    mode{CameraMode::ChinatownHigh}; // DEFAULT
    CameraRigType rigType{CameraRigType::Normal};

    // Transition & Aiming parameters (200ms lerp)
    float aimTransition{0.0f};      // 0.0f (Normal) to 1.0f (CombatAim)
    float userZoomOffset{0.0f};     // Shift+Wheel offset (-6.5m to +11.5m)
    bool  isAiming{false};

    // Locked follow parameters
    float lockDistance{12.5f};     // Behind player focus
    float lockHeight{1.8f};        // Eye level offset
    float lockSmoothing{0.15f};    // Exponential smoothing time constant

    // Vehicle height offset (applied dynamically: +1.8m car, -0.5m bike)
    float vehicleHeightOffset{0.0f};

    // Look-ahead velocity pan
    float lookAheadX{0.0f};
    float lookAheadZ{0.0f};

    // Oblique yaw & heading tracking
    float currentHeadingYaw{-0.50f}; // Default base oblique yaw (-0.50 rad)
    float lastVehicleHeading{0.0f};

    // Dynamic zoom height
    float currentZoomHeight{25.0f};

    // Trauma shake & drift roll
    float cameraShakeAmount{0.0f};
    float cameraShakeTime{0.0f};
    float currentDriftRoll{0.0f};

    // Orbit mode parameters
    float yaw{0.0f};          // Horizontal orbit around player
    float pitch{0.45f};       // Vertical angle (≈25°, clamped 0.15..1.2 rad)
    float targetYaw{0.0f};
    float targetPitch{0.45f};

    // 3 Distance Presets: 0=Close (6m), 1=Medium (14m), 2=Far (24m)
    uint8_t distanceIndex{1};
    float   actualDistance{14.0f};
    float   targetDistance{14.0f};

    // Smooth interpolated world positions
    float smoothPosX{0.0f};
    float smoothPosY{8.5f};
    float smoothPosZ{-14.0f};

    float smoothTargetX{0.0f};
    float smoothTargetY{1.2f};
    float smoothTargetZ{0.0f};

    // Lerp smoothing coefficients for orbit
    float posLerpRate{10.0f};
    float rotLerpRate{12.0f};
    float distLerpRate{6.0f};
};

// ============================================================================
// CENTRAL GAME ENGINE STATE (HELD IN STATIC MEMORY ARENA)
// ============================================================================
struct GameEngineState {
    GameUIState uiState{GameUIState::TitleScreen};

    // Player state
    float   playerX{0.0f};
    float   playerY{0.5f};
    float   playerZ{0.0f};
    float   playerVx{0.0f};
    float   playerVz{0.0f};
    float   playerRotationY{0.0f};
    int16_t playerHealth{100};
    int16_t playerArmor{100};
    int32_t playerCash{25400};
    int32_t activeVehicleIndex{-1}; // -1 if on foot
    uint8_t currentWeaponSlot{0};
    uint8_t wantedStars{0};

    // Pursuit and Heat System
    float   pursuitGraceTimer{0.0f};
    float   evasionTimer{0.0f};
    float   bustedTimer{0.0f};
    uint8_t activeCopsCount{0};

    // Third-person camera rig
    CameraRig cameraRig;

    // Settings
    uint8_t currentRadioStation{0}; // 0=Wave103, 1=FlashFM, 2=Emotion98.3, 3=VRock
    float   masterVolume{0.8f};
    float   radioVolume{0.7f};
    float   sfxVolume{0.9f};
    bool    celShadingEnabled{true};
    float   outlineThickness{1.0f};

    KeyBindings keys;

    // Callout Feed
    char    calloutHeader[32]{""};
    char    calloutSub[32]{""};
    float   calloutTimer{0.0f};
    uint8_t calloutColorR{0}, calloutColorG{229}, calloutColorB{255};

    // Active Mission
    int32_t activeMissionIndex{-1};
    float   missionTimer{0.0f};

    // Save / Load triggers
    bool    pendingLoadGame{false};

    // Total session time
    float   sessionTime{0.0f};
};

} // namespace RetroEngine
