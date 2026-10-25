#pragma once

#include "engine_types.h"
#include <raylib.h>

namespace RetroEngine {

class VehicleSystem {
public:
    static void Init(std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                     const std::array<RoadWaypoint, MAX_ROAD_WAYPOINTS>& waypoints,
                     size_t waypointCount);

    static void Update(float dt,
                       GameEngineState& state,
                       std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                       const std::array<RoadWaypoint, MAX_ROAD_WAYPOINTS>& waypoints,
                       size_t waypointCount,
                       const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                       size_t buildingCount);

    static void Render3D(const std::array<VehicleInstance, MAX_VEHICLES>& vehicles,
                         int32_t activeVehicleIndex,
                         bool celShading);

    static const VehicleSpec& GetSpec(uint8_t typeId);
    static void TriggerHeat(GameEngineState& state, uint8_t stars);

private:
    static void UpdatePlayerCar(float dt, GameEngineState& state, VehicleInstance& v,
                                const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                                size_t buildingCount);

    static void UpdateTrafficCar(float dt, VehicleInstance& v,
                                 const std::array<RoadWaypoint, MAX_ROAD_WAYPOINTS>& waypoints,
                                 size_t waypointCount,
                                 const std::array<VehicleInstance, MAX_VEHICLES>& vehicles);

    static void UpdatePoliceCar(float dt, GameEngineState& state, VehicleInstance& v,
                                const VehicleInstance& playerCar,
                                const std::array<BuildingInstance, MAX_BUILDINGS>& buildings,
                                size_t buildingCount);

    static void HandleInteractions(float dt, GameEngineState& state,
                                   std::array<VehicleInstance, MAX_VEHICLES>& vehicles);

    static void SpawnCopPursuitWave(GameEngineState& state,
                                   std::array<VehicleInstance, MAX_VEHICLES>& vehicles);
};

} // namespace RetroEngine
