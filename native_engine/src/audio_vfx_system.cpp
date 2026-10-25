#include "../include/audio_vfx_system.h"
#include <cmath>

namespace RetroEngine {

void AudioVFXSystem::Init(std::array<ParticleInstance, MAX_PARTICLES>& particles) {
    for (auto& p : particles) {
        p = ParticleInstance{};
    }
}

void AudioVFXSystem::SpawnSparks(float x, float y, float z, int count,
                                std::array<ParticleInstance, MAX_PARTICLES>& particles) {
    int spawned = 0;
    for (auto& p : particles) {
        if (!p.active) {
            p.active = 1;
            p.type = 1; // spark
            p.posX = x; p.posY = y; p.posZ = z;
            float angle = (spawned * 6.28f) / count;
            p.vx = std::cos(angle) * 4.0f;
            p.vy = 2.0f + (spawned % 3);
            p.vz = std::sin(angle) * 4.0f;
            p.life = 0.4f;
            p.maxLife = 0.4f;
            p.scale = 0.15f;
            p.colorR = 255; p.colorG = 220; p.colorB = 50; p.colorA = 255;

            if (++spawned >= count) break;
        }
    }
}

void AudioVFXSystem::SpawnSmoke(float x, float y, float z,
                               std::array<ParticleInstance, MAX_PARTICLES>& particles) {
    for (auto& p : particles) {
        if (!p.active) {
            p.active = 1;
            p.type = 0; // smoke
            p.posX = x; p.posY = y; p.posZ = z;
            p.vx = 0.0f; p.vy = 1.5f; p.vz = 0.0f;
            p.life = 0.6f;
            p.maxLife = 0.6f;
            p.scale = 0.35f;
            p.colorR = 200; p.colorG = 200; p.colorB = 210; p.colorA = 180;
            break;
        }
    }
}

void AudioVFXSystem::Update(float dt, std::array<ParticleInstance, MAX_PARTICLES>& particles) {
    for (auto& p : particles) {
        if (!p.active) continue;
        p.life -= dt;
        if (p.life <= 0.0f) {
            p.active = 0;
            continue;
        }

        p.posX += p.vx * dt;
        p.posY += p.vy * dt;
        p.posZ += p.vz * dt;

        if (p.type == 1) { // spark gravity
            p.vy -= 9.8f * dt;
            if (p.posY < 0.0f) p.posY = 0.0f;
        } else if (p.type == 0) { // smoke expand
            p.scale += 0.5f * dt;
        }
    }
}

void AudioVFXSystem::Render3D(const std::array<ParticleInstance, MAX_PARTICLES>& particles) {
    for (const auto& p : particles) {
        if (!p.active) continue;
        Color c{p.colorR, p.colorG, p.colorB, static_cast<unsigned char>(p.colorA * (p.life / p.maxLife))};
        DrawSphere(Vector3{p.posX, p.posY, p.posZ}, p.scale, c);
    }
}

void AudioVFXSystem::PlaySfx(const char*, float) {
    // Sfx hook: Raylib audio integration
}

} // namespace RetroEngine
