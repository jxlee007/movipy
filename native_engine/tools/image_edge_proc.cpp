#include <iostream>
#include <vector>
#include <cmath>
#include <cstdint>
#include <fstream>

// ============================================================================
// Week 7-8 Tool: Reference Street Image Sobel Edge Filter & Block Extruder
// Pure C++20, converts 2D street photo grayscale pixels to building density array
// ============================================================================

struct ImageGrayscale {
    int width{0};
    int height{0};
    std::vector<uint8_t> pixels;
};

void ApplySobelFilter(const ImageGrayscale& src, std::vector<float>& edgeIntensity) {
    edgeIntensity.resize(src.width * src.height, 0.0f);

    constexpr int Gx[3][3] = {
        {-1, 0, 1},
        {-2, 0, 2},
        {-1, 0, 1}
    };

    constexpr int Gy[3][3] = {
        {-1, -2, -1},
        { 0,  0,  0},
        { 1,  2,  1}
    };

    for (int y = 1; y < src.height - 1; ++y) {
        for (int x = 1; x < src.width - 1; ++x) {
            float sumX = 0.0f;
            float sumY = 0.0f;

            for (int ky = -1; ky <= 1; ++ky) {
                for (int kx = -1; kx <= 1; ++kx) {
                    uint8_t val = src.pixels[(y + ky) * src.width + (x + kx)];
                    sumX += Gx[ky + 1][kx + 1] * val;
                    sumY += Gy[ky + 1][kx + 1] * val;
                }
            }

            float mag = std::sqrt(sumX * sumX + sumY * sumY);
            edgeIntensity[y * src.width + x] = std::min(1.0f, mag / 255.0f);
        }
    }
}

int main(int argc, char* argv[]) {
    std::cout << "[ImageEdgeProc] C++20 Edge Filter for Procedural District Generation initialized." << std::endl;
    std::cout << "[ImageEdgeProc] Ready for reference street images." << std::endl;
    return 0;
}
