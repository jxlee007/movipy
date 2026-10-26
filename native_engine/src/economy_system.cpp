#include "../include/economy_system.h"
#include <cmath>
#include <algorithm>

namespace RetroEngine {

static constexpr const char* COMMODITY_NAMES[COMMODITY_COUNT] = {
    "Miami Snow",
    "Starfish Dust",
    "Haitian Voodoo Herb",
    "Vice Synth-Tabs",
    "Cuban Cohiba Crates",
    "Gold Bullion"
};

static constexpr int16_t BASE_PRICES[COMMODITY_COUNT] = {
    1800, 950, 420, 620, 310, 3200
};

const char* EconomySystem::GetCommodityName(int id) {
    if (id < 0 || id >= static_cast<int>(COMMODITY_COUNT)) return "Unknown";
    return COMMODITY_NAMES[id];
}

void EconomySystem::Init(std::array<CommodityRecord, COMMODITY_COUNT>& commodities) {
    for (size_t i = 0; i < COMMODITY_COUNT; ++i) {
        commodities[i].briefcaseQty = 0;
        commodities[i].vaultQty = 0;
        commodities[i].marketPrice = BASE_PRICES[i];
        commodities[i].flags = 0;
    }
}

void EconomySystem::UpdatePrices(std::array<CommodityRecord, COMMODITY_COUNT>& commodities) {
    UpdatePricesWithTime(0.0f, commodities);
}

void EconomySystem::UpdatePricesWithTime(float timeSeconds, std::array<CommodityRecord, COMMODITY_COUNT>& commodities) {
    for (size_t i = 0; i < COMMODITY_COUNT; ++i) {
        // Deterministic sinusoidal market waves
        float freq = 0.05f + static_cast<float>(i) * 0.02f;
        float phase = static_cast<float>(i) * 1.047f; // ~60 degrees
        float wave = std::sin(timeSeconds * freq + phase);

        float multiplier = 1.0f + wave * 0.35f; // +/- 35% market oscillation
        int price = static_cast<int>(static_cast<float>(BASE_PRICES[i]) * multiplier);
        commodities[i].marketPrice = static_cast<int16_t>(std::clamp(price, 50, 9999));
    }
}

bool EconomySystem::BuyCommodity(int id, int qty, GameEngineState& state,
                                 std::array<CommodityRecord, COMMODITY_COUNT>& commodities) {
    if (id < 0 || id >= static_cast<int>(COMMODITY_COUNT) || qty <= 0) return false;
    int32_t cost = static_cast<int32_t>(commodities[id].marketPrice) * qty;
    if (state.playerCash < cost) return false;

    // Check 50-unit briefcase limit
    int currentUnits = 0;
    for (size_t i = 0; i < COMMODITY_COUNT; ++i) {
        currentUnits += commodities[i].briefcaseQty;
    }
    if (currentUnits + qty > 50) return false;

    state.playerCash -= cost;
    commodities[id].briefcaseQty = static_cast<int16_t>(commodities[id].briefcaseQty + qty);
    return true;
}

bool EconomySystem::SellCommodity(int id, int qty, GameEngineState& state,
                                  std::array<CommodityRecord, COMMODITY_COUNT>& commodities) {
    if (id < 0 || id >= static_cast<int>(COMMODITY_COUNT) || qty <= 0) return false;
    if (commodities[id].briefcaseQty < qty) return false;

    int32_t payout = static_cast<int32_t>(commodities[id].marketPrice) * qty;
    state.playerCash += payout;
    commodities[id].briefcaseQty = static_cast<int16_t>(commodities[id].briefcaseQty - qty);
    return true;
}

bool EconomySystem::TransferToVault(int id, int qty,
                                   std::array<CommodityRecord, COMMODITY_COUNT>& commodities) {
    if (id < 0 || id >= static_cast<int>(COMMODITY_COUNT) || qty <= 0) return false;
    if (commodities[id].briefcaseQty < qty) return false;

    // Check 500-unit vault limit
    int vaultUnits = 0;
    for (size_t i = 0; i < COMMODITY_COUNT; ++i) {
        vaultUnits += commodities[i].vaultQty;
    }
    if (vaultUnits + qty > 500) return false;

    commodities[id].briefcaseQty = static_cast<int16_t>(commodities[id].briefcaseQty - qty);
    commodities[id].vaultQty = static_cast<int16_t>(commodities[id].vaultQty + qty);
    return true;
}

bool EconomySystem::TransferToBriefcase(int id, int qty,
                                       std::array<CommodityRecord, COMMODITY_COUNT>& commodities) {
    if (id < 0 || id >= static_cast<int>(COMMODITY_COUNT) || qty <= 0) return false;
    if (commodities[id].vaultQty < qty) return false;

    // Check 50-unit briefcase limit
    int briefcaseUnits = 0;
    for (size_t i = 0; i < COMMODITY_COUNT; ++i) {
        briefcaseUnits += commodities[i].briefcaseQty;
    }
    if (briefcaseUnits + qty > 50) return false;

    commodities[id].vaultQty = static_cast<int16_t>(commodities[id].vaultQty - qty);
    commodities[id].briefcaseQty = static_cast<int16_t>(commodities[id].briefcaseQty + qty);
    return true;
}

} // namespace RetroEngine
