# Graph Report - MVP  (2026-10-26)

## Corpus Check
- 71 files · ~540,443 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: .xml 4, (none) 1, .zip 1)

## Summary
- 5399 nodes · 10261 edges · 218 communities (142 shown, 76 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 809 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `60a68594`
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
- GameEngineState
- AnimationAction
- WebGLProgram
- MiniGamesAndEconomySystem
- VFXHudAndAudioSystem
- _renderComicHud
- WasmVehicleOutput
- normalize
- Vector2
- economy_wasm_api.cpp
- VehicleInstance
- height
- Object3D
- ui_system.cpp
- WasmParticleOutput
- updateWorldMatrix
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
- Float32BufferAttribute
- CubicBezierCurve
- WebGLTextures
- hud_system.js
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
- initGLContext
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
- LineBasicMaterial
- WebXRManager
- disable
- WebGLRenderState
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
- at
- getProgram
- BatchedMesh
- render
- Euler
- WebGLPrograms
- Triangle
- WebGLRenderList
- .parseObject
- Plane
- WebGLBindingStates
- BuildingInstance
- _bindHudInteractionListeners
- Ray
- arraysEqual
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
- Loader
- .normalize
- Curve
- WebGLIndexedBufferRenderer
- CatmullRomCurve3
- InstancedMesh
- getValueSize
- init
- .copy
- WebGLUniforms
- combat_wasm_api.cpp
- FullMapWindow
- constructor
- Line3
- WebGLUniformsGroups
- WebGLBufferRenderer
- Fog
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
- ObjectLoader
- SphericalHarmonics3
- subdivide
- WebGLShadowMap
- WebGLMaterials
- LatheGeometry
- WebGLMaterials
- CommodityRecord
- .updateCamera
- .render
- WebGLShadowMap
- toNonIndexed
- DataTexture
- .parse
- setInterpolation
- image_edge_proc.cpp
- KeyBindings
- VehicleType
- CurvePath
- Shape
- WebGLUniformsGroups
- ExtrudeGeometry
- render
- WebGLPrograms
- GameUIState
- MeshPhysicalMaterial
- .clamp
- CylinderGeometry
- .getContext
- createElementNS
- update
- SplineCurve
- LineCurve
- LineCurve3
- LOD
- .constructor
- intersectObject
- generateUVs
- Composite
- WebGLClipping
- _points
- WebGLClipping
- AnimationObjectGroup
- Cylindrical
- flatten
- WebGLGeometries
- server.js
- CompressedTexture
- createElementNS
- Output Format
- map-generator-prompt.md
- repomix
- AudioAnalyser
- Data3DTexture
- Grand Theft Argon
- Uniform

## God Nodes (most connected - your core abstractions)
1. `constructor()` - 186 edges
2. `Vector3` - 114 edges
3. `ViceCityWorld` - 105 edges
4. `Vector2` - 89 edges
5. `MiniGamesAndEconomySystem` - 82 edges
6. `VehicleTrafficPoliceSystem` - 71 edges
7. `GameEngineState` - 69 edges
8. `CombatWeaponsSystem` - 69 edges
9. `Object3D` - 68 edges
10. `VFXHudAndAudioSystem` - 65 edges

## Surprising Connections (you probably didn't know these)
- `File 1: `native_engine/include/camera_system.h` [MODIFY]` --references--> `CameraMode`  [INFERRED]
  .agents/agents/camera_ui/agent.md → native_engine/include/engine_types.h
- `File 1: `native_engine/include/camera_system.h` [MODIFY]` --references--> `CameraRig`  [INFERRED]
  .agents/agents/camera_ui/agent.md → native_engine/include/engine_types.h
- `CombatSystem::DamagePlayer()` --references--> `GameEngineState`  [EXTRACTED]
  native_engine/src/combat_system.cpp → native_engine/include/engine_types.h
- `UISystem::DrawControlRemapScreen()` --references--> `GameEngineState`  [EXTRACTED]
  native_engine/src/ui_system.cpp → native_engine/include/engine_types.h
- `UISystem::DrawGameOverScreen()` --references--> `GameEngineState`  [EXTRACTED]
  native_engine/src/ui_system.cpp → native_engine/include/engine_types.h

## Import Cycles
- None detected.

## Communities (218 total, 76 thin omitted)

### Community 0 - "three.module.js"
Cohesion: 0.01
Nodes (228): _addedEvent, _alignedPosition, AnimationUtils, arrayCacheF32, arrayCacheI32, _axis, _axisDirections, _basePosition (+220 more)

### Community 1 - "bundle.js"
Cohesion: 0.01
Nodes (89): absNumericalSort(), _acquireFromPool(), addCameraShake(), addContour(), addTrauma(), addUniform(), adjustCameraZoom(), adjustZoom() (+81 more)

### Community 2 - "update"
Cohesion: 0.07
Nodes (64): addNotification(), _addPlayerCash(), _addSparks(), _advanceOrCompleteMiniGameStep(), _bindGlobalEvents(), _bindPhoneDOMEvents(), _buildSecretsAndAviationGPSHtml(), _callout() (+56 more)

### Community 3 - "_onChangeCallback"
Cohesion: 0.03
Nodes (63): addGroup(), angleTo(), center(), clamp(), cloneUniforms(), cloneUniformsGroups(), computeBoundingBox(), computeFrenetFrames() (+55 more)

### Community 4 - "_updateNPCs"
Cohesion: 0.05
Nodes (68): addAmmo(), addCash(), _addOutline(), applyExplosionDamageAt(), _buildLockOnReticle(), _buildPlayerRig(), _buildWeaponViewmodels(), _checkEasterEggDiscoveries() (+60 more)

### Community 5 - "VehicleTrafficPoliceSystem"
Cohesion: 0.09
Nodes (5): clamp(), lerpAngle(), VehicleTrafficPoliceSystem, vehicle, wrapAngle()

### Community 8 - "addComicOutline"
Cohesion: 0.08
Nodes (69): _addChunkPalm(), _addChunkStuntRamp(), _addColliderFromMesh(), addComicOutline(), _addRooftopDetails(), _addStorefrontAwnings(), _buildAntiliaSkyscraper(), _buildBeachProps() (+61 more)

### Community 9 - "_updatePlayerVehicle"
Cohesion: 0.06
Nodes (61): _addInkOutline(), addWantedHeat(), _buildVehicleMesh(), clamp2(), _clearRoadblocks(), clearWanted(), _createPoliceHelicopter(), createRedXMarker() (+53 more)

### Community 10 - "GameEngineState"
Cohesion: 0.05
Nodes (39): GameEngineState, activeCopsCount, activeMissionIndex, activeVehicleIndex, bustedTimer, calloutColorB, calloutColorG, calloutColorR (+31 more)

### Community 11 - "AnimationAction"
Cohesion: 0.05
Nodes (22): AnimationAction, GLBufferAttribute, WebGLBindingStates(), bindVertexArrayObject(), createBindingState(), createVertexArrayObject(), deleteVertexArrayObject(), disableUnusedAttributes() (+14 more)

### Community 13 - "WebGLProgram"
Cohesion: 0.08
Nodes (25): fetchAttributeLocations(), filterEmptyLine(), generateCubeUVSize(), generateDefines(), generateEnvMapBlendingDefine(), generateEnvMapModeDefine(), generateEnvMapTypeDefine(), generateExtensions() (+17 more)

### Community 16 - "_renderComicHud"
Cohesion: 0.11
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
Cohesion: 0.05
Nodes (46): RoadWaypoint, dirX, dirZ, isIntersection, nextCount, nextIndices, posX, posZ (+38 more)

### Community 22 - "height"
Cohesion: 0.29
Nodes (9): height(), lookAt(), scale(), setSize(), translate(), width(), x(), y() (+1 more)

### Community 24 - "ui_system.cpp"
Cohesion: 0.05
Nodes (34): EconomySystem, SmartphoneUIState, activeScreen, isDirty, isOpen, lastSyncedCash, lastSyncedHeat, lastSyncedWeapon (+26 more)

### Community 25 - "WasmParticleOutput"
Cohesion: 0.10
Nodes (22): WasmParticleOutput, active, colorA, colorB, colorG, colorR, life, maxLife (+14 more)

### Community 26 - "updateWorldMatrix"
Cohesion: 0.15
Nodes (13): add(), attach(), clear(), getWorldDirection(), getWorldPosition(), getWorldQuaternion(), getWorldScale(), localToWorld() (+5 more)

### Community 28 - "_fromTexture"
Cohesion: 0.14
Nodes (21): _allocateTargets(), _applyPMREM(), _blur(), _cleanup(), compileCubemapShader(), compileEquirectangularShader(), _compileMaterial(), _createPlanes() (+13 more)

### Community 29 - "CameraFrameInput"
Cohesion: 0.08
Nodes (29): CameraFrameInput, cameraMode, driftFactor, dt, heading, inVehicle, isAiming, isAircraft (+21 more)

### Community 31 - "getPoint"
Cohesion: 0.11
Nodes (23): CatmullRom(), CubicBezier(), CubicBezierP0(), CubicBezierP1(), CubicBezierP2(), CubicBezierP3(), extractPoints(), getCurveLengths() (+15 more)

### Community 32 - "KeyframeTrack"
Cohesion: 0.06
Nodes (14): BooleanKeyframeTrack, ColorKeyframeTrack, convertArray(), CubicInterpolant, DiscreteInterpolant, Interpolant, isTypedArray(), KeyframeTrack (+6 more)

### Community 33 - "Material"
Cohesion: 0.06
Nodes (12): LineDashedMaterial, Material, MeshDepthMaterial, MeshDistanceMaterial, MeshLambertMaterial, MeshMatcapMaterial, MeshNormalMaterial, MeshPhongMaterial (+4 more)

### Community 34 - "_bindEvents"
Cohesion: 0.08
Nodes (29): applyScenePreset(), _bindEvents(), _buildHudGameState(), calculateGpsRoute(), _clearAllKeys(), clearWaypoint(), close(), findNearestRoadNode() (+21 more)

### Community 35 - "distanceToPoint"
Cohesion: 0.22
Nodes (10): clampPoint(), distanceSqToPoint(), distanceToPoint(), distanceToSphere(), intersectLine(), intersectsLine(), intersectsObject(), intersectsSphere() (+2 more)

### Community 37 - "ViceCityWorld"
Cohesion: 0.06
Nodes (3): addComicOutline(), SHARED_INK_LINE_MAT, ViceCityWorld

### Community 40 - "Color"
Cohesion: 0.07
Nodes (4): Color, hue2rgb(), LinearToSRGB(), SRGBToLinear()

### Community 41 - "applyMatrix4"
Cohesion: 0.06
Nodes (42): absarc(), absellipse(), applyAxisAngle(), applyEuler(), applyMatrix4(), applyQuaternion(), arc(), computeBoundingSphere() (+34 more)

### Community 43 - "Float32BufferAttribute"
Cohesion: 0.07
Nodes (10): buildPlane(), CircleGeometry, Float32BufferAttribute, RingGeometry, ShapeGeometry, addShape(), SphereGeometry, TorusGeometry (+2 more)

### Community 44 - "CubicBezierCurve"
Cohesion: 0.18
Nodes (6): CubicBezier(), CubicBezierCurve3, CubicBezierP0(), CubicBezierP1(), CubicBezierP2(), CubicBezierP3()

### Community 45 - "WebGLTextures"
Cohesion: 0.12
Nodes (38): isPowerOfTwo(), onTextureDispose(), WebGLTextures(), createCanvas(), deallocateRenderTarget(), deallocateTexture(), deleteTexture(), filterFallback() (+30 more)

### Community 46 - "hud_system.js"
Cohesion: 0.29
Nodes (10): DEFAULT_BRIDGES, DEFAULT_CITY_BLOCKS, DEFAULT_POIS, RADIO_STATIONS, VOICE_CATEGORY_POOLS, VOICE_CLIPS, WEAPON_CATALOG, DEFAULT_BRIDGES (+2 more)

### Community 47 - ".constructor"
Cohesion: 0.25
Nodes (11): applyRadius(), azimuth(), correctSeam(), correctUV(), correctUVs(), generateUVs(), getVertexByIndex(), inclination() (+3 more)

### Community 48 - "WebGLTextures"
Cohesion: 0.12
Nodes (37): floor(), isPowerOfTwo(), WebGLTextures(), createCanvas(), deallocateRenderTarget(), deallocateTexture(), deleteTexture(), filterFallback() (+29 more)

### Community 49 - "CameraRig"
Cohesion: 0.03
Nodes (72): CameraFrameOutput, aimTransition, currentHeight, currentYaw, eyeX, eyeY, eyeZ, fovy (+64 more)

### Community 50 - "SaveGameBlob"
Cohesion: 0.08
Nodes (25): PlayerSaveBlob, armor, cash, currentWeapon, health, padding, posX, posY (+17 more)

### Community 51 - ".dispose"
Cohesion: 0.08
Nodes (20): WebGLCapabilities(), WebGLCubeMaps(), get(), mapTextureMapping(), WebGLCubeUVMaps(), get(), isCubeTextureComplete(), onTextureDispose() (+12 more)

### Community 53 - "engine_types.h"
Cohesion: 0.09
Nodes (13): MissionState, Active, Briefing, Completed, Failed, Inactive, Vector2D, x (+5 more)

### Community 54 - "BufferAttribute"
Cohesion: 0.06
Nodes (9): BufferAttribute, Float64BufferAttribute, Int16BufferAttribute, Int32BufferAttribute, Int8BufferAttribute, Uint16BufferAttribute, Uint32BufferAttribute, Uint8BufferAttribute (+1 more)

### Community 56 - "earcutLinked"
Cohesion: 0.09
Nodes (32): addContour(), compareX(), cureLocalIntersections(), earcutLinked(), eliminateHole(), eliminateHoles(), filterPoints(), findHoleBridge() (+24 more)

### Community 57 - "earcutLinked"
Cohesion: 0.11
Nodes (31): area(), compareX(), cureLocalIntersections(), earcutLinked(), eliminateHole(), eliminateHoles(), equals(), filterPoints() (+23 more)

### Community 58 - "initGLContext"
Cohesion: 0.10
Nodes (20): initGLContext(), WebGLCapabilities(), WebGLCubeMaps(), get(), mapTextureMapping(), onTextureDispose(), WebGLCubeUVMaps(), get() (+12 more)

### Community 59 - "Matrix4"
Cohesion: 0.05
Nodes (3): Bone, Matrix4, Skeleton

### Community 61 - "WebGLState"
Cohesion: 0.09
Nodes (11): WebGLState(), DepthBuffer(), disable(), enable(), setBlending(), setCullFace(), setFlipSided(), setMaterial() (+3 more)

### Community 62 - "NPCInstance"
Cohesion: 0.06
Nodes (39): NPCInstance, active, equippedWeapon, faction, health, isCop, maxHealth, posX (+31 more)

### Community 64 - "BufferGeometry"
Cohesion: 0.13
Nodes (7): CameraHelper, addLine(), addPoint(), copyAttributeData(), EdgesGeometry, setPoint(), SkeletonHelper

### Community 65 - "Mesh"
Cohesion: 0.12
Nodes (10): BoxGeometry, _createPlanes(), _getBlurShader(), _getCommonVertexShader(), _getCubemapMaterial(), _getEquirectMaterial(), PMREMGenerator, RawShaderMaterial (+2 more)

### Community 66 - "main.js"
Cohesion: 0.18
Nodes (7): initGame(), createCabinGlassTexture(), createCelGradientTexture(), createRadialGlowTexture(), createShadowBlobTexture(), TRAFFIC_ROSTER, VEHICLE_SPECS

### Community 67 - "WebGLAnimation"
Cohesion: 1.00
Nodes (3): onAnimationFrame(), WebGLAnimation(), onAnimationFrame()

### Community 68 - "UpdateDrawFrame"
Cohesion: 0.07
Nodes (8): AudioVFXSystem, CombatSystem, SaveSystem, WorldSystem, EngineInit(), main(), UpdateDrawFrame(), UISystem::DrawTitleScreen()

### Community 69 - "bind"
Cohesion: 0.40
Nodes (6): bind(), getValue(), _getValue_unbound(), setOptional(), setValue(), _setValue_unbound()

### Community 70 - "WebGLProgram"
Cohesion: 0.08
Nodes (25): fetchAttributeLocations(), filterEmptyLine(), generateCubeUVSize(), generateDefines(), generateEnvMapBlendingDefine(), generateEnvMapModeDefine(), generateEnvMapTypeDefine(), generateExtensions() (+17 more)

### Community 71 - "PerspectiveCamera"
Cohesion: 0.11
Nodes (4): ArrayCamera, Camera, PerspectiveCamera, StereoCamera

### Community 73 - "LineBasicMaterial"
Cohesion: 0.07
Nodes (13): AxesHelper, Box3Helper, BoxHelper, BufferGeometry, convertBufferAttribute(), getBoneList(), GridHelper, isUniqueEdge() (+5 more)

### Community 74 - "WebXRManager"
Cohesion: 0.10
Nodes (11): WebGLAnimation(), onAnimationFrame(), onAnimationFrame(), WebXRManager, onAnimationFrame(), onInputSourcesChange(), onSessionEnd(), onSessionEvent() (+3 more)

### Community 75 - "disable"
Cohesion: 0.38
Nodes (10): DepthBuffer(), disable(), enable(), setBlending(), setCullFace(), setFlipSided(), setMaterial(), setPolygonOffset() (+2 more)

### Community 76 - "WebGLRenderState"
Cohesion: 0.17
Nodes (6): shadowCastingAndTexturingLightsFirst(), ShadowUniformsCache(), UniformsCache(), WebGLLights(), setup(), WebGLRenderState()

### Community 77 - "Line"
Cohesion: 0.07
Nodes (9): ArrowHelper, CubeCamera, DirectionalLightHelper, HemisphereLightHelper, Line, Mesh, MeshBasicMaterial, PlaneHelper (+1 more)

### Community 79 - "🎯 SCOPE (What You're Building)"
Cohesion: 0.10
Nodes (19): A. Mode Toggle Input (Main Loop Integration), AGENT 3: Camera System + UI Menus, B. New: DrawPauseMenu() Implementation, B. ThirdPersonLocked Implementation, C. Helper Function: Raycast Occlusion, C. Update native_engine/src/main.cpp Game Loop, Compile Test, 🚨 CRITICAL NOTES (+11 more)

### Community 80 - "MissionRecord"
Cohesion: 0.14
Nodes (14): MissionRecord, elapsed, state, targetX, targetZ, timeLimit, type, MissionSystem (+6 more)

### Community 81 - "ParticleInstance"
Cohesion: 0.12
Nodes (21): ParticleInstance, active, colorA, colorB, colorG, colorR, life, maxLife (+13 more)

### Community 82 - "Texture"
Cohesion: 0.08
Nodes (7): CanvasTexture, CubeTexture, DepthTexture, FramebufferTexture, Texture, VideoTexture, warnOnce()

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

### Community 91 - "Path"
Cohesion: 0.09
Nodes (4): CapsuleGeometry, CubicBezierCurve, Path, ShapePath

### Community 92 - ".constructor"
Cohesion: 0.14
Nodes (18): checkMaterialsReady(), deallocateMaterial(), getProgram(), getTargetPixelRatio(), getUniformList(), markUniformsLightsNeedsUpdate(), materialNeedsLights(), onContextCreationError() (+10 more)

### Community 93 - "at"
Cohesion: 0.25
Nodes (8): at(), distanceToPlane(), intersectBox(), intersectPlane(), intersectsBox(), intersectSphere(), intersectTriangle(), recast()

### Community 94 - "getProgram"
Cohesion: 0.17
Nodes (9): checkMaterialsReady(), getProgram(), getTargetPixelRatio(), getUniformList(), markUniformsLightsNeedsUpdate(), materialNeedsLights(), prepareMaterial(), setProgram() (+1 more)

### Community 96 - "render"
Cohesion: 0.33
Nodes (4): PlaneGeometry, WebGLBackground(), render(), setClear()

### Community 98 - "WebGLPrograms"
Cohesion: 0.06
Nodes (13): ascSort(), intersectObject(), Layers, Raycaster, WebGLPrograms(), acquireProgram(), getChannel(), getParameters() (+5 more)

### Community 99 - "Triangle"
Cohesion: 0.09
Nodes (5): checkGeometryIntersection(), checkIntersection(), Sprite, transformVertex(), Triangle

### Community 100 - "WebGLRenderList"
Cohesion: 0.10
Nodes (12): CubicPoly(), init(), shadowCastingAndTexturingLightsFirst(), ShadowUniformsCache(), UniformsCache(), WebGLLights(), setup(), WebGLRenderList() (+4 more)

### Community 101 - ".parseObject"
Cohesion: 0.05
Nodes (11): AmbientLight, DirectionalLight, FogExp2, HemisphereLight, Light, LightProbe, LineLoop, PointLight (+3 more)

### Community 103 - "WebGLBindingStates"
Cohesion: 0.19
Nodes (21): WebGLBindingStates(), bindVertexArrayObject(), createBindingState(), createVertexArrayObject(), deleteVertexArrayObject(), disableUnusedAttributes(), dispose(), enableAttribute() (+13 more)

### Community 104 - "BuildingInstance"
Cohesion: 0.11
Nodes (17): BuildingInstance, active, districtId, height, maxX, maxZ, minX, minZ (+9 more)

### Community 105 - "_bindHudInteractionListeners"
Cohesion: 0.13
Nodes (20): addCallout(), _bindHudInteractionListeners(), cycleRadioStation(), ensureContext(), _handleTouchEvents(), _initComicHudOverlay(), _initContinuousLoops(), _makeRadioDistortionCurve() (+12 more)

### Community 107 - "arraysEqual"
Cohesion: 0.21
Nodes (19): allocTexUnits(), arraysEqual(), copyArray(), setValueM2(), setValueM3(), setValueM4(), setValueT1Array(), setValueT2DArrayArray() (+11 more)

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
Cohesion: 0.08
Nodes (28): WasmBuildingOutput, active, districtId, height, maxX, maxZ, minX, minZ (+20 more)

### Community 114 - "LightShadow"
Cohesion: 0.08
Nodes (4): Frustum, LightShadow, PointLightShadow, SpotLightShadow

### Community 115 - "QuadraticBezierCurve3"
Cohesion: 0.12
Nodes (6): QuadraticBezier(), QuadraticBezierCurve, QuadraticBezierCurve3, QuadraticBezierP0(), QuadraticBezierP1(), QuadraticBezierP2()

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
Cohesion: 0.32
Nodes (5): WebGLRenderList(), getNextRenderItem(), push(), unshift(), get()

### Community 120 - "smartphone.js"
Cohesion: 0.12
Nodes (13): economy, mockAudio, mockDisplay, st, AVIATION_GPS_TARGETS, COMBO_LABELS, COMMODITIES, DEALERS (+5 more)

### Community 123 - "Loader"
Cohesion: 0.07
Nodes (10): AnimationLoader, AudioLoader, CompressedTextureLoader, DataTextureLoader, FileLoader, readData(), HttpError, ImageBitmapLoader (+2 more)

### Community 126 - "WebGLIndexedBufferRenderer"
Cohesion: 0.33
Nodes (3): WebGLIndexedBufferRenderer(), renderMultiDraw(), setIndex()

### Community 129 - "getValueSize"
Cohesion: 0.17
Nodes (12): containsPoint(), getBarycoord(), getInterpolation(), getUV(), getValueSize(), InterpolantFactoryMethodDiscrete(), InterpolantFactoryMethodLinear(), InterpolantFactoryMethodSmooth() (+4 more)

### Community 130 - "init"
Cohesion: 0.40
Nodes (4): attachWasmModule(), CubicPoly(), init(), registerBuildings()

### Community 132 - "WebGLUniforms"
Cohesion: 0.12
Nodes (8): addUniform(), getPureArraySetter(), getSingularSetter(), parseUniform(), PureArrayUniform, SingleUniform, StructuredUniform, WebGLUniforms

### Community 133 - "combat_wasm_api.cpp"
Cohesion: 0.06
Nodes (28): WasmCombat_GetNPCs(), WasmCombat_GetProjectiles(), WasmCombat_Init(), WasmCombat_Update(), WasmNPCOutput, active, faction, health (+20 more)

### Community 134 - "FullMapWindow"
Cohesion: 0.05
Nodes (28): addShape(), addUV(), addVertex(), buildLidFaces(), buildSideFaces(), f3(), f4(), getBevelVec() (+20 more)

### Community 135 - "constructor"
Cohesion: 0.02
Nodes (26): _build3DWorldMarkers(), _buildFXPools(), _buildWaterAndShorelines(), _buildWeatherParticles(), clone(), constructor(), createCabinGlassTexture(), createCelGradientTexture() (+18 more)

### Community 137 - "WebGLUniformsGroups"
Cohesion: 0.16
Nodes (13): WebGLAttributes(), update(), updateBuffer(), WebGLInfo(), WebGLUniformsGroups(), allocateBindingPointIndex(), createBuffer(), getUniformSize() (+5 more)

### Community 141 - "MissionType"
Cohesion: 0.20
Nodes (10): MissionType, ContrabandCourier, Count, FollowTarget, PursuitEvasion, ReachZone, StuntJump, TaxiFare (+2 more)

### Community 144 - "EventDispatcher"
Cohesion: 0.14
Nodes (3): EventDispatcher, RenderTarget, UniformsGroup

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

### Community 150 - "ObjectLoader"
Cohesion: 0.13
Nodes (4): LoaderUtils, MaterialLoader, ObjectLoader, getTexture()

### Community 153 - "subdivide"
Cohesion: 0.50
Nodes (4): getVertexByIndex(), pushVertex(), subdivide(), subdivideFace()

### Community 155 - "WebGLShadowMap"
Cohesion: 0.20
Nodes (12): _createRenderTarget(), floorPowerOfTwo(), WebGLCubeRenderTarget, renderObject(), renderObjects(), renderScene(), renderTransmissionPass(), WebGLRenderTarget (+4 more)

### Community 156 - "WebGLMaterials"
Cohesion: 0.27
Nodes (16): getUnlitUniformColorSpace(), WebGLMaterials(), refreshFogUniforms(), refreshMaterialUniforms(), refreshTransformUniform(), refreshUniformsCommon(), refreshUniformsDash(), refreshUniformsDistance() (+8 more)

### Community 158 - "WebGLMaterials"
Cohesion: 0.33
Nodes (14): WebGLMaterials(), refreshMaterialUniforms(), refreshTransformUniform(), refreshUniformsCommon(), refreshUniformsDash(), refreshUniformsDistance(), refreshUniformsLine(), refreshUniformsMatcap() (+6 more)

### Community 159 - "CommodityRecord"
Cohesion: 0.25
Nodes (12): CommodityRecord, briefcaseQty, flags, marketPrice, vaultQty, EconomySystem::BuyCommodity(), EconomySystem::Init(), EconomySystem::SellCommodity() (+4 more)

### Community 163 - ".render"
Cohesion: 0.15
Nodes (5): WebGLBufferRenderer(), renderMultiDraw(), WebGLIndexedBufferRenderer(), renderMultiDraw(), projectObject()

### Community 164 - "WebGLShadowMap"
Cohesion: 0.17
Nodes (14): deallocateMaterial(), onMaterialDispose(), projectObject(), releaseMaterialProgramReferences(), renderObject(), renderObjects(), renderScene(), renderTransmissionPass() (+6 more)

### Community 168 - "DataTexture"
Cohesion: 0.15
Nodes (8): CubeTextureLoader, loadTexture(), DataTexture, ImageLoader, deserializeImage(), loadImage(), deserializeImage(), Source

### Community 170 - ".parse"
Cohesion: 0.21
Nodes (5): BufferGeometryLoader, getArrayBuffer(), getInterleavedBuffer(), getTypedArray(), InstancedBufferGeometry

### Community 172 - "image_edge_proc.cpp"
Cohesion: 0.27
Nodes (5): ApplySobelFilter(), ImageGrayscale, height, pixels, width

### Community 173 - "KeyBindings"
Cohesion: 0.18
Nodes (11): KeyBindings, keyBackward, keyFire, keyForward, keyHandbrake, keyInteract, keyLeft, keyMenu (+3 more)

### Community 175 - "VehicleType"
Cohesion: 0.18
Nodes (11): VehicleType, Cheetah, Count, CubanHermes, Infernus, KaufmanCab, PoliceCheetah, PoliceCruiser (+3 more)

### Community 176 - "CurvePath"
Cohesion: 0.13
Nodes (3): ArcCurve, CurvePath, EllipseCurve

### Community 180 - "WebGLUniformsGroups"
Cohesion: 0.17
Nodes (12): WebGLAttributes(), update(), updateBuffer(), WebGLUniformsGroups(), allocateBindingPointIndex(), createBuffer(), getUniformSize(), hasUniformChanged() (+4 more)

### Community 184 - "render"
Cohesion: 0.11
Nodes (20): _drawBridges(), _drawCityBlocks(), _drawCursorCrosshairs(), _drawDealerIcon(), _drawGasIcon(), _drawGpsRibbon(), _drawHouseIcon(), _drawLandmarkIcon() (+12 more)

### Community 185 - "WebGLPrograms"
Cohesion: 0.24
Nodes (7): WebGLPrograms(), acquireProgram(), getChannel(), getParameters(), getProgramCacheKey(), getProgramCacheKeyBooleans(), getProgramCacheKeyParameters()

### Community 187 - "GameUIState"
Cohesion: 0.18
Nodes (11): GameUIState, AudioVideoSettings, ControlRemap, GameOver, Gameplay, MissionBriefing, PauseMenu, PdaEconomy (+3 more)

### Community 192 - "CylinderGeometry"
Cohesion: 0.22
Nodes (4): ConeGeometry, CylinderGeometry, generateCap(), generateTorso()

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

### Community 203 - "generateUVs"
Cohesion: 0.40
Nodes (6): azimuth(), correctSeam(), correctUV(), correctUVs(), generateUVs(), inclination()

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
Cohesion: 0.21
Nodes (7): createCanvasElement(), createElementNS(), onImageError(), onImageLoad(), removeEventListeners(), ImageUtils, serializeImage()

### Community 235 - "Output Format"
Cohesion: 0.40
Nodes (4): 1. Mesh File (.obj recommended), 2. CSV Grid Map, Input Format, Output Format

### Community 236 - "map-generator-prompt.md"
Cohesion: 0.40
Nodes (4): 1. SOFTWARE PREREQUISITES (The Environment Blueprint), 2. CORE WORKFLOW REQUIREMENTS, 3. VISUAL SUCCESS & CLEANING GUIDELINES (Blender Script Design), 4. OUTPUT GENERATION

### Community 241 - "repomix"
Cohesion: 0.50
Nodes (4): repomix, dependencies, repomix@^1.18.1, type

### Community 246 - "Grand Theft Argon"
Cohesion: 0.50
Nodes (3): Grand Theft Argon, How to run, What it does

## Knowledge Gaps
- **420 isolated node(s):** `dt`, `posX`, `posY`, `posZ`, `velX` (+415 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2102 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **76 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MeshPhysicalMaterial` connect `MeshPhysicalMaterial` to `three.module.js`?**
  _High betweenness centrality (0.246) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `constructor()` (e.g. with `.anisotropy()` and `arc()`) actually correct?**
  _`constructor()` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dt`, `posX`, `posY` to the rest of the system?**
  _420 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `three.module.js` be split into smaller, more focused modules?**
  _Cohesion score 0.007325812873258129 - nodes in this community are weakly interconnected._
- **Why does `constructor()` connect `constructor` to `bundle.js`, `update`, `_onChangeCallback`, `_updateNPCs`, `addComicOutline`, `_updatePlayerVehicle`, `height`, `.clear`, `subdivide`, `updateWorldMatrix`, `_fromTexture`, `.updateCamera`, `_bindEvents`, `WebGLShadowMap`, `applyMatrix4`, `setInterpolation`, `WebGLTextures`, `initGLContext`, `MeshPhysicalMaterial`, `.getContext`, `createElementNS`, `WebGLAnimation`, `generateUVs`, `.setSession`, `getProgram`, `_bindHudInteractionListeners`, `.dispose`, `arraysEqual`, `WebGLIndexedBufferRenderer`?**
  _High betweenness centrality (0.243) - this node is a cross-community bridge._
- **Should `bundle.js` be split into smaller, more focused modules?**
  _Cohesion score 0.006546438800239197 - nodes in this community are weakly interconnected._
- **Why does `ViceCityWorld` connect `ViceCityWorld` to `main.js`, `.applyScenePreset`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._