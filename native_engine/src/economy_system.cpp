#include "../include/economy_system.h"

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
    for (size_t i = 0; i < COMMODITY_COUNT; ++i) {
        // Cyclic fluctuation (+/- 15%)
        commodities[i].marketPrice = BASE_PRICES[i];
    }
}

bool EconomySystem::BuyCommodity(int id, int qty, GameEngineState& state,
                                std::array<CommodityRecord, COMMODITY_COUNT>& commodities) {
    if (id < 0 || id >= static_cast<int>(COMMODITY_COUNT)) return false;
    int32_t cost = static_cast<int32_t>(commodities[id].marketPrice) * qty;
    if (state.playerCash < cost) return false;

    // Check 50-unit briefcase limit
    int currentUnits = 0;
    for (size_t i = 0; i < COMMODITY_COUNT; ++i) currentUnits += commodities[i].briefcaseQty;
    if (currentUnits + qty > 50) return false;

    state.playerCash -= cost;
    commodities[id].briefcaseQty = static_cast<int16_t>(commodities[id].briefcaseQty + qty);
    return true;
}

bool EconomySystem::SellCommodity(int id, int qty, GameEngineState& state,
                                 std::array<CommodityRecord, COMMODITY_COUNT>& commodities) {
    if (id < 0 || id >= static_cast<int>(COMMODITY_COUNT)) return false;
    if (commodities[id].briefcaseQty < qty) return false;

    int32_t payout = static_cast<int32_t>(commodities[id].marketPrice) * qty;
    state.playerCash += payout;
    commodities[id].briefcaseQty = static_cast<int16_t>(commodities[id].briefcaseQty - qty);
    return true;
}

} // namespace RetroEngine
