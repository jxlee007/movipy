# Graph Report - MVP  (2026-10-26)

## Corpus Check
- 50 files · ~498,538 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: .xml 4, (none) 1, .zip 1)

## Summary
- 5060 nodes · 9569 edges · 227 communities (149 shown, 78 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 778 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1196fadd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- three.module.js
- bundle.js
- update
- _onChangeCallback
- _updateNPCs
- ViceCityWorld
- Vector3
- VehicleTrafficPoliceSystem
- addComicOutline
- _updatePlayerVehicle
- GameEngineState
- AnimationAction
- WasmEngineBridge
- WebGLProgram
- MiniGamesAndEconomySystem
- CombatWeaponsSystem
- _renderComicHud
- WasmVehicleOutput
- normalize
- Vector2
- economy_wasm_api.cpp
- VehicleInstance
- height
- Object3D
- ui_system.cpp
- InstancedMesh
- updateWorldMatrix
- VFXHudAndAudioSystem
- _fromTexture
- CameraFrameInput
- .applyScenePreset
- getPoint
- KeyframeTrack
- Material
- _bindEvents
- distanceToPoint
- Sphere
- FileLoader
- Vector4
- Audio
- Color
- applyMatrix4
- CameraFrameOutput
- .setAttribute
- CubicBezierCurve
- WebGLTextures
- PropertyMixer
- CubeTexture
- WebGLTextures
- CameraRig
- SaveGameBlob
- .dispose
- WebGLRenderer
- engine_types.h
- BufferAttribute
- MissionState
- earcutLinked
- earcutLinked
- initGLContext
- Matrix4
- Quaternion
- WebGLState
- NPCInstance
- Box3
- BufferGeometry
- Mesh
- CameraSystem
- WebGLAnimation
- UpdateDrawFrame
- bind
- WebGLProgram
- PerspectiveCamera
- toJSON
- LineSegments
- WebXRManager
- Interpolant
- WebGLLights
- Line
- AGENT 3: Camera System + UI Menus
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
- EllipseCurve
- getProgram
- BatchedMesh
- WebGLPrograms
- Euler
- Layers
- Triangle
- WebGLRenderList
- Light
- Plane
- WebGLShaderCache
- BuildingInstance
- _bindHudInteractionListeners
- Ray
- arraysEqual
- .parseObject
- AnimationClip
- camera_system.cpp
- AudioListener
- WebXRController
- CameraMode
- LightShadow
- QuadraticBezierCurve3
- arraysEqual
- .add
- ai_mission_wasm_api.cpp
- WebGLRenderList
- main.js
- AnimationMixer
- PerspectiveCamera
- Loader
- .normalize
- Curve
- .constructor
- CatmullRomCurve3
- .update
- getValueSize
- CameraRigType
- .parseImages
- WebGLUniforms
- generateUVs
- addShape
- constructor
- WebGLCubeMaps
- WebGLUniformsGroups
- ObjectLoader
- InterleavedBufferAttribute
- MissionType
- LinearInterpolant
- Sprite
- EventDispatcher
- VehicleSpec
- WebGLGeometries
- denormalize
- PolyhedronGeometry
- InterleavedBuffer
- LoadingManager
- SphericalHarmonics3
- disable
- camera_wasm_api.cpp
- SpotLight
- WebGLShadowMap
- WebGLMaterials
- _getChunkBiomeInfo
- WebGLMaterials
- CommodityRecord
- CubicBezierCurve
- .lerp
- Line3
- .render
- WebGLShadowMap
- euclideanModulo
- at
- EventDispatcher
- .constructor
- computeTangents
- CubicInterpolant
- WebGLLights
- image_edge_proc.cpp
- KeyBindings
- PlayerSaveBlob
- VehicleType
- CurvePath
- Shape
- regenerateProceduralCity
- WebGLUniformsGroups
- ExtrudeGeometry
- InstancedBufferGeometry
- QuaternionLinearInterpolant
- WebGLIndexedBufferRenderer
- WebGLPrograms
- _buildRoadNetworkAndBridges
- GameUIState
- LoaderUtils
- MeshPhysicalMaterial
- .clamp
- MeshLambertMaterial
- toNonIndexed
- createElementNS
- update
- SplineCurve
- LineCurve
- LineCurve3
- LOD
- .constructor
- intersectObject
- Composite
- .parse
- WebGLClipping
- WebGLClipping
- AnimationObjectGroup
- Cylindrical
- flatten
- WebGLGeometries
- server.js
- CompressedTexture
- createElementNS
- InstancedInterleavedBuffer
- Output Format
- map-generator-prompt.md
- repomix
- AudioAnalyser
- cloneUniforms
- Data3DTexture
- _points
- Grand Theft Argon
- Uniform

## God Nodes (most connected - your core abstractions)
1. `constructor()` - 192 edges
2. `Vector3` - 114 edges
3. `ViceCityWorld` - 91 edges
4. `Vector2` - 89 edges
5. `VehicleTrafficPoliceSystem` - 69 edges
6. `Object3D` - 68 edges
7. `GameEngineState` - 66 edges
8. `CombatWeaponsSystem` - 66 edges
9. `BufferGeometry` - 64 edges
10. `Vector4` - 63 edges

## Surprising Connections (you probably didn't know these)
- `File 1: `native_engine/include/camera_system.h` [MODIFY]` --references--> `CameraMode`  [INFERRED]
  .agents/agents/camera_ui/agent.md → native_engine/include/engine_types.h
- `File 1: `native_engine/include/camera_system.h` [MODIFY]` --references--> `CameraRig`  [INFERRED]
  .agents/agents/camera_ui/agent.md → native_engine/include/engine_types.h
- `lookAt()` --indirect_call--> `v()`  [INFERRED]
  web_play/bundle.js → web_play/assets/vendor/three.module.js
- `CameraSystem::AddTrauma()` --references--> `CameraRig`  [EXTRACTED]
  native_engine/src/camera_system.cpp → native_engine/include/engine_types.h
- `CameraSystem::AdjustZoom()` --references--> `CameraRig`  [EXTRACTED]
  native_engine/src/camera_system.cpp → native_engine/include/engine_types.h

## Import Cycles
- None detected.

## Communities (227 total, 78 thin omitted)

### Community 0 - "three.module.js"
Cohesion: 0.01
Nodes (225): _addedEvent, _alignedPosition, AnimationUtils, arrayCacheF32, arrayCacheI32, _axis, _axisDirections, _basePosition (+217 more)

### Community 1 - "bundle.js"
Cohesion: 0.01
Nodes (83): _acquireFromPool(), addAmmo(), addCash(), addContour(), addUniform(), arrayNeedsUint32(), attachWasmModule(), checkGeometryIntersection() (+75 more)

### Community 2 - "update"
Cohesion: 0.09
Nodes (50): _addPlayerCash(), _addSparks(), _advanceOrCompleteMiniGameStep(), _bindGlobalEvents(), _buildSecretsAndAviationGPSHtml(), _callout(), cancelActiveMiniGame(), _checkEasterEggDiscoveries() (+42 more)

### Community 3 - "_onChangeCallback"
Cohesion: 0.05
Nodes (43): addGroup(), angleTo(), center(), cloneUniforms(), cloneUniformsGroups(), computeBoundingBox(), conjugate(), copy() (+35 more)

### Community 4 - "_updateNPCs"
Cohesion: 0.10
Nodes (38): _addOutline(), applyExplosionDamageAt(), _buildLockOnReticle(), _buildPlayerRig(), _buildWeaponViewmodels(), _createNPC(), _damageNPC(), damagePlayer() (+30 more)

### Community 6 - "Vector3"
Cohesion: 0.04
Nodes (3): buildPlane(), generateTorso(), Vector3

### Community 7 - "VehicleTrafficPoliceSystem"
Cohesion: 0.10
Nodes (5): clamp(), lerpAngle(), VehicleTrafficPoliceSystem, vehicle, wrapAngle()

### Community 8 - "addComicOutline"
Cohesion: 0.15
Nodes (38): _addChunkPalm(), _addChunkStuntRamp(), addComicOutline(), _addRooftopDetails(), _addStorefrontAwnings(), _buildBeachProps(), _buildEasterEggs(), _buildExpandedCityLandmarks() (+30 more)

### Community 9 - "_updatePlayerVehicle"
Cohesion: 0.04
Nodes (81): _addInkOutline(), addWantedHeat(), _buildVehicleMesh(), clamp2(), _clearRoadblocks(), clearWanted(), clearWaypoint(), connect() (+73 more)

### Community 10 - "GameEngineState"
Cohesion: 0.05
Nodes (37): GameEngineState, activeCopsCount, activeMissionIndex, activeVehicleIndex, bustedTimer, calloutColorB, calloutColorG, calloutColorR (+29 more)

### Community 11 - "AnimationAction"
Cohesion: 0.05
Nodes (21): AnimationAction, GLBufferAttribute, WebGLBindingStates(), bindVertexArrayObject(), createBindingState(), createVertexArrayObject(), deleteVertexArrayObject(), disableUnusedAttributes() (+13 more)

### Community 13 - "WebGLProgram"
Cohesion: 0.08
Nodes (25): fetchAttributeLocations(), filterEmptyLine(), generateCubeUVSize(), generateDefines(), generateEnvMapBlendingDefine(), generateEnvMapModeDefine(), generateEnvMapTypeDefine(), generateExtensions() (+17 more)

### Community 16 - "_renderComicHud"
Cohesion: 0.12
Nodes (28): _detectDistrictFromCoords(), _drawAircraftRadarIcon(), _drawBottomLeftRadarMinimap(), _drawBottomRightDistrictAndRadio(), _drawComicText(), _drawDealerRadarIcon(), _drawFlightHudBadge(), _drawFloatingSpeechBubbles() (+20 more)

### Community 17 - "WasmVehicleOutput"
Cohesion: 0.08
Nodes (30): WasmVehicle_ApplyForce(), WasmVehicle_Damage(), WasmVehicle_GetAll(), WasmVehicle_GetPlayer(), WasmVehicle_Init(), WasmVehicle_Update(), WasmVehicleInput, dt (+22 more)

### Community 18 - "normalize"
Cohesion: 0.14
Nodes (18): applyMatrix3(), applyNormalMatrix(), clampLength(), divideScalar(), length(), multiplyScalar(), normalize(), setComponent() (+10 more)

### Community 20 - "economy_wasm_api.cpp"
Cohesion: 0.11
Nodes (26): AudioEvent, radioStation, sfxId, volume, WasmAudio_PopEvents(), WasmAudio_SetRadioStation(), WasmAudio_TriggerSFX(), WasmAudioEventOutput (+18 more)

### Community 21 - "VehicleInstance"
Cohesion: 0.06
Nodes (37): VehicleInstance, active, aiSteerBias, currentWaypointIndex, driftAngle, driftTimer, forwardSpeed, health (+29 more)

### Community 22 - "height"
Cohesion: 0.29
Nodes (9): height(), lookAt(), scale(), setSize(), translate(), width(), x(), y() (+1 more)

### Community 24 - "ui_system.cpp"
Cohesion: 0.05
Nodes (30): EconomySystem, SmartphoneUIState, activeScreen, isDirty, isOpen, lastSyncedCash, lastSyncedHeat, lastSyncedWeapon (+22 more)

### Community 26 - "updateWorldMatrix"
Cohesion: 0.15
Nodes (13): add(), attach(), clear(), getWorldDirection(), getWorldPosition(), getWorldQuaternion(), getWorldScale(), localToWorld() (+5 more)

### Community 27 - "VFXHudAndAudioSystem"
Cohesion: 0.05
Nodes (9): DEFAULT_BRIDGES, DEFAULT_CITY_BLOCKS, DEFAULT_POIS, RADIO_STATIONS, VFXHudAndAudioSystem, ViceAudioEngine, VOICE_CATEGORY_POOLS, VOICE_CLIPS (+1 more)

### Community 28 - "_fromTexture"
Cohesion: 0.14
Nodes (21): _allocateTargets(), _applyPMREM(), _blur(), _cleanup(), compileCubemapShader(), compileEquirectangularShader(), _compileMaterial(), _createPlanes() (+13 more)

### Community 29 - "CameraFrameInput"
Cohesion: 0.09
Nodes (22): CameraFrameInput, cameraMode, driftFactor, dt, heading, inVehicle, isAiming, isAircraft (+14 more)

### Community 31 - "getPoint"
Cohesion: 0.11
Nodes (24): CatmullRom(), computeFrenetFrames(), CubicBezier(), CubicBezierP0(), CubicBezierP1(), CubicBezierP2(), CubicBezierP3(), extractPoints() (+16 more)

### Community 32 - "KeyframeTrack"
Cohesion: 0.17
Nodes (6): BooleanKeyframeTrack, ColorKeyframeTrack, isTypedArray(), KeyframeTrack, StringKeyframeTrack, VectorKeyframeTrack

### Community 33 - "Material"
Cohesion: 0.06
Nodes (11): LineDashedMaterial, Material, MeshDepthMaterial, MeshDistanceMaterial, MeshMatcapMaterial, MeshNormalMaterial, MeshPhongMaterial, MeshToonMaterial (+3 more)

### Community 34 - "_bindEvents"
Cohesion: 0.22
Nodes (11): applyScenePreset(), _bindEvents(), _buildHudGameState(), _clearAllKeys(), _handleContextualInteract(), _loop(), _quickBoardOrSummonAircraft(), step() (+3 more)

### Community 35 - "distanceToPoint"
Cohesion: 0.22
Nodes (10): clampPoint(), distanceSqToPoint(), distanceToPoint(), distanceToSphere(), intersectLine(), intersectsLine(), intersectsObject(), intersectsSphere() (+2 more)

### Community 37 - "FileLoader"
Cohesion: 0.12
Nodes (6): AnimationLoader, BufferGeometryLoader, DataTextureLoader, FileLoader, readData(), HttpError

### Community 40 - "Color"
Cohesion: 0.07
Nodes (3): Color, hue2rgb(), LinearToSRGB()

### Community 41 - "applyMatrix4"
Cohesion: 0.07
Nodes (36): absarc(), absellipse(), applyAxisAngle(), applyEuler(), applyMatrix4(), applyQuaternion(), arc(), computeBoundingSphere() (+28 more)

### Community 42 - "CameraFrameOutput"
Cohesion: 0.17
Nodes (12): CameraFrameOutput, aimTransition, currentHeight, currentYaw, eyeX, eyeY, eyeZ, fovy (+4 more)

### Community 43 - ".setAttribute"
Cohesion: 0.06
Nodes (15): BufferGeometry, CircleGeometry, _createPlanes(), Float32BufferAttribute, getBoneList(), isUniqueEdge(), LatheGeometry, LineBasicMaterial (+7 more)

### Community 44 - "CubicBezierCurve"
Cohesion: 0.18
Nodes (6): CubicBezier(), CubicBezierCurve3, CubicBezierP0(), CubicBezierP1(), CubicBezierP2(), CubicBezierP3()

### Community 45 - "WebGLTextures"
Cohesion: 0.12
Nodes (38): isPowerOfTwo(), onTextureDispose(), WebGLTextures(), createCanvas(), deallocateRenderTarget(), deallocateTexture(), deleteTexture(), filterFallback() (+30 more)

### Community 48 - "WebGLTextures"
Cohesion: 0.14
Nodes (33): floor(), isPowerOfTwo(), WebGLTextures(), createCanvas(), deallocateRenderTarget(), filterFallback(), generateMipmap(), getInternalFormat() (+25 more)

### Community 49 - "CameraRig"
Cohesion: 0.06
Nodes (34): CameraRig, actualDistance, aimTransition, cameraShakeAmount, cameraShakeTime, currentDriftRoll, currentHeadingYaw, currentZoomHeight (+26 more)

### Community 50 - "SaveGameBlob"
Cohesion: 0.07
Nodes (22): SaveGameBlob, commodities, header, missions, player, playTimeSeconds, reserved, weapons (+14 more)

### Community 51 - ".dispose"
Cohesion: 0.11
Nodes (13): WebGLCubeMaps(), get(), mapTextureMapping(), WebGLCubeUVMaps(), get(), isCubeTextureComplete(), onTextureDispose(), WebGLMultipleRenderTargets (+5 more)

### Community 53 - "engine_types.h"
Cohesion: 0.12
Nodes (7): Vector2D, x, y, Vector3D, x, y, z

### Community 54 - "BufferAttribute"
Cohesion: 0.06
Nodes (10): BufferAttribute, convertBufferAttribute(), Float64BufferAttribute, Int16BufferAttribute, Int32BufferAttribute, Int8BufferAttribute, Uint16BufferAttribute, Uint32BufferAttribute (+2 more)

### Community 55 - "MissionState"
Cohesion: 0.33
Nodes (6): MissionState, Active, Briefing, Completed, Failed, Inactive

### Community 56 - "earcutLinked"
Cohesion: 0.09
Nodes (32): addContour(), compareX(), cureLocalIntersections(), earcutLinked(), eliminateHole(), eliminateHoles(), filterPoints(), findHoleBridge() (+24 more)

### Community 57 - "earcutLinked"
Cohesion: 0.11
Nodes (31): area(), compareX(), cureLocalIntersections(), earcutLinked(), eliminateHole(), eliminateHoles(), equals(), filterPoints() (+23 more)

### Community 58 - "initGLContext"
Cohesion: 0.12
Nodes (14): initGLContext(), WebGLCapabilities(), WebGLCubeUVMaps(), get(), isCubeTextureComplete(), WebGLExtensions(), WebGLObjects(), onInstancedMeshDispose() (+6 more)

### Community 59 - "Matrix4"
Cohesion: 0.05
Nodes (4): Bone, extractFromCache(), Matrix4, Skeleton

### Community 61 - "WebGLState"
Cohesion: 0.06
Nodes (32): WebGLBindingStates(), bindVertexArrayObject(), createBindingState(), createVertexArrayObject(), deleteVertexArrayObject(), disableUnusedAttributes(), dispose(), enableAttribute() (+24 more)

### Community 62 - "NPCInstance"
Cohesion: 0.07
Nodes (29): NPCInstance, active, equippedWeapon, health, isCop, posX, posY, posZ (+21 more)

### Community 64 - "BufferGeometry"
Cohesion: 0.15
Nodes (6): CameraHelper, addLine(), addPoint(), copyAttributeData(), EdgesGeometry, setPoint()

### Community 65 - "Mesh"
Cohesion: 0.12
Nodes (10): _createRenderTarget(), _getBlurShader(), _getCommonVertexShader(), _getCubemapMaterial(), _getEquirectMaterial(), Mesh, PMREMGenerator, RawShaderMaterial (+2 more)

### Community 66 - "CameraSystem"
Cohesion: 0.14
Nodes (11): CameraSystem, DISTANCE_MAX, DISTANCE_MIN, DISTANCE_PRESETS, MAX_BUILDING_CHECKS, MOUSE_SENSITIVITY, PITCH_MAX, PITCH_MIN (+3 more)

### Community 67 - "WebGLAnimation"
Cohesion: 1.00
Nodes (3): onAnimationFrame(), WebGLAnimation(), onAnimationFrame()

### Community 68 - "UpdateDrawFrame"
Cohesion: 0.08
Nodes (6): AudioVFXSystem, CombatSystem, WorldSystem, EngineInit(), main(), UpdateDrawFrame()

### Community 69 - "bind"
Cohesion: 0.40
Nodes (6): bind(), getValue(), _getValue_unbound(), setOptional(), setValue(), _setValue_unbound()

### Community 70 - "WebGLProgram"
Cohesion: 0.08
Nodes (25): fetchAttributeLocations(), filterEmptyLine(), generateCubeUVSize(), generateDefines(), generateEnvMapBlendingDefine(), generateEnvMapModeDefine(), generateEnvMapTypeDefine(), generateExtensions() (+17 more)

### Community 71 - "PerspectiveCamera"
Cohesion: 0.15
Nodes (4): ArrayCamera, PerspectiveCamera, StereoCamera, onAnimationFrame()

### Community 72 - "toJSON"
Cohesion: 0.09
Nodes (21): clamp(), clone(), convertArray(), damp(), euclideanModulo(), generateUUID(), getHex(), getHexString() (+13 more)

### Community 73 - "LineSegments"
Cohesion: 0.14
Nodes (6): AxesHelper, Box3Helper, GridHelper, LineSegments, PolarGridHelper, SkeletonHelper

### Community 74 - "WebXRManager"
Cohesion: 0.12
Nodes (10): WebGLAnimation(), onAnimationFrame(), onAnimationFrame(), WebXRManager, onInputSourcesChange(), onSessionEnd(), onSessionEvent(), setProjectionFromUnion() (+2 more)

### Community 76 - "WebGLLights"
Cohesion: 0.33
Nodes (5): shadowCastingAndTexturingLightsFirst(), ShadowUniformsCache(), UniformsCache(), WebGLLights(), setup()

### Community 77 - "Line"
Cohesion: 0.10
Nodes (6): ArrowHelper, ConeGeometry, CylinderGeometry, DirectionalLightHelper, Line, PlaneHelper

### Community 78 - "AGENT 3: Camera System + UI Menus"
Cohesion: 0.20
Nodes (9): AGENT 3: Camera System + UI Menus, Compile Test, 🚨 CRITICAL NOTES, Deliverables, 📦 DELIVERABLES, Functional Tests, 📋 MISSION BRIEFING, ⏰ TIMELINE (+1 more)

### Community 79 - "🎯 SCOPE (What You're Building)"
Cohesion: 0.18
Nodes (10): A. Mode Toggle Input (Main Loop Integration), B. New: DrawPauseMenu() Implementation, B. ThirdPersonLocked Implementation, C. Helper Function: Raycast Occlusion, C. Update native_engine/src/main.cpp Game Loop, File 1: `native_engine/include/camera_system.h` [MODIFY], File 2: `native_engine/src/camera_system.cpp` [MODIFY], File 3: `native_engine/include/ui_system.h` [MODIFY] (+2 more)

### Community 80 - "MissionRecord"
Cohesion: 0.16
Nodes (14): MissionRecord, elapsed, state, targetX, targetZ, timeLimit, type, MissionSystem (+6 more)

### Community 81 - "ParticleInstance"
Cohesion: 0.12
Nodes (21): ParticleInstance, active, colorA, colorB, colorG, colorR, life, maxLife (+13 more)

### Community 82 - "Texture"
Cohesion: 0.09
Nodes (6): CanvasTexture, DepthTexture, FramebufferTexture, Texture, VideoTexture, warnOnce()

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
Cohesion: 0.09
Nodes (18): RoadWaypoint, dirX, dirZ, isIntersection, nextCount, nextIndices, posX, posZ (+10 more)

### Community 91 - "Path"
Cohesion: 0.13
Nodes (3): CapsuleGeometry, Path, ShapePath

### Community 92 - ".constructor"
Cohesion: 0.15
Nodes (16): checkMaterialsReady(), deallocateMaterial(), getProgram(), getTargetPixelRatio(), getUniformList(), markUniformsLightsNeedsUpdate(), materialNeedsLights(), onContextCreationError() (+8 more)

### Community 94 - "getProgram"
Cohesion: 0.17
Nodes (9): checkMaterialsReady(), getProgram(), getTargetPixelRatio(), getUniformList(), markUniformsLightsNeedsUpdate(), materialNeedsLights(), prepareMaterial(), setProgram() (+1 more)

### Community 96 - "WebGLPrograms"
Cohesion: 0.24
Nodes (7): WebGLPrograms(), acquireProgram(), getChannel(), getParameters(), getProgramCacheKey(), getProgramCacheKeyBooleans(), getProgramCacheKeyParameters()

### Community 98 - "Layers"
Cohesion: 0.12
Nodes (4): ascSort(), intersectObject(), Layers, Raycaster

### Community 99 - "Triangle"
Cohesion: 0.12
Nodes (3): checkGeometryIntersection(), checkIntersection(), Triangle

### Community 100 - "WebGLRenderList"
Cohesion: 0.15
Nodes (7): CubicPoly(), init(), WebGLRenderList(), getNextRenderItem(), push(), unshift(), WebGLRenderState()

### Community 101 - "Light"
Cohesion: 0.10
Nodes (5): DirectionalLight, HemisphereLight, Light, LightProbe, RectAreaLight

### Community 104 - "BuildingInstance"
Cohesion: 0.11
Nodes (17): BuildingInstance, active, districtId, height, maxX, maxZ, minX, minZ (+9 more)

### Community 105 - "_bindHudInteractionListeners"
Cohesion: 0.12
Nodes (21): addCallout(), _bindHudInteractionListeners(), cycleRadioStation(), ensureContext(), _handleTouchEvents(), _initComicHudOverlay(), _initContinuousLoops(), _makeRadioDistortionCurve() (+13 more)

### Community 107 - "arraysEqual"
Cohesion: 0.21
Nodes (19): allocTexUnits(), arraysEqual(), copyArray(), setValueM2(), setValueM3(), setValueM4(), setValueT1Array(), setValueT2DArrayArray() (+11 more)

### Community 108 - ".parseObject"
Cohesion: 0.11
Nodes (5): AmbientLight, Fog, FogExp2, LineLoop, Scene

### Community 109 - "AnimationClip"
Cohesion: 0.11
Nodes (9): AnimationClip, convertArray(), flattenJSON(), getKeyframeOrder(), getTrackTypeForValueTypeName(), NumberKeyframeTrack, parseKeyframeTrack(), sortedArray() (+1 more)

### Community 110 - "camera_system.cpp"
Cohesion: 0.25
Nodes (5): CameraSystem::AddTrauma(), CameraSystem::AdjustZoom(), CameraSystem::CycleDistance(), CameraSystem::CycleMode(), CameraSystem::Init()

### Community 111 - "AudioListener"
Cohesion: 0.13
Nodes (4): AudioContext, AudioListener, Clock, now()

### Community 113 - "CameraMode"
Cohesion: 0.29
Nodes (7): CameraMode, ChinatownHigh, CinematicAngled, StreetChase, ThirdPersonLocked, ThirdPersonOrbit, CameraSystem::SetMode()

### Community 114 - "LightShadow"
Cohesion: 0.07
Nodes (5): DirectionalLightShadow, Frustum, LightShadow, PointLight, PointLightShadow

### Community 115 - "QuadraticBezierCurve3"
Cohesion: 0.12
Nodes (6): QuadraticBezier(), QuadraticBezierCurve, QuadraticBezierCurve3, QuadraticBezierP0(), QuadraticBezierP1(), QuadraticBezierP2()

### Community 116 - "arraysEqual"
Cohesion: 0.19
Nodes (20): allocTexUnits(), array(), arraysEqual(), copyArray(), setValueM2(), setValueM3(), setValueM4(), setValueT1Array() (+12 more)

### Community 117 - ".add"
Cohesion: 0.13
Nodes (7): BoxGeometry, CubeCamera, PlaneGeometry, SpotLightHelper, WebGLBackground(), render(), setClear()

### Community 118 - "ai_mission_wasm_api.cpp"
Cohesion: 0.17
Nodes (15): WasmMission_Complete(), WasmMission_Fail(), WasmMission_GetAll(), WasmMission_GetState(), WasmMission_Init(), WasmMission_Start(), WasmMissionOutput, activeMissionIndex (+7 more)

### Community 119 - "WebGLRenderList"
Cohesion: 0.13
Nodes (8): CubicPoly(), init(), WebGLRenderList(), getNextRenderItem(), push(), unshift(), get(), WebGLRenderState()

### Community 120 - "main.js"
Cohesion: 0.12
Nodes (14): AVIATION_GPS_TARGETS, COMBO_LABELS, COMMODITIES, DEALERS, EASTER_EGG_DEFS, RAMPAGE_DEFS, STASH_SPOTS, TIKI_PACKAGE_DEFS (+6 more)

### Community 122 - "PerspectiveCamera"
Cohesion: 0.11
Nodes (3): Camera, OrthographicCamera, SkinnedMesh

### Community 123 - "Loader"
Cohesion: 0.08
Nodes (8): AudioLoader, CompressedTextureLoader, CubeTextureLoader, loadTexture(), ImageBitmapLoader, ImageLoader, Loader, TextureLoader

### Community 126 - ".constructor"
Cohesion: 0.16
Nodes (4): HemisphereLightHelper, MeshBasicMaterial, PointLightHelper, SphereGeometry

### Community 128 - ".update"
Cohesion: 0.20
Nodes (5): BoxHelper, WebGLInfo(), WebGLObjects(), onInstancedMeshDispose(), update()

### Community 129 - "getValueSize"
Cohesion: 0.17
Nodes (12): containsPoint(), getBarycoord(), getInterpolation(), getUV(), getValueSize(), InterpolantFactoryMethodDiscrete(), InterpolantFactoryMethodLinear(), InterpolantFactoryMethodSmooth() (+4 more)

### Community 130 - "CameraRigType"
Cohesion: 0.67
Nodes (3): CameraRigType, CombatAim, Normal

### Community 131 - ".parseImages"
Cohesion: 0.22
Nodes (7): getArrayBuffer(), getInterleavedBuffer(), getTypedArray(), deserializeImage(), loadImage(), deserializeImage(), Source

### Community 132 - "WebGLUniforms"
Cohesion: 0.12
Nodes (8): addUniform(), getPureArraySetter(), getSingularSetter(), parseUniform(), PureArrayUniform, SingleUniform, StructuredUniform, WebGLUniforms

### Community 133 - "generateUVs"
Cohesion: 0.40
Nodes (6): azimuth(), correctSeam(), correctUV(), correctUVs(), generateUVs(), inclination()

### Community 134 - "addShape"
Cohesion: 0.31
Nodes (10): addShape(), addUV(), addVertex(), buildLidFaces(), buildSideFaces(), f3(), f4(), getBevelVec() (+2 more)

### Community 135 - "constructor"
Cohesion: 0.02
Nodes (36): _build3DWorldMarkers(), _buildFXPools(), _buildWaterAndShorelines(), _buildWeatherParticles(), constructor(), getVertexByIndex(), onContextCreationError(), onContextLost() (+28 more)

### Community 136 - "WebGLCubeMaps"
Cohesion: 0.24
Nodes (10): WebGLCubeMaps(), get(), mapTextureMapping(), onTextureDispose(), onTextureDispose(), deallocateTexture(), deleteTexture(), getTextureCacheKey() (+2 more)

### Community 137 - "WebGLUniformsGroups"
Cohesion: 0.13
Nodes (17): absNumericalSort(), numericalSort(), WebGLAttributes(), update(), updateBuffer(), WebGLInfo(), WebGLMorphtargets(), update() (+9 more)

### Community 141 - "MissionType"
Cohesion: 0.20
Nodes (10): MissionType, ContrabandCourier, Count, FollowTarget, PursuitEvasion, ReachZone, StuntJump, TaxiFare (+2 more)

### Community 145 - "VehicleSpec"
Cohesion: 0.13
Nodes (15): VehicleSpec, accel, brake, driftGrip, height, isBoat, isPolice, length (+7 more)

### Community 146 - "WebGLGeometries"
Cohesion: 0.38
Nodes (6): arrayNeedsUint32(), WebGLGeometries(), get(), getWireframeAttribute(), onGeometryDispose(), updateWireframeAttribute()

### Community 148 - "PolyhedronGeometry"
Cohesion: 0.13
Nodes (5): DodecahedronGeometry, IcosahedronGeometry, OctahedronGeometry, PolyhedronGeometry, TetrahedronGeometry

### Community 152 - "disable"
Cohesion: 0.38
Nodes (10): DepthBuffer(), disable(), enable(), setBlending(), setCullFace(), setFlipSided(), setMaterial(), setPolygonOffset() (+2 more)

### Community 153 - "camera_wasm_api.cpp"
Cohesion: 0.39
Nodes (7): WasmCamera_AddTrauma(), WasmCamera_AdjustZoom(), WasmCamera_CycleMode(), WasmCamera_Init(), WasmCamera_SetBuildings(), WasmCamera_SetMode(), WasmCamera_Update()

### Community 155 - "WebGLShadowMap"
Cohesion: 0.23
Nodes (12): floorPowerOfTwo(), onMaterialDispose(), renderObject(), renderObjects(), renderScene(), renderTransmissionPass(), WebGLRenderTarget, WebGLShadowMap() (+4 more)

### Community 156 - "WebGLMaterials"
Cohesion: 0.27
Nodes (16): getUnlitUniformColorSpace(), WebGLMaterials(), refreshFogUniforms(), refreshMaterialUniforms(), refreshTransformUniform(), refreshUniformsCommon(), refreshUniformsDash(), refreshUniformsDistance() (+8 more)

### Community 157 - "_getChunkBiomeInfo"
Cohesion: 0.39
Nodes (9): _getChunkBiomeInfo(), getDistrictAt(), getGroundHeight(), getGroundHeightAt(), getHeightAt(), getPlayerChunkCoords(), isBeachSandAt(), isWaterAt() (+1 more)

### Community 158 - "WebGLMaterials"
Cohesion: 0.33
Nodes (14): WebGLMaterials(), refreshMaterialUniforms(), refreshTransformUniform(), refreshUniformsCommon(), refreshUniformsDash(), refreshUniformsDistance(), refreshUniformsLine(), refreshUniformsMatcap() (+6 more)

### Community 159 - "CommodityRecord"
Cohesion: 0.28
Nodes (12): CommodityRecord, briefcaseQty, flags, marketPrice, vaultQty, EconomySystem::BuyCommodity(), EconomySystem::Init(), EconomySystem::SellCommodity() (+4 more)

### Community 163 - ".render"
Cohesion: 0.10
Nodes (9): WebGLBufferRenderer(), renderMultiDraw(), WebGLCapabilities(), WebGLExtensions(), WebGLIndexedBufferRenderer(), renderMultiDraw(), initGLContext(), projectObject() (+1 more)

### Community 164 - "WebGLShadowMap"
Cohesion: 0.17
Nodes (14): deallocateMaterial(), onMaterialDispose(), projectObject(), releaseMaterialProgramReferences(), renderObject(), renderObjects(), renderScene(), renderTransmissionPass() (+6 more)

### Community 166 - "at"
Cohesion: 0.25
Nodes (8): at(), distanceToPlane(), intersectBox(), intersectPlane(), intersectsBox(), intersectSphere(), intersectTriangle(), recast()

### Community 168 - ".constructor"
Cohesion: 0.30
Nodes (11): applyRadius(), azimuth(), correctSeam(), correctUV(), correctUVs(), generateUVs(), getVertexByIndex(), inclination() (+3 more)

### Community 169 - "computeTangents"
Cohesion: 0.29
Nodes (6): computeTangents(), computeVertexNormals(), getAttribute(), hasAttribute(), normalizeNormals(), setAttribute()

### Community 171 - "WebGLLights"
Cohesion: 0.33
Nodes (5): shadowCastingAndTexturingLightsFirst(), ShadowUniformsCache(), UniformsCache(), WebGLLights(), setup()

### Community 172 - "image_edge_proc.cpp"
Cohesion: 0.27
Nodes (5): ApplySobelFilter(), ImageGrayscale, height, pixels, width

### Community 173 - "KeyBindings"
Cohesion: 0.18
Nodes (11): KeyBindings, keyBackward, keyFire, keyForward, keyHandbrake, keyInteract, keyLeft, keyMenu (+3 more)

### Community 174 - "PlayerSaveBlob"
Cohesion: 0.18
Nodes (11): PlayerSaveBlob, armor, cash, currentWeapon, health, padding, posX, posY (+3 more)

### Community 175 - "VehicleType"
Cohesion: 0.18
Nodes (11): VehicleType, Cheetah, Count, CubanHermes, Infernus, KaufmanCab, PoliceCheetah, PoliceCruiser (+3 more)

### Community 179 - "regenerateProceduralCity"
Cohesion: 0.47
Nodes (6): _isProceduralParcelClear(), _mulberry32(), regenerateProceduralCity(), setTimeOfDay(), _unloadChunk(), updateInfiniteChunks()

### Community 180 - "WebGLUniformsGroups"
Cohesion: 0.17
Nodes (12): WebGLAttributes(), update(), updateBuffer(), WebGLUniformsGroups(), allocateBindingPointIndex(), createBuffer(), getUniformSize(), hasUniformChanged() (+4 more)

### Community 184 - "WebGLIndexedBufferRenderer"
Cohesion: 0.12
Nodes (11): getUnlitUniformColorSpace(), render(), WebGLBackground(), render(), setClear(), WebGLBufferRenderer(), renderMultiDraw(), WebGLIndexedBufferRenderer() (+3 more)

### Community 185 - "WebGLPrograms"
Cohesion: 0.24
Nodes (7): WebGLPrograms(), acquireProgram(), getChannel(), getParameters(), getProgramCacheKey(), getProgramCacheKeyBooleans(), getProgramCacheKeyParameters()

### Community 186 - "_buildRoadNetworkAndBridges"
Cohesion: 0.50
Nodes (4): _buildRoadNetworkAndBridges(), _createIntersectionBoxTexture(), _createRoadSegmentTexture(), _createSidewalkTexture()

### Community 187 - "GameUIState"
Cohesion: 0.18
Nodes (11): GameUIState, AudioVideoSettings, ControlRemap, GameOver, Gameplay, MissionBriefing, PauseMenu, PdaEconomy (+3 more)

### Community 194 - "createElementNS"
Cohesion: 0.33
Nodes (6): convertSRGBToLinear(), copySRGBToLinear(), createCanvasElement(), createElementNS(), getDataURL(), SRGBToLinear()

### Community 195 - "update"
Cohesion: 0.22
Nodes (6): absNumericalSort(), DataArrayTexture, numericalSort(), WebGLArrayRenderTarget, WebGLMorphtargets(), update()

### Community 200 - ".constructor"
Cohesion: 0.31
Nodes (5): TubeGeometry, generateBufferData(), generateIndices(), generateSegment(), generateUVs()

### Community 201 - "intersectObject"
Cohesion: 1.00
Nodes (3): ascSort(), intersectObject(), intersectObjects()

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

### Community 224 - "server.js"
Cohesion: 0.25
Nodes (3): logs, MIME, server

### Community 226 - "CompressedTexture"
Cohesion: 0.33
Nodes (3): CompressedArrayTexture, CompressedCubeTexture, CompressedTexture

### Community 228 - "createElementNS"
Cohesion: 0.19
Nodes (8): createCanvasElement(), createElementNS(), onImageError(), onImageLoad(), removeEventListeners(), ImageUtils, serializeImage(), SRGBToLinear()

### Community 235 - "Output Format"
Cohesion: 0.40
Nodes (4): 1. Mesh File (.obj recommended), 2. CSV Grid Map, Input Format, Output Format

### Community 236 - "map-generator-prompt.md"
Cohesion: 0.40
Nodes (4): 1. SOFTWARE PREREQUISITES (The Environment Blueprint), 2. CORE WORKFLOW REQUIREMENTS, 3. VISUAL SUCCESS & CLEANING GUIDELINES (Blender Script Design), 4. OUTPUT GENERATION

### Community 241 - "repomix"
Cohesion: 0.67
Nodes (3): repomix, dependencies, repomix@^1.18.1

### Community 243 - "cloneUniforms"
Cohesion: 0.50
Nodes (3): cloneUniforms(), cloneUniformsGroups(), mergeUniforms()

### Community 246 - "Grand Theft Argon"
Cohesion: 0.50
Nodes (3): Grand Theft Argon, How to run, What it does

## Knowledge Gaps
- **355 isolated node(s):** `dt`, `posX`, `posY`, `posZ`, `velX` (+350 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1985 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **78 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `constructor()` connect `constructor` to `bundle.js`, `update`, `_onChangeCallback`, `_updateNPCs`, `generateUVs`, `addComicOutline`, `_updatePlayerVehicle`, `height`, `updateWorldMatrix`, `_fromTexture`, `_bindEvents`, `WebGLShadowMap`, `applyMatrix4`, `computeTangents`, `WebGLTextures`, `regenerateProceduralCity`, `WebGLIndexedBufferRenderer`, `_buildRoadNetworkAndBridges`, `initGLContext`, `MeshPhysicalMaterial`, `createElementNS`, `WebGLAnimation`, `toJSON`, `.setSession`, `getProgram`, `_bindHudInteractionListeners`, `arraysEqual`?**
  _High betweenness centrality (0.267) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `constructor()` (e.g. with `.anisotropy()` and `arc()`) actually correct?**
  _`constructor()` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dt`, `posX`, `posY` to the rest of the system?**
  _355 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `three.module.js` be split into smaller, more focused modules?**
  _Cohesion score 0.007380073800738007 - nodes in this community are weakly interconnected._
- **Why does `MeshPhysicalMaterial` connect `MeshPhysicalMaterial` to `three.module.js`, `.clamp`?**
  _High betweenness centrality (0.264) - this node is a cross-community bridge._
- **Should `bundle.js` be split into smaller, more focused modules?**
  _Cohesion score 0.007037157639567278 - nodes in this community are weakly interconnected._
- **Why does `Vector3` connect `Vector3` to `three.module.js`, `addShape`, `.applyMatrix4`, `Vector2`, `SphericalHarmonics3`, `Sphere`, `.constructor`, `.setAttribute`, `WebGLLights`, `WebGLTextures`, `.clamp`, `BufferGeometry`, `Mesh`, `.constructor`, `WebXRManager`, `.parse`, `.constructor`, `Euler`, `Triangle`, `Ray`, `WebXRController`, `LightShadow`, `Curve`, `CatmullRomCurve3`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._