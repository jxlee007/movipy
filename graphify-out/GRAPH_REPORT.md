# Graph Report - MVP  (2026-10-28)

## Corpus Check
- 96 files · ~578,820 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: .xml 6, (none) 1, .zip 1)

## Summary
- 5623 nodes · 10755 edges · 240 communities (151 shown, 89 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 842 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `aa0207c1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- three.module.js
- bundle.js
- update
- _onChangeCallback
- _updateNPCs
- VehicleTrafficPoliceSystem
- Vector3
- CombatWeaponsSystem
- addComicOutline
- _updatePlayerVehicle
- map_coords.js
- AnimationAction
- CameraSystem
- WebGLProgram
- MiniGamesAndEconomySystem
- VFXHudAndAudioSystem
- _renderComicHud
- WasmVehicleOutput
- FileLoader
- Vector2
- economy_wasm_api.cpp
- VehicleInstance
- height
- Object3D
- ui_system.cpp
- WasmParticleOutput
- copy
- ViceAudioEngine
- _fromTexture
- CameraFrameInput
- .applyScenePreset
- getPoint
- KeyframeTrack
- Material
- _bindEvents
- distanceToPoint
- Sphere
- ViceCityWorld
- Vector4
- Audio
- Color
- applyMatrix4
- ProceduralWorldTracer
- Float32BufferAttribute
- CubicBezierCurve
- WebGLTextures
- test_map_window.mjs
- .constructor
- WebGLTextures
- CameraRig
- SaveGameBlob
- .dispose
- WebGLRenderer
- engine_types.h
- BufferAttribute
- WasmEngineBridge
- earcutLinked
- earcutLinked
- WebGLObjects
- Matrix4
- Quaternion
- WebGLState
- NPCInstance
- Box3
- BufferGeometry
- Mesh
- main.js
- WebGLAnimation
- UpdateDrawFrame
- bind
- WebGLProgram
- PerspectiveCamera
- WebGLBindingStates
- LineBasicMaterial
- WebXRManager
- GTAMinimapHUD
- WebGLLights
- Line
- MockAudioEngine
- 🎯 SCOPE (What You're Building)
- MissionRecord
- ParticleInstance
- Texture
- PropertyBinding
- Matrix3
- WebGLState
- .setSession
- evaluate
- AGENT 4: Save/Load Persistence System
- RoadWaypoint
- Box2
- Path
- .constructor
- regenerateProceduralCity
- getProgram
- BatchedMesh
- normalize
- Euler
- WebGLPrograms
- Triangle
- WebGLRenderList
- .parseObject
- Plane
- LegendRegistrationEngine
- BuildingInstance
- _bindHudInteractionListeners
- Ray
- arraysEqual
- WebGLMaterials
- AnimationClip
- .dispose
- AudioListener
- WebXRController
- world_wasm_api.cpp
- LightShadow
- QuadraticBezierCurve3
- arraysEqual
- cloneUniforms
- ai_mission_wasm_api.cpp
- WebGLRenderList
- smartphone.js
- AnimationMixer
- OrthographicCamera
- .normalize
- Curve
- initGLContext
- CatmullRomCurve3
- InstancedMesh
- getValueSize
- smartphone.js
- .copy
- WebGLUniforms
- combat_wasm_api.cpp
- FullMapWindow
- constructor
- Line3
- WebGLUniformsGroups
- WebGLCubeMaps
- InterleavedBufferAttribute
- MissionType
- LoadingManager
- PropertyMixer
- EventDispatcher
- VehicleSpec
- WebGLGeometries
- denormalize
- PolyhedronGeometry
- InterleavedBuffer
- .parseObject
- SphericalHarmonics3
- subdivide
- dispose
- WebGLShadowMap
- WasmBuildingOutput
- Skeleton
- WebGLMaterials
- CommodityRecord
- .updateCamera
- loadAndTrace
- PlayerSaveBlob
- .render
- WebGLShadowMap
- WasmNPCOutput
- world_system.js
- AGENT 3: Camera System + UI Menus
- SmartphoneUIState
- addShape
- SpotLight
- at
- image_edge_proc.cpp
- KeyBindings
- QuadraticBezierCurve
- VehicleType
- CurvePath
- Shape
- computeTangents
- CameraFrameOutput
- WebGLUniformsGroups
- init
- Frustum
- render
- WebGLPrograms
- test_gta_minimap_hud.mjs
- GameUIState
- EllipseCurve
- WebGLBufferRenderer
- MeshPhysicalMaterial
- .clamp
- .getContext
- createElementNS
- update
- SplineCurve
- LineCurve
- LineCurve3
- LOD
- .constructor
- intersectObject
- CubicBezierCurve
- generateUVs
- .parse
- toJSON
- .constructor
- Composite
- WebGLClipping
- _points
- SphereGeometry
- WebGLClipping
- AnimationObjectGroup
- Cylindrical
- flatten
- toNonIndexed
- WebGLGeometries
- Sprite
- ref_fs
- CompressedTexture
- createElementNS
- CameraRigType
- _bindClickEventListener
- Output Format
- map-generator-prompt.md
- repomix
- AudioAnalyser
- Data3DTexture
- Grand Theft Argon
- Uniform

## God Nodes (most connected - your core abstractions)
1. `constructor()` - 193 edges
2. `ViceCityWorld` - 116 edges
3. `Vector3` - 114 edges
4. `Vector2` - 89 edges
5. `MiniGamesAndEconomySystem` - 82 edges
6. `VehicleTrafficPoliceSystem` - 72 edges
7. `GameEngineState` - 69 edges
8. `CombatWeaponsSystem` - 69 edges
9. `Object3D` - 68 edges
10. `VFXHudAndAudioSystem` - 68 edges

## Surprising Connections (you probably didn't know these)
- `File 1: `native_engine/include/camera_system.h` [MODIFY]` --references--> `CameraRig`  [INFERRED]
  .agents/agents/camera_ui/agent.md → native_engine/include/engine_types.h
- `File 1: `native_engine/include/camera_system.h` [MODIFY]` --references--> `CameraMode`  [INFERRED]
  .agents/agents/camera_ui/agent.md → native_engine/include/engine_types.h
- `runGeneratorTests()` --calls--> `World3DProceduralGenerator`  [EXTRACTED]
  scratch/test_procedural_generator.mjs → web_play/src/world/procedural_world_generator.js
- `runGeneratorTests()` --calls--> `ProceduralWorldTracer`  [EXTRACTED]
  scratch/test_procedural_generator.mjs → web_play/src/world/procedural_world_tracer.js
- `CombatSystem::DamagePlayer()` --references--> `GameEngineState`  [EXTRACTED]
  native_engine/src/combat_system.cpp → native_engine/include/engine_types.h

## Import Cycles
- None detected.

## Communities (240 total, 89 thin omitted)

### Community 0 - "three.module.js"
Cohesion: 0.01
Nodes (228): _addedEvent, _alignedPosition, AnimationUtils, arrayCacheF32, arrayCacheI32, _axis, _axisDirections, _basePosition (+220 more)

### Community 1 - "bundle.js"
Cohesion: 0.01
Nodes (103): _acquireFromPool(), addCameraShake(), addContour(), addTrauma(), addUniform(), adjustCameraZoom(), adjustZoom(), arrayNeedsUint32() (+95 more)

### Community 2 - "update"
Cohesion: 0.07
Nodes (64): addNotification(), _addPlayerCash(), _addSparks(), _advanceOrCompleteMiniGameStep(), _bindGlobalEvents(), _bindPhoneDOMEvents(), _buildSecretsAndAviationGPSHtml(), _callout() (+56 more)

### Community 3 - "_onChangeCallback"
Cohesion: 0.04
Nodes (57): addGroup(), angleTo(), center(), clamp(), cloneUniforms(), cloneUniformsGroups(), computeBoundingBox(), computeFrenetFrames() (+49 more)

### Community 4 - "_updateNPCs"
Cohesion: 0.05
Nodes (68): addAmmo(), addCash(), _addOutline(), applyExplosionDamageAt(), _buildLockOnReticle(), _buildPlayerRig(), _buildWeaponViewmodels(), _checkEasterEggDiscoveries() (+60 more)

### Community 5 - "VehicleTrafficPoliceSystem"
Cohesion: 0.08
Nodes (11): clamp(), createCabinGlassTexture(), createCelGradientTexture(), createRadialGlowTexture(), createShadowBlobTexture(), lerpAngle(), TRAFFIC_ROSTER, VEHICLE_SPECS (+3 more)

### Community 8 - "addComicOutline"
Cohesion: 0.09
Nodes (63): _addChunkPalm(), _addChunkStuntRamp(), _addColliderFromMesh(), addComicOutline(), _addRooftopDetails(), _addStorefrontAwnings(), _buildAntiliaSkyscraper(), _buildBeachProps() (+55 more)

### Community 9 - "_updatePlayerVehicle"
Cohesion: 0.06
Nodes (62): _addInkOutline(), addWantedHeat(), _buildVehicleMesh(), clamp2(), _clearRoadblocks(), clearWanted(), _createPoliceHelicopter(), createRedXMarker() (+54 more)

### Community 10 - "map_coords.js"
Cohesion: 0.12
Nodes (23): backWorld, brUV, centerUV, pix, roundTrip, route, tlUV, uv (+15 more)

### Community 11 - "AnimationAction"
Cohesion: 0.05
Nodes (22): AnimationAction, GLBufferAttribute, WebGLBindingStates(), bindVertexArrayObject(), createBindingState(), createVertexArrayObject(), deleteVertexArrayObject(), disableUnusedAttributes() (+14 more)

### Community 12 - "CameraSystem"
Cohesion: 0.13
Nodes (11): CameraSystem, DISTANCE_MAX, DISTANCE_MIN, DISTANCE_PRESETS, MAX_BUILDING_CHECKS, MOUSE_SENSITIVITY, PITCH_MAX, PITCH_MIN (+3 more)

### Community 13 - "WebGLProgram"
Cohesion: 0.08
Nodes (25): fetchAttributeLocations(), filterEmptyLine(), generateCubeUVSize(), generateDefines(), generateEnvMapBlendingDefine(), generateEnvMapModeDefine(), generateEnvMapTypeDefine(), generateExtensions() (+17 more)

### Community 16 - "_renderComicHud"
Cohesion: 0.10
Nodes (30): _detectDistrictFromCoords(), _drawAircraftRadarIcon(), _drawBottomLeftRadarMinimap(), _drawBottomRightDistrictAndRadio(), _drawCheckpointRadarIcon(), _drawComicText(), _drawDealerRadarIcon(), _drawFlightHudBadge() (+22 more)

### Community 17 - "WasmVehicleOutput"
Cohesion: 0.08
Nodes (30): WasmVehicle_ApplyForce(), WasmVehicle_Damage(), WasmVehicle_GetAll(), WasmVehicle_GetPlayer(), WasmVehicle_Init(), WasmVehicle_Update(), WasmVehicleInput, dt (+22 more)

### Community 18 - "FileLoader"
Cohesion: 0.06
Nodes (11): AnimationLoader, AudioLoader, BufferGeometryLoader, CompressedTextureLoader, DataTextureLoader, FileLoader, readData(), HttpError (+3 more)

### Community 20 - "economy_wasm_api.cpp"
Cohesion: 0.11
Nodes (26): AudioEvent, radioStation, sfxId, volume, WasmAudio_PopEvents(), WasmAudio_SetRadioStation(), WasmAudio_TriggerSFX(), WasmAudioEventOutput (+18 more)

### Community 21 - "VehicleInstance"
Cohesion: 0.05
Nodes (46): RoadWaypoint, dirX, dirZ, isIntersection, nextCount, nextIndices, posX, posZ (+38 more)

### Community 22 - "height"
Cohesion: 0.28
Nodes (10): height(), lookAt(), scale(), setSize(), teleportPlayer(), translate(), width(), x() (+2 more)

### Community 24 - "ui_system.cpp"
Cohesion: 0.04
Nodes (57): GameEngineState, activeCopsCount, activeMissionIndex, activeVehicleIndex, bustedTimer, calloutColorB, calloutColorG, calloutColorR (+49 more)

### Community 25 - "WasmParticleOutput"
Cohesion: 0.10
Nodes (22): WasmParticleOutput, active, colorA, colorB, colorG, colorR, life, maxLife (+14 more)

### Community 26 - "copy"
Cohesion: 0.13
Nodes (15): add(), attach(), clear(), getWorldDirection(), getWorldPosition(), getWorldQuaternion(), getWorldScale(), localToWorld() (+7 more)

### Community 28 - "_fromTexture"
Cohesion: 0.14
Nodes (21): _allocateTargets(), _applyPMREM(), _blur(), _cleanup(), compileCubemapShader(), compileEquirectangularShader(), _compileMaterial(), _createPlanes() (+13 more)

### Community 29 - "CameraFrameInput"
Cohesion: 0.09
Nodes (22): CameraFrameInput, cameraMode, driftFactor, dt, heading, inVehicle, isAiming, isAircraft (+14 more)

### Community 31 - "getPoint"
Cohesion: 0.11
Nodes (23): CatmullRom(), CubicBezier(), CubicBezierP0(), CubicBezierP1(), CubicBezierP2(), CubicBezierP3(), extractPoints(), getCurveLengths() (+15 more)

### Community 32 - "KeyframeTrack"
Cohesion: 0.06
Nodes (14): BooleanKeyframeTrack, ColorKeyframeTrack, convertArray(), CubicInterpolant, DiscreteInterpolant, Interpolant, isTypedArray(), KeyframeTrack (+6 more)

### Community 33 - "Material"
Cohesion: 0.05
Nodes (13): LineDashedMaterial, Material, extractFromCache(), MeshDepthMaterial, MeshDistanceMaterial, MeshLambertMaterial, MeshMatcapMaterial, MeshNormalMaterial (+5 more)

### Community 34 - "_bindEvents"
Cohesion: 0.07
Nodes (32): applyScenePreset(), _bindEvents(), _buildHudGameState(), calculateGpsRoute(), _clearAllKeys(), clearWaypoint(), close(), findNearestRoadNode() (+24 more)

### Community 35 - "distanceToPoint"
Cohesion: 0.22
Nodes (10): clampPoint(), distanceSqToPoint(), distanceToPoint(), distanceToSphere(), intersectLine(), intersectsLine(), intersectsObject(), intersectsSphere() (+2 more)

### Community 40 - "Color"
Cohesion: 0.07
Nodes (3): Color, hue2rgb(), LinearToSRGB()

### Community 41 - "applyMatrix4"
Cohesion: 0.08
Nodes (34): absarc(), absellipse(), applyAxisAngle(), applyEuler(), applyMatrix4(), applyQuaternion(), arc(), computeBoundingSphere() (+26 more)

### Community 43 - "Float32BufferAttribute"
Cohesion: 0.05
Nodes (19): buildPlane(), BufferGeometry, CircleGeometry, _createPlanes(), generateTorso(), ExtrudeGeometry, Float32BufferAttribute, InstancedBufferGeometry (+11 more)

### Community 44 - "CubicBezierCurve"
Cohesion: 0.18
Nodes (6): CubicBezier(), CubicBezierCurve3, CubicBezierP0(), CubicBezierP1(), CubicBezierP2(), CubicBezierP3()

### Community 45 - "WebGLTextures"
Cohesion: 0.12
Nodes (38): isPowerOfTwo(), onTextureDispose(), WebGLTextures(), createCanvas(), deallocateRenderTarget(), deallocateTexture(), deleteTexture(), filterFallback() (+30 more)

### Community 46 - "test_map_window.mjs"
Cohesion: 0.15
Nodes (11): anchorErrX, anchorErrZ, coords, crossesToWest, highSpeedScale, routeToHaiti, routeToStarfish, stoppedScale (+3 more)

### Community 47 - ".constructor"
Cohesion: 0.30
Nodes (11): applyRadius(), azimuth(), correctSeam(), correctUV(), correctUVs(), generateUVs(), getVertexByIndex(), inclination() (+3 more)

### Community 48 - "WebGLTextures"
Cohesion: 0.12
Nodes (37): floor(), isPowerOfTwo(), WebGLTextures(), createCanvas(), deallocateRenderTarget(), deallocateTexture(), deleteTexture(), filterFallback() (+29 more)

### Community 49 - "CameraRig"
Cohesion: 0.05
Nodes (39): CameraRig, actualDistance, aimTransition, cameraShakeAmount, cameraShakeTime, currentDriftRoll, currentHeadingYaw, currentZoomHeight (+31 more)

### Community 50 - "SaveGameBlob"
Cohesion: 0.08
Nodes (21): SaveGameBlob, commodities, header, missions, player, playTimeSeconds, reserved, weapons (+13 more)

### Community 51 - ".dispose"
Cohesion: 0.08
Nodes (15): WebGLAttributes(), update(), updateBuffer(), WebGLCubeUVMaps(), get(), isCubeTextureComplete(), WebGLMultipleRenderTargets, WebGLObjects() (+7 more)

### Community 53 - "engine_types.h"
Cohesion: 0.09
Nodes (13): MissionState, Active, Briefing, Completed, Failed, Inactive, Vector2D, x (+5 more)

### Community 54 - "BufferAttribute"
Cohesion: 0.06
Nodes (10): BufferAttribute, convertBufferAttribute(), Float64BufferAttribute, Int16BufferAttribute, Int32BufferAttribute, Int8BufferAttribute, Uint16BufferAttribute, Uint32BufferAttribute (+2 more)

### Community 56 - "earcutLinked"
Cohesion: 0.09
Nodes (32): addContour(), compareX(), cureLocalIntersections(), earcutLinked(), eliminateHole(), eliminateHoles(), filterPoints(), findHoleBridge() (+24 more)

### Community 57 - "earcutLinked"
Cohesion: 0.11
Nodes (31): area(), compareX(), cureLocalIntersections(), earcutLinked(), eliminateHole(), eliminateHoles(), equals(), filterPoints() (+23 more)

### Community 58 - "WebGLObjects"
Cohesion: 0.67
Nodes (3): WebGLObjects(), onInstancedMeshDispose(), update()

### Community 61 - "WebGLState"
Cohesion: 0.09
Nodes (11): WebGLState(), DepthBuffer(), disable(), enable(), setBlending(), setCullFace(), setFlipSided(), setMaterial() (+3 more)

### Community 62 - "NPCInstance"
Cohesion: 0.06
Nodes (40): CombatSystem, NPCInstance, active, equippedWeapon, faction, health, isCop, maxHealth (+32 more)

### Community 64 - "BufferGeometry"
Cohesion: 0.15
Nodes (6): CameraHelper, addLine(), addPoint(), copyAttributeData(), EdgesGeometry, setPoint()

### Community 65 - "Mesh"
Cohesion: 0.10
Nodes (13): BoxGeometry, _getBlurShader(), _getCommonVertexShader(), _getCubemapMaterial(), _getEquirectMaterial(), Mesh, PMREMGenerator, RawShaderMaterial (+5 more)

### Community 67 - "WebGLAnimation"
Cohesion: 1.00
Nodes (3): onAnimationFrame(), WebGLAnimation(), onAnimationFrame()

### Community 68 - "UpdateDrawFrame"
Cohesion: 0.08
Nodes (6): AudioVFXSystem, SaveSystem, WorldSystem, EngineInit(), main(), UpdateDrawFrame()

### Community 69 - "bind"
Cohesion: 0.40
Nodes (6): bind(), getValue(), _getValue_unbound(), setOptional(), setValue(), _setValue_unbound()

### Community 70 - "WebGLProgram"
Cohesion: 0.08
Nodes (25): fetchAttributeLocations(), filterEmptyLine(), generateCubeUVSize(), generateDefines(), generateEnvMapBlendingDefine(), generateEnvMapModeDefine(), generateEnvMapTypeDefine(), generateExtensions() (+17 more)

### Community 71 - "PerspectiveCamera"
Cohesion: 0.16
Nodes (3): ArrayCamera, PerspectiveCamera, StereoCamera

### Community 72 - "WebGLBindingStates"
Cohesion: 0.19
Nodes (21): WebGLBindingStates(), bindVertexArrayObject(), createBindingState(), createVertexArrayObject(), deleteVertexArrayObject(), disableUnusedAttributes(), dispose(), enableAttribute() (+13 more)

### Community 73 - "LineBasicMaterial"
Cohesion: 0.08
Nodes (10): AxesHelper, Box3Helper, BoxHelper, DirectionalLightHelper, getBoneList(), GridHelper, LineBasicMaterial, LineSegments (+2 more)

### Community 74 - "WebXRManager"
Cohesion: 0.10
Nodes (11): WebGLAnimation(), onAnimationFrame(), onAnimationFrame(), WebXRManager, onAnimationFrame(), onInputSourcesChange(), onSessionEnd(), onSessionEvent() (+3 more)

### Community 76 - "WebGLLights"
Cohesion: 0.33
Nodes (5): shadowCastingAndTexturingLightsFirst(), ShadowUniformsCache(), UniformsCache(), WebGLLights(), setup()

### Community 77 - "Line"
Cohesion: 0.13
Nodes (4): ArrowHelper, ConeGeometry, CylinderGeometry, Line

### Community 79 - "🎯 SCOPE (What You're Building)"
Cohesion: 0.11
Nodes (17): A. Mode Toggle Input (Main Loop Integration), B. New: DrawPauseMenu() Implementation, B. ThirdPersonLocked Implementation, C. Helper Function: Raycast Occlusion, C. Update native_engine/src/main.cpp Game Loop, File 1: `native_engine/include/camera_system.h` [MODIFY], File 2: `native_engine/src/camera_system.cpp` [MODIFY], File 3: `native_engine/include/ui_system.h` [MODIFY] (+9 more)

### Community 80 - "MissionRecord"
Cohesion: 0.14
Nodes (14): MissionRecord, elapsed, state, targetX, targetZ, timeLimit, type, MissionSystem (+6 more)

### Community 81 - "ParticleInstance"
Cohesion: 0.12
Nodes (21): ParticleInstance, active, colorA, colorB, colorG, colorR, life, maxLife (+13 more)

### Community 82 - "Texture"
Cohesion: 0.07
Nodes (9): CanvasTexture, CubeTexture, DepthTexture, FramebufferTexture, RenderTarget, Source, Texture, VideoTexture (+1 more)

### Community 85 - "WebGLState"
Cohesion: 0.09
Nodes (12): WebGLState(), ColorBuffer(), DepthBuffer(), disable(), enable(), setBlending(), setCullFace(), setFlipSided() (+4 more)

### Community 86 - ".setSession"
Cohesion: 0.60
Nodes (3): onInputSourcesChange(), onSessionEnd(), onSessionEvent()

### Community 87 - "evaluate"
Cohesion: 0.50
Nodes (5): copySampleValue_(), evaluate(), getSettings_(), interpolate_(), intervalChanged_()

### Community 88 - "AGENT 4: Save/Load Persistence System"
Cohesion: 0.08
Nodes (22): A. Platform Detection & Storage Init, AGENT 4: Save/Load Persistence System, B. Checksum Computation (Fletcher16), B. In UpdateDrawFrame() Gameplay Section, C. In UpdateDrawFrame() Pause Menu Section, C. Save Game (Native Desktop), Compile Test, 🚨 CRITICAL NOTES (+14 more)

### Community 89 - "RoadWaypoint"
Cohesion: 0.15
Nodes (9): GenerationParams, gridSpacing, maxBuildingHeight, minBuildingHeight, roadWidth, seed, sidewalkWidth, WorldProcGen (+1 more)

### Community 92 - ".constructor"
Cohesion: 0.09
Nodes (22): WebGLCapabilities(), WebGLExtensions(), checkMaterialsReady(), deallocateMaterial(), getProgram(), getTargetPixelRatio(), getUniformList(), initGLContext() (+14 more)

### Community 93 - "regenerateProceduralCity"
Cohesion: 0.16
Nodes (18): _getChunkBiomeInfo(), getDistrictAt(), getGroundHeight(), getGroundHeightAt(), getHeightAt(), getPlayerChunkCoords(), getSurfacePropertiesAt(), getTileAtWorldSpace() (+10 more)

### Community 94 - "getProgram"
Cohesion: 0.17
Nodes (9): checkMaterialsReady(), getProgram(), getTargetPixelRatio(), getUniformList(), markUniformsLightsNeedsUpdate(), materialNeedsLights(), prepareMaterial(), setProgram() (+1 more)

### Community 96 - "normalize"
Cohesion: 0.14
Nodes (18): applyMatrix3(), applyNormalMatrix(), clampLength(), divideScalar(), length(), multiplyScalar(), normalize(), setComponent() (+10 more)

### Community 98 - "WebGLPrograms"
Cohesion: 0.06
Nodes (13): ascSort(), intersectObject(), Layers, Raycaster, WebGLPrograms(), acquireProgram(), getChannel(), getParameters() (+5 more)

### Community 99 - "Triangle"
Cohesion: 0.12
Nodes (3): checkGeometryIntersection(), checkIntersection(), Triangle

### Community 100 - "WebGLRenderList"
Cohesion: 0.10
Nodes (12): CubicPoly(), init(), shadowCastingAndTexturingLightsFirst(), ShadowUniformsCache(), UniformsCache(), WebGLLights(), setup(), WebGLRenderList() (+4 more)

### Community 101 - ".parseObject"
Cohesion: 0.05
Nodes (11): AmbientLight, DirectionalLight, Fog, FogExp2, HemisphereLight, Light, LightProbe, LineLoop (+3 more)

### Community 103 - "LegendRegistrationEngine"
Cohesion: 0.18
Nodes (3): runGeneratorTests(), LegendRegistrationEngine, RoadNetworkGraphExtractor

### Community 104 - "BuildingInstance"
Cohesion: 0.11
Nodes (17): BuildingInstance, active, districtId, height, maxX, maxZ, minX, minZ (+9 more)

### Community 105 - "_bindHudInteractionListeners"
Cohesion: 0.12
Nodes (21): addCallout(), _bindHudInteractionListeners(), cycleRadioStation(), ensureContext(), _handleTouchEvents(), _initComicHudOverlay(), _initContinuousLoops(), _loadMapImage() (+13 more)

### Community 107 - "arraysEqual"
Cohesion: 0.21
Nodes (19): allocTexUnits(), arraysEqual(), copyArray(), setValueM2(), setValueM3(), setValueM4(), setValueT1Array(), setValueT2DArrayArray() (+11 more)

### Community 108 - "WebGLMaterials"
Cohesion: 0.27
Nodes (16): getUnlitUniformColorSpace(), WebGLMaterials(), refreshFogUniforms(), refreshMaterialUniforms(), refreshTransformUniform(), refreshUniformsCommon(), refreshUniformsDash(), refreshUniformsDistance() (+8 more)

### Community 109 - "AnimationClip"
Cohesion: 0.13
Nodes (7): AnimationClip, flattenJSON(), getKeyframeOrder(), getTrackTypeForValueTypeName(), NumberKeyframeTrack, parseKeyframeTrack(), sortedArray()

### Community 110 - ".dispose"
Cohesion: 0.33
Nodes (5): onContextCreationError(), onContextLost(), onContextRestore(), onXRSessionEnd(), onXRSessionStart()

### Community 111 - "AudioListener"
Cohesion: 0.13
Nodes (4): AudioContext, AudioListener, Clock, now()

### Community 113 - "world_wasm_api.cpp"
Cohesion: 0.18
Nodes (14): WasmWaypointOutput, dirX, dirZ, isIntersection, nextCount, nextIndices, posX, posZ (+6 more)

### Community 114 - "LightShadow"
Cohesion: 0.12
Nodes (3): DirectionalLightShadow, LightShadow, PointLightShadow

### Community 115 - "QuadraticBezierCurve3"
Cohesion: 0.20
Nodes (5): QuadraticBezier(), QuadraticBezierCurve3, QuadraticBezierP0(), QuadraticBezierP1(), QuadraticBezierP2()

### Community 116 - "arraysEqual"
Cohesion: 0.19
Nodes (20): allocTexUnits(), array(), arraysEqual(), copyArray(), setValueM2(), setValueM3(), setValueM4(), setValueT1Array() (+12 more)

### Community 117 - "cloneUniforms"
Cohesion: 0.50
Nodes (3): cloneUniforms(), cloneUniformsGroups(), mergeUniforms()

### Community 118 - "ai_mission_wasm_api.cpp"
Cohesion: 0.17
Nodes (15): WasmMission_Complete(), WasmMission_Fail(), WasmMission_GetAll(), WasmMission_GetState(), WasmMission_Init(), WasmMission_Start(), WasmMissionOutput, activeMissionIndex (+7 more)

### Community 119 - "WebGLRenderList"
Cohesion: 0.38
Nodes (4): WebGLRenderList(), getNextRenderItem(), push(), unshift()

### Community 120 - "smartphone.js"
Cohesion: 0.25
Nodes (11): economy, mockAudio, mockDisplay, st, DEFAULT_BRIDGES, DEFAULT_CITY_BLOCKS, DEFAULT_POIS, RADIO_STATIONS (+3 more)

### Community 126 - "initGLContext"
Cohesion: 0.11
Nodes (11): absNumericalSort(), initGLContext(), numericalSort(), WebGLCapabilities(), WebGLExtensions(), WebGLIndexedBufferRenderer(), renderMultiDraw(), setIndex() (+3 more)

### Community 129 - "getValueSize"
Cohesion: 0.17
Nodes (12): containsPoint(), getBarycoord(), getInterpolation(), getUV(), getValueSize(), InterpolantFactoryMethodDiscrete(), InterpolantFactoryMethodLinear(), InterpolantFactoryMethodSmooth() (+4 more)

### Community 130 - "smartphone.js"
Cohesion: 0.18
Nodes (9): AVIATION_GPS_TARGETS, COMBO_LABELS, COMMODITIES, DEALERS, EASTER_EGG_DEFS, RAMPAGE_DEFS, SMARTPHONE_SVG_ICONS, STASH_SPOTS (+1 more)

### Community 132 - "WebGLUniforms"
Cohesion: 0.12
Nodes (8): addUniform(), getPureArraySetter(), getSingularSetter(), parseUniform(), PureArrayUniform, SingleUniform, StructuredUniform, WebGLUniforms

### Community 133 - "combat_wasm_api.cpp"
Cohesion: 0.09
Nodes (17): WasmCombat_GetNPCs(), WasmCombat_GetProjectiles(), WasmCombat_Init(), WasmCombat_Update(), WasmProjectileOutput, active, damage, fromPlayer (+9 more)

### Community 135 - "constructor"
Cohesion: 0.02
Nodes (28): _build3DWorldMarkers(), _buildFXPools(), _buildWaterAndShorelines(), _buildWeatherParticles(), clone(), constructor(), createCabinGlassTexture(), createCelGradientTexture() (+20 more)

### Community 137 - "WebGLUniformsGroups"
Cohesion: 0.21
Nodes (12): WebGLAttributes(), update(), updateBuffer(), WebGLUniformsGroups(), allocateBindingPointIndex(), createBuffer(), getUniformSize(), hasUniformChanged() (+4 more)

### Community 138 - "WebGLCubeMaps"
Cohesion: 0.33
Nodes (5): WebGLCubeMaps(), get(), mapTextureMapping(), onTextureDispose(), WebGLCubeRenderTarget

### Community 141 - "MissionType"
Cohesion: 0.20
Nodes (10): MissionType, ContrabandCourier, Count, FollowTarget, PursuitEvasion, ReachZone, StuntJump, TaxiFare (+2 more)

### Community 142 - "LoadingManager"
Cohesion: 0.08
Nodes (11): getArrayBuffer(), getInterleavedBuffer(), CubeTextureLoader, loadTexture(), getTypedArray(), ImageLoader, LoadingManager, deserializeImage() (+3 more)

### Community 145 - "VehicleSpec"
Cohesion: 0.13
Nodes (15): VehicleSpec, accel, brake, driftGrip, height, isBoat, isPolice, length (+7 more)

### Community 146 - "WebGLGeometries"
Cohesion: 0.38
Nodes (6): arrayNeedsUint32(), WebGLGeometries(), get(), getWireframeAttribute(), onGeometryDispose(), updateWireframeAttribute()

### Community 148 - "PolyhedronGeometry"
Cohesion: 0.13
Nodes (5): DodecahedronGeometry, IcosahedronGeometry, OctahedronGeometry, PolyhedronGeometry, TetrahedronGeometry

### Community 149 - "InterleavedBuffer"
Cohesion: 0.11
Nodes (3): generateUUID(), InstancedInterleavedBuffer, InterleavedBuffer

### Community 153 - "subdivide"
Cohesion: 0.50
Nodes (4): getVertexByIndex(), pushVertex(), subdivide(), subdivideFace()

### Community 154 - "dispose"
Cohesion: 0.10
Nodes (16): WebGLCubeMaps(), get(), mapTextureMapping(), onTextureDispose(), WebGLCubeUVMaps(), get(), isCubeTextureComplete(), onTextureDispose() (+8 more)

### Community 155 - "WebGLShadowMap"
Cohesion: 0.24
Nodes (11): _createRenderTarget(), floorPowerOfTwo(), renderObject(), renderObjects(), renderScene(), renderTransmissionPass(), WebGLRenderTarget, WebGLShadowMap() (+3 more)

### Community 156 - "WasmBuildingOutput"
Cohesion: 0.14
Nodes (14): WasmBuildingOutput, active, districtId, height, maxX, maxZ, minX, minZ (+6 more)

### Community 158 - "WebGLMaterials"
Cohesion: 0.33
Nodes (14): WebGLMaterials(), refreshMaterialUniforms(), refreshTransformUniform(), refreshUniformsCommon(), refreshUniformsDash(), refreshUniformsDistance(), refreshUniformsLine(), refreshUniformsMatcap() (+6 more)

### Community 159 - "CommodityRecord"
Cohesion: 0.14
Nodes (13): EconomySystem, CommodityRecord, briefcaseQty, flags, marketPrice, vaultQty, EconomySystem::BuyCommodity(), EconomySystem::Init() (+5 more)

### Community 161 - "loadAndTrace"
Cohesion: 0.40
Nodes (6): _classifyPixel(), _initProceduralFallbackGrid(), loadAndTrace(), _loadImage(), traceFromImageData(), uvToWorld()

### Community 162 - "PlayerSaveBlob"
Cohesion: 0.18
Nodes (11): PlayerSaveBlob, armor, cash, currentWeapon, health, padding, posX, posY (+3 more)

### Community 163 - ".render"
Cohesion: 0.15
Nodes (5): WebGLBufferRenderer(), renderMultiDraw(), WebGLIndexedBufferRenderer(), renderMultiDraw(), projectObject()

### Community 164 - "WebGLShadowMap"
Cohesion: 0.17
Nodes (14): deallocateMaterial(), onMaterialDispose(), projectObject(), releaseMaterialProgramReferences(), renderObject(), renderObjects(), renderScene(), renderTransmissionPass() (+6 more)

### Community 165 - "WasmNPCOutput"
Cohesion: 0.18
Nodes (11): WasmNPCOutput, active, faction, health, maxHealth, posX, posY, posZ (+3 more)

### Community 166 - "world_system.js"
Cohesion: 0.24
Nodes (9): WORLD_BOUNDS, PROCEDURAL_GRID_REGISTRY, World3DProceduralGenerator, LANDMARK_RESERVATIONS, MAX_BUILDINGS, TILE_SURFACE_CONFIG, TILE_TYPES, addComicOutline() (+1 more)

### Community 167 - "AGENT 3: Camera System + UI Menus"
Cohesion: 0.20
Nodes (9): AGENT 3: Camera System + UI Menus, Compile Test, 🚨 CRITICAL NOTES, Deliverables, 📦 DELIVERABLES, Functional Tests, 📋 MISSION BRIEFING, ⏰ TIMELINE (+1 more)

### Community 168 - "SmartphoneUIState"
Cohesion: 0.22
Nodes (9): SmartphoneUIState, activeScreen, isDirty, isOpen, lastSyncedCash, lastSyncedHeat, lastSyncedWeapon, notificationsOpen (+1 more)

### Community 169 - "addShape"
Cohesion: 0.31
Nodes (10): addShape(), addUV(), addVertex(), buildLidFaces(), buildSideFaces(), f3(), f4(), getBevelVec() (+2 more)

### Community 171 - "at"
Cohesion: 0.25
Nodes (8): at(), distanceToPlane(), intersectBox(), intersectPlane(), intersectsBox(), intersectSphere(), intersectTriangle(), recast()

### Community 172 - "image_edge_proc.cpp"
Cohesion: 0.27
Nodes (5): ApplySobelFilter(), ImageGrayscale, height, pixels, width

### Community 173 - "KeyBindings"
Cohesion: 0.18
Nodes (11): KeyBindings, keyBackward, keyFire, keyForward, keyHandbrake, keyInteract, keyLeft, keyMenu (+3 more)

### Community 175 - "VehicleType"
Cohesion: 0.18
Nodes (11): VehicleType, Cheetah, Count, CubanHermes, Infernus, KaufmanCab, PoliceCheetah, PoliceCruiser (+3 more)

### Community 178 - "computeTangents"
Cohesion: 0.29
Nodes (6): computeTangents(), computeVertexNormals(), getAttribute(), hasAttribute(), normalizeNormals(), setAttribute()

### Community 179 - "CameraFrameOutput"
Cohesion: 0.12
Nodes (19): CameraFrameOutput, aimTransition, currentHeight, currentYaw, eyeX, eyeY, eyeZ, fovy (+11 more)

### Community 180 - "WebGLUniformsGroups"
Cohesion: 0.33
Nodes (9): WebGLUniformsGroups(), allocateBindingPointIndex(), createBuffer(), getUniformSize(), hasUniformChanged(), onUniformsGroupsDispose(), prepareUniformsGroup(), update() (+1 more)

### Community 181 - "init"
Cohesion: 0.40
Nodes (4): attachWasmModule(), CubicPoly(), init(), registerBuildings()

### Community 184 - "render"
Cohesion: 0.07
Nodes (30): _drawBridges(), _drawCheckpointBlip(), _drawCheckpointIcon(), _drawCityBlocks(), _drawCursorCrosshairs(), _drawDealerIcon(), _drawGasIcon(), _drawGpsRibbon() (+22 more)

### Community 185 - "WebGLPrograms"
Cohesion: 0.24
Nodes (7): WebGLPrograms(), acquireProgram(), getChannel(), getParameters(), getProgramCacheKey(), getProgramCacheKeyBooleans(), getProgramCacheKeyParameters()

### Community 186 - "test_gta_minimap_hud.mjs"
Cohesion: 0.20
Nodes (6): capturedEvents, drawCalls, mockCtx, testGTAMinimapHUD(), runTests(), DEFAULT_MINIMAP_POIS

### Community 187 - "GameUIState"
Cohesion: 0.18
Nodes (11): GameUIState, AudioVideoSettings, ControlRemap, GameOver, Gameplay, MissionBriefing, PauseMenu, PdaEconomy (+3 more)

### Community 194 - "createElementNS"
Cohesion: 0.24
Nodes (10): convertSRGBToLinear(), copySRGBToLinear(), createCanvasElement(), createElementNS(), getDataURL(), load(), onImageError(), onImageLoad() (+2 more)

### Community 195 - "update"
Cohesion: 0.22
Nodes (6): absNumericalSort(), DataArrayTexture, numericalSort(), WebGLArrayRenderTarget, WebGLMorphtargets(), update()

### Community 200 - ".constructor"
Cohesion: 0.31
Nodes (5): TubeGeometry, generateBufferData(), generateIndices(), generateSegment(), generateUVs()

### Community 201 - "intersectObject"
Cohesion: 1.00
Nodes (3): ascSort(), intersectObject(), intersectObjects()

### Community 203 - "generateUVs"
Cohesion: 0.40
Nodes (6): azimuth(), correctSeam(), correctUV(), correctUVs(), generateUVs(), inclination()

### Community 205 - "toJSON"
Cohesion: 0.25
Nodes (6): convertArray(), getHex(), getHexString(), serializeImage(), toArray(), toJSON()

### Community 206 - ".constructor"
Cohesion: 0.11
Nodes (5): CubeCamera, HemisphereLightHelper, MeshBasicMaterial, PlaneHelper, SpotLightHelper

### Community 209 - "WebGLClipping"
Cohesion: 0.39
Nodes (3): WebGLClipping(), projectPlanes(), resetGlobalState()

### Community 214 - "WebGLClipping"
Cohesion: 0.39
Nodes (3): WebGLClipping(), projectPlanes(), resetGlobalState()

### Community 217 - "flatten"
Cohesion: 0.29
Nodes (7): flatten(), setValueM2Array(), setValueM3Array(), setValueM4Array(), setValueV2fArray(), setValueV3fArray(), setValueV4fArray()

### Community 221 - "WebGLGeometries"
Cohesion: 0.47
Nodes (5): WebGLGeometries(), get(), getWireframeAttribute(), onGeometryDispose(), updateWireframeAttribute()

### Community 224 - "ref_fs"
Cohesion: 0.05
Nodes (17): content, content, stats, content, content, content, content, content (+9 more)

### Community 226 - "CompressedTexture"
Cohesion: 0.33
Nodes (3): CompressedArrayTexture, CompressedCubeTexture, CompressedTexture

### Community 228 - "createElementNS"
Cohesion: 0.19
Nodes (8): createCanvasElement(), createElementNS(), onImageError(), onImageLoad(), removeEventListeners(), ImageUtils, serializeImage(), SRGBToLinear()

### Community 229 - "CameraRigType"
Cohesion: 0.67
Nodes (3): CameraRigType, CombatAim, Normal

### Community 235 - "Output Format"
Cohesion: 0.40
Nodes (4): 1. Mesh File (.obj recommended), 2. CSV Grid Map, Input Format, Output Format

### Community 236 - "map-generator-prompt.md"
Cohesion: 0.40
Nodes (4): 1. SOFTWARE PREREQUISITES (The Environment Blueprint), 2. CORE WORKFLOW REQUIREMENTS, 3. VISUAL SUCCESS & CLEANING GUIDELINES (Blender Script Design), 4. OUTPUT GENERATION

### Community 241 - "repomix"
Cohesion: 0.67
Nodes (3): repomix, dependencies, repomix@^1.18.1

### Community 246 - "Grand Theft Argon"
Cohesion: 0.50
Nodes (3): Grand Theft Argon, How to run, What it does

## Knowledge Gaps
- **420 isolated node(s):** `dt`, `posX`, `posY`, `posZ`, `velX` (+415 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2148 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **89 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `constructor()` connect `constructor` to `bundle.js`, `update`, `_onChangeCallback`, `_updateNPCs`, `addComicOutline`, `_updatePlayerVehicle`, `height`, `.clear`, `subdivide`, `copy`, `_fromTexture`, `.updateCamera`, `loadAndTrace`, `_bindEvents`, `WebGLShadowMap`, `applyMatrix4`, `WebGLTextures`, `computeTangents`, `MeshPhysicalMaterial`, `.getContext`, `createElementNS`, `WebGLAnimation`, `generateUVs`, `toJSON`, `.setSession`, `regenerateProceduralCity`, `getProgram`, `_bindClickEventListener`, `_bindHudInteractionListeners`, `.dispose`, `arraysEqual`, `initGLContext`?**
  _High betweenness centrality (0.232) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `constructor()` (e.g. with `.anisotropy()` and `arc()`) actually correct?**
  _`constructor()` has 16 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dt`, `posX`, `posY` to the rest of the system?**
  _420 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `three.module.js` be split into smaller, more focused modules?**
  _Cohesion score 0.007325812873258129 - nodes in this community are weakly interconnected._
- **Why does `MeshPhysicalMaterial` connect `MeshPhysicalMaterial` to `three.module.js`, `.clamp`?**
  _High betweenness centrality (0.226) - this node is a cross-community bridge._
- **Should `bundle.js` be split into smaller, more focused modules?**
  _Cohesion score 0.006268235819687007 - nodes in this community are weakly interconnected._
- **Why does `v()` connect `addShape` to `map_coords.js`, `height`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._