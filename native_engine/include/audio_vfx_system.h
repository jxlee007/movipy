#pragma once

#include "engine_types.h"
#include <raylib.h>

namespace RetroEngine {

class AudioVFXSystem {
public:
    static void Init(std::array<ParticleInstance, MAX_PARTICLES>& particles);
    static void Update(float dt, std::array<ParticleInstance, MAX_PARTICLES>& particles);
    static void Render3D(const std::array<ParticleInstance, MAX_PARTICLES>& particles);

    static void SpawnSparks(float x, float y, float z, int count,
                            std::array<ParticleInstance, MAX_PARTICLES>& particles);

    static void SpawnSmoke(float x, float y, float z,
                           std::array<ParticleInstance, MAX_PARTICLES>& particles);

    static void PlaySfx(const char* name, float volume);
};

} // namespace RetroEngine
