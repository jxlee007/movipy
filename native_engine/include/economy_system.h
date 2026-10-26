#pragma once

#include "engine_types.h"

namespace RetroEngine {

class EconomySystem {
public:
    static void Init(std::array<CommodityRecord, COMMODITY_COUNT>& commodities);
    static void UpdatePrices(std::array<CommodityRecord, COMMODITY_COUNT>& commodities);
    static void UpdatePricesWithTime(float timeSeconds, std::array<CommodityRecord, COMMODITY_COUNT>& commodities);

    static bool BuyCommodity(int id, int qty, GameEngineState& state,
                             std::array<CommodityRecord, COMMODITY_COUNT>& commodities);

    static bool SellCommodity(int id, int qty, GameEngineState& state,
                              std::array<CommodityRecord, COMMODITY_COUNT>& commodities);

    static bool TransferToVault(int id, int qty,
                                std::array<CommodityRecord, COMMODITY_COUNT>& commodities);

    static bool TransferToBriefcase(int id, int qty,
                                    std::array<CommodityRecord, COMMODITY_COUNT>& commodities);

    static const char* GetCommodityName(int id);
};

} // namespace RetroEngine
