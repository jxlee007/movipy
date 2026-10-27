// ==============================================================================
// Grand Theft Argon - WebAssembly C-ABI Export: Particle & VFX Physics Engine
// Exposes 512-particle simulation (sparks, smoke, explosions) to WebAssembly
// ==============================================================================

#include "../include/engine_types.h"
#include "../include/audio_vfx_system.h"
#include <algorithm>
#include <cmath>
#include <cstdlib>

namespace {
    std::array<RetroEngine::ParticleInstance, RetroEngine::MAX_PARTICLES> s_Particles;
    bool s_VFXInitialized = false;
}

#pragma pack(push, 1)
struct WasmParticleOutput {
    uint8_t  active;
    uint8_t  type; // 0=smoke, 1=spark, 2=fireball, 3=skidmark
    float    posX, posY, posZ;
    float    vx, vy, vz;
    float    life;
    float    maxLife;
    float    scale;
    uint8_t  colorR, colorG, colorB, colorA;
};
#pragma pack(pop)

extern "C" {

void WasmVFX_Init() {
    RetroEngine::AudioVFXSystem::Init(s_Particles);
    s_VFXInitialized = true;
}

void WasmVFX_Update(float dt) {
    if (!s_VFXInitialized) {
        WasmVFX_Init();
    }
    RetroEngine::AudioVFXSystem::Update(dt, s_Particles);
}

void WasmVFX_SpawnSparks(float x, float y, float z, int count) {
    if (!s_VFXInitialized) WasmVFX_Init();
    RetroEngine::AudioVFXSystem::SpawnSparks(x, y, z, count, s_Particles);
}

void WasmVFX_SpawnSmoke(float x, float y, float z) {
    if (!s_VFXInitialized) WasmVFX_Init();
    RetroEngine::AudioVFXSystem::SpawnSmoke(x, y, z, s_Particles);
}

void WasmVFX_SpawnExplosion(float x, float y, float z) {
    if (!s_VFXInitialized) WasmVFX_Init();
    // Spawn burst of sparks and expanding fireball particles
    RetroEngine::AudioVFXSystem::SpawnSparks(x, y + 0.5f, z, 16, s_Particles);
    for (int i = 0; i < 4; ++i) {
        for (auto& p : s_Particles) {
            if (!p.active) {
                p.active = 1;
                p.type = 2; // fireball
                p.posX = x + ((rand() % 100) * 0.01f - 0.5f) * 0.8f;
                p.posY = y + 0.5f + (i * 0.2f);
                p.posZ = z + ((rand() % 100) * 0.01f - 0.5f) * 0.8f;
                p.vx = ((rand() % 100) * 0.01f - 0.5f) * 2.0f;
                p.vy = 1.0f + (rand() % 100) * 0.01f * 2.0f;
                p.vz = ((rand() % 100) * 0.01f - 0.5f) * 2.0f;
                p.life = 0.5f;
                p.maxLife = 0.5f;
                p.scale = 0.8f + (i * 0.3f);
                p.colorR = 255;
                p.colorG = static_cast<uint8_t>(60 + i * 30);
                p.colorB = 20;
                p.colorA = 240;
                break;
            }
        }
    }
}

int WasmVFX_GetParticles(WasmParticleOutput* outBuffer, int maxCount) {
    if (!s_VFXInitialized || !outBuffer || maxCount <= 0) return 0;

    int written = 0;
    for (size_t i = 0; i < RetroEngine::MAX_PARTICLES && written < maxCount; ++i) {
        const auto& p = s_Particles[i];
        if (!p.active) continue;

        outBuffer[written].active = p.active;
        outBuffer[written].type = p.type;
        outBuffer[written].posX = p.posX;
        outBuffer[written].posY = p.posY;
        outBuffer[written].posZ = p.posZ;
        outBuffer[written].vx = p.vx;
        outBuffer[written].vy = p.vy;
        outBuffer[written].vz = p.vz;
        outBuffer[written].life = p.life;
        outBuffer[written].maxLife = p.maxLife;
        outBuffer[written].scale = p.scale;
        outBuffer[written].colorR = p.colorR;
        outBuffer[written].colorG = p.colorG;
        outBuffer[written].colorB = p.colorB;
        outBuffer[written].colorA = p.colorA;
        written++;
    }
    return written;
}

} // extern "C"
