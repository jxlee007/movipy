# Graph Report - MVP  (2026-10-26)

## Corpus Check
- 44 files · ~531,992 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: .xml 3, (none) 1, .emscripten 1)

## Summary
- 6223 nodes · 12077 edges · 253 communities (131 shown, 122 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 1342 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `81c9a2a0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- three.module.js
- bundle.js
- BufferGeometry
- Vector3
- ViceCityWorld
- ViceCityWorld
- Vector3
- VehicleTrafficPoliceSystem
- .parseObject
- VehicleTrafficPoliceSystem
- GameEngineState
- AnimationAction
- AnimationAction
- Loader
- MiniGamesAndEconomySystem
- CombatWeaponsSystem
- Object3D
- CombatWeaponsSystem
- MiniGamesAndEconomySystem
- Vector2
- Texture
- VehicleInstance
- Mesh
- Object3D
- Material
- Vector4
- VFXHudAndAudioSystem
- VFXHudAndAudioSystem
- PMREMGenerator
- Ray
- .applyScenePreset
- KeyframeTrack
- KeyframeTrack
- Material
- Audio
- Vector2
- Sphere
- Sphere
- Vector4
- Audio
- Color
- Box3
- Color
- .setAttribute
- Matrix4
- WebGLTextures
- BatchedMesh
- .applyScenePreset
- WebGLTextures
- CameraRig
- SaveGameBlob
- initGLContext
- WebGLRenderer
- engine_types.h
- BufferAttribute
- WebGLRenderer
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
- BufferAttribute
- WebXRManager
- UpdateDrawFrame
- Path
- WebGLProgram
- Matrix3
- FileLoader
- LineBasicMaterial
- WebXRManager
- InterleavedBufferAttribute
- Quaternion
- Line
- Plane
- AGENT 3: Camera System + UI Menus
- MissionRecord
- ParticleInstance
- Texture
- PropertyBinding
- Matrix3
- WebGLState
- PropertyBinding
- Frustum
- AGENT 4: Save/Load Persistence System
- RoadWaypoint
- Box2
- Path
- .constructor
- InterleavedBuffer
- .constructor
- BatchedMesh
- Box2
- Euler
- WebGLPrograms
- Triangle
- WebGLRenderList
- Light
- Plane
- .constructor
- BuildingInstance
- Frustum
- Ray
- arraysEqual
- .parseObject
- AnimationClip
- Layers
- AudioListener
- WebXRController
- .copy
- LightShadow
- PropertyMixer
- arraysEqual
- AnimationClip
- AudioListener
- WebGLRenderList
- main.js
- AnimationMixer
- PerspectiveCamera
- Loader
- .normalize
- Curve
- AnimationMixer
- PerspectiveCamera
- .normalize
- PropertyMixer
- ViceAudioEngine
- ViceAudioEngine
- WebGLUniforms
- CubicBezierCurve
- addShape
- WebGLUniforms
- WebXRController
- WebGLUniformsGroups
- .parse
- ObjectLoader
- InterleavedBufferAttribute
- QuadraticBezierCurve
- Curve
- Euler
- Layers
- VehicleSpec
- .update
- denormalize
- PolyhedronGeometry
- InterleavedBuffer
- LoadingManager
- SphericalHarmonics3
- PolyhedronGeometry
- LoadingManager
- SphericalHarmonics3
- WebGLShadowMap
- WebGLMaterials
- WebGLMaterials
- CommodityRecord
- WebGLAttributes
- ImageLoader
- Line3
- .render
- WebGLShadowMap
- Line3
- Skeleton
- EventDispatcher
- .constructor
- CurvePath
- EventDispatcher
- InstancedMesh
- image_edge_proc.cpp
- KeyBindings
- PlayerSaveBlob
- VehicleType
- CurvePath
- Shape
- OrthographicCamera
- RenderTarget
- WebGLUniformsGroups
- Shape
- addShape
- MeshPhysicalMaterial
- WebGLIndexedBufferRenderer
- WebGLPrograms
- WebGLShaderCache
- GameUIState
- MeshPhysicalMaterial
- .clamp
- disable
- createElementNS
- update
- SplineCurve
- LineCurve
- LineCurve3
- LOD
- .constructor
- Raycaster
- LineCurve
- LineCurve3
- EllipseCurve
- BoxGeometry
- Composite
- .parse
- WebGLClipping
- EllipseCurve
- Composite
- OrthographicCamera
- Spherical
- WebGLClipping
- AnimationObjectGroup
- Cylindrical
- flatten
- MeshBasicMaterial
- PointLight
- AnimationObjectGroup
- WebGLGeometries
- SplineCurve
- Cylindrical
- server.js
- CatmullRomCurve3
- CompressedTexture
- CylinderGeometry
- createElementNS
- InstancedInterleavedBuffer
- CubicBezierCurve
- CubicBezierCurve3
- QuadraticBezierCurve
- QuadraticBezierCurve3
- Output Format
- map-generator-prompt.md
- Sprite
- VideoTexture
- ExtrudeGeometry
- RenderTarget
- repomix
- AudioAnalyser
- cloneUniforms
- Data3DTexture
- _points
- Grand Theft Argon
- Uniform
- ConeGeometry

## God Nodes (most connected - your core abstractions)
1. `Vector3` - 114 edges
2. `Vector3` - 114 edges
3. `Vector2` - 89 edges
4. `Vector2` - 89 edges
5. `ViceCityWorld` - 88 edges
6. `ViceCityWorld` - 87 edges
7. `VehicleTrafficPoliceSystem` - 69 edges
8. `Object3D` - 68 edges
9. `Object3D` - 68 edges
10. `VehicleTrafficPoliceSystem` - 68 edges

## Surprising Connections (you probably didn't know these)
- `File 1: `include/camera_system.h` [MODIFY]` --references--> `CameraRig`  [INFERRED]
  .agents/agents/camera_ui/agent.md → native_engine/include/engine_types.h
- `File 1: `include/camera_system.h` [MODIFY]` --references--> `CameraMode`  [INFERRED]
  .agents/agents/camera_ui/agent.md → native_engine/include/engine_types.h
- `VehicleSystem::TriggerHeat()` --references--> `GameEngineState`  [EXTRACTED]
  native_engine/src/vehicle_system.cpp → native_engine/include/engine_types.h
- `SaveSystem::LoadGame()` --references--> `CommodityRecord`  [EXTRACTED]
  native_engine/src/save_system.cpp → native_engine/include/engine_types.h
- `SaveSystem::SaveGame()` --references--> `CommodityRecord`  [EXTRACTED]
  native_engine/src/save_system.cpp → native_engine/include/engine_types.h

## Import Cycles
- None detected.

## Communities (253 total, 122 thin omitted)

### Community 0 - "three.module.js"
Cohesion: 0.01
Nodes (228): _addedEvent, _alignedPosition, AnimationUtils, arrayCacheF32, arrayCacheI32, _axis, _axisDirections, _basePosition (+220 more)

### Community 1 - "bundle.js"
Cohesion: 0.03
Nodes (56): createCabinGlassTexture(), createCelGradientTexture(), createRadialGlowTexture(), createShadowBlobTexture(), CubicBezier(), CubicBezierP0(), CubicBezierP1(), CubicBezierP2() (+48 more)

### Community 2 - "BufferGeometry"
Cohesion: 0.03
Nodes (30): AxesHelper, Box3Helper, buildPlane(), BoxHelper, BufferGeometry, convertBufferAttribute(), getArrayBuffer(), getInterleavedBuffer() (+22 more)

### Community 7 - "VehicleTrafficPoliceSystem"
Cohesion: 0.08
Nodes (11): clamp(), createCabinGlassTexture(), createCelGradientTexture(), createRadialGlowTexture(), createShadowBlobTexture(), lerpAngle(), TRAFFIC_ROSTER, VEHICLE_SPECS (+3 more)

### Community 8 - ".parseObject"
Cohesion: 0.04
Nodes (15): AmbientLight, DataTexture, DirectionalLight, Fog, FogExp2, HemisphereLight, Light, LightProbe (+7 more)

### Community 9 - "VehicleTrafficPoliceSystem"
Cohesion: 0.09
Nodes (4): lerpAngle(), VehicleTrafficPoliceSystem, vehicle, wrapAngle()

### Community 10 - "GameEngineState"
Cohesion: 0.04
Nodes (45): GameEngineState, activeCopsCount, activeMissionIndex, activeVehicleIndex, bustedTimer, calloutColorB, calloutColorG, calloutColorR (+37 more)

### Community 11 - "AnimationAction"
Cohesion: 0.05
Nodes (22): AnimationAction, GLBufferAttribute, WebGLBindingStates(), bindVertexArrayObject(), createBindingState(), createVertexArrayObject(), deleteVertexArrayObject(), disableUnusedAttributes() (+14 more)

### Community 12 - "AnimationAction"
Cohesion: 0.05
Nodes (22): AnimationAction, GLBufferAttribute, WebGLBindingStates(), bindVertexArrayObject(), createBindingState(), createVertexArrayObject(), deleteVertexArrayObject(), disableUnusedAttributes() (+14 more)

### Community 13 - "Loader"
Cohesion: 0.04
Nodes (17): AnimationLoader, AudioLoader, BufferGeometryLoader, CompressedTextureLoader, CubeTextureLoader, loadTexture(), DataTextureLoader, FileLoader (+9 more)

### Community 16 - "Object3D"
Cohesion: 0.05
Nodes (3): DirectionalLightShadow, Object3D, SpotLightShadow

### Community 20 - "Texture"
Cohesion: 0.04
Nodes (20): absNumericalSort(), CanvasTexture, CompressedArrayTexture, CompressedCubeTexture, CompressedTexture, CubeTexture, Data3DTexture, DataArrayTexture (+12 more)

### Community 21 - "VehicleInstance"
Cohesion: 0.06
Nodes (37): VehicleInstance, active, aiSteerBias, currentWaypointIndex, driftAngle, driftTimer, forwardSpeed, health (+29 more)

### Community 22 - "Mesh"
Cohesion: 0.05
Nodes (11): ArrowHelper, CylinderGeometry, DirectionalLightHelper, HemisphereLightHelper, Line, LOD, Mesh, MeshBasicMaterial (+3 more)

### Community 24 - "Material"
Cohesion: 0.05
Nodes (12): LineDashedMaterial, Material, MeshDepthMaterial, MeshDistanceMaterial, MeshLambertMaterial, MeshMatcapMaterial, MeshNormalMaterial, MeshPhongMaterial (+4 more)

### Community 28 - "PMREMGenerator"
Cohesion: 0.08
Nodes (20): BoxGeometry, cloneUniforms(), cloneUniformsGroups(), _createPlanes(), _createRenderTarget(), CubeCamera, _getBlurShader(), _getCommonVertexShader() (+12 more)

### Community 29 - "Ray"
Cohesion: 0.07
Nodes (5): CatmullRomCurve3, checkGeometryIntersection(), Ray, testPoint(), Triangle

### Community 31 - "KeyframeTrack"
Cohesion: 0.06
Nodes (14): BooleanKeyframeTrack, ColorKeyframeTrack, convertArray(), CubicInterpolant, DiscreteInterpolant, Interpolant, isTypedArray(), KeyframeTrack (+6 more)

### Community 32 - "KeyframeTrack"
Cohesion: 0.06
Nodes (14): BooleanKeyframeTrack, ColorKeyframeTrack, convertArray(), CubicInterpolant, DiscreteInterpolant, Interpolant, isTypedArray(), KeyframeTrack (+6 more)

### Community 33 - "Material"
Cohesion: 0.06
Nodes (12): LineDashedMaterial, Material, MeshDepthMaterial, MeshDistanceMaterial, MeshLambertMaterial, MeshMatcapMaterial, MeshNormalMaterial, MeshPhongMaterial (+4 more)

### Community 34 - "Audio"
Cohesion: 0.06
Nodes (3): Audio, AudioAnalyser, PositionalAudio

### Community 36 - "Sphere"
Cohesion: 0.09
Nodes (3): InstancedBufferAttribute, InstancedMesh, Sphere

### Community 37 - "Sphere"
Cohesion: 0.09
Nodes (3): Camera, SkinnedMesh, Sphere

### Community 40 - "Color"
Cohesion: 0.07
Nodes (4): Color, hue2rgb(), LinearToSRGB(), SRGBToLinear()

### Community 42 - "Color"
Cohesion: 0.07
Nodes (4): Color, hue2rgb(), LinearToSRGB(), SRGBToLinear()

### Community 43 - ".setAttribute"
Cohesion: 0.07
Nodes (14): buildPlane(), CircleGeometry, _createPlanes(), generateCap(), generateTorso(), Float32BufferAttribute, isUniqueEdge(), LatheGeometry (+6 more)

### Community 44 - "Matrix4"
Cohesion: 0.06
Nodes (4): Bone, extractFromCache(), Matrix4, Skeleton

### Community 45 - "WebGLTextures"
Cohesion: 0.12
Nodes (36): isPowerOfTwo(), WebGLTextures(), createCanvas(), deallocateRenderTarget(), deallocateTexture(), deleteTexture(), filterFallback(), generateMipmap() (+28 more)

### Community 46 - "BatchedMesh"
Cohesion: 0.08
Nodes (7): BatchedMesh, CameraHelper, addLine(), addPoint(), copyAttributeData(), EdgesGeometry, setPoint()

### Community 48 - "WebGLTextures"
Cohesion: 0.12
Nodes (36): isPowerOfTwo(), WebGLTextures(), createCanvas(), deallocateRenderTarget(), deallocateTexture(), deleteTexture(), filterFallback(), generateMipmap() (+28 more)

### Community 49 - "CameraRig"
Cohesion: 0.06
Nodes (30): CameraSystem, DISTANCE_PRESETS, MOUSE_SENSITIVITY, PITCH_MAX, PITCH_MIN, CameraRig, actualDistance, distanceIndex (+22 more)

### Community 50 - "SaveGameBlob"
Cohesion: 0.07
Nodes (23): SaveGameBlob, commodities, header, missions, player, playTimeSeconds, reserved, weapons (+15 more)

### Community 51 - "initGLContext"
Cohesion: 0.08
Nodes (22): WebGLCapabilities(), WebGLCubeMaps(), get(), mapTextureMapping(), onTextureDispose(), WebGLCubeUVMaps(), get(), isCubeTextureComplete() (+14 more)

### Community 53 - "engine_types.h"
Cohesion: 0.08
Nodes (17): MissionState, Active, Briefing, Completed, Failed, Inactive, MissionType, FollowTarget (+9 more)

### Community 54 - "BufferAttribute"
Cohesion: 0.06
Nodes (9): BufferAttribute, Float64BufferAttribute, Int16BufferAttribute, Int32BufferAttribute, Int8BufferAttribute, Uint16BufferAttribute, Uint32BufferAttribute, Uint8BufferAttribute (+1 more)

### Community 56 - "earcutLinked"
Cohesion: 0.09
Nodes (32): addContour(), compareX(), cureLocalIntersections(), earcutLinked(), eliminateHole(), eliminateHoles(), filterPoints(), findHoleBridge() (+24 more)

### Community 57 - "earcutLinked"
Cohesion: 0.09
Nodes (32): addContour(), compareX(), cureLocalIntersections(), earcutLinked(), eliminateHole(), eliminateHoles(), filterPoints(), findHoleBridge() (+24 more)

### Community 58 - "initGLContext"
Cohesion: 0.08
Nodes (21): WebGLCapabilities(), WebGLCubeMaps(), get(), mapTextureMapping(), onTextureDispose(), WebGLCubeUVMaps(), get(), isCubeTextureComplete() (+13 more)

### Community 61 - "WebGLState"
Cohesion: 0.09
Nodes (12): WebGLState(), ColorBuffer(), DepthBuffer(), disable(), enable(), setBlending(), setCullFace(), setFlipSided() (+4 more)

### Community 62 - "NPCInstance"
Cohesion: 0.07
Nodes (29): NPCInstance, active, equippedWeapon, health, isCop, posX, posY, posZ (+21 more)

### Community 64 - "BufferGeometry"
Cohesion: 0.10
Nodes (8): BufferGeometry, CameraHelper, addLine(), addPoint(), copyAttributeData(), EdgesGeometry, setPoint(), TorusKnotGeometry

### Community 65 - "Mesh"
Cohesion: 0.12
Nodes (9): _getBlurShader(), _getCommonVertexShader(), _getCubemapMaterial(), _getEquirectMaterial(), Mesh, PMREMGenerator, RawShaderMaterial, _setViewport() (+1 more)

### Community 66 - "BufferAttribute"
Cohesion: 0.07
Nodes (9): BufferAttribute, Float64BufferAttribute, Int16BufferAttribute, Int32BufferAttribute, Int8BufferAttribute, Uint16BufferAttribute, Uint32BufferAttribute, Uint8BufferAttribute (+1 more)

### Community 67 - "WebXRManager"
Cohesion: 0.09
Nodes (11): WebGLAnimation(), onAnimationFrame(), onAnimationFrame(), projectObject(), WebXRManager, onAnimationFrame(), onInputSourcesChange(), onSessionEnd() (+3 more)

### Community 68 - "UpdateDrawFrame"
Cohesion: 0.08
Nodes (7): AudioVFXSystem, CombatSystem, EconomySystem, WorldSystem, EngineInit(), main(), UpdateDrawFrame()

### Community 69 - "Path"
Cohesion: 0.11
Nodes (3): CapsuleGeometry, Path, ShapePath

### Community 70 - "WebGLProgram"
Cohesion: 0.08
Nodes (25): fetchAttributeLocations(), filterEmptyLine(), generateCubeUVSize(), generateDefines(), generateEnvMapBlendingDefine(), generateEnvMapModeDefine(), generateEnvMapTypeDefine(), generateExtensions() (+17 more)

### Community 72 - "FileLoader"
Cohesion: 0.10
Nodes (7): AnimationLoader, BufferGeometryLoader, DataTextureLoader, FileLoader, readData(), HttpError, LoaderUtils

### Community 73 - "LineBasicMaterial"
Cohesion: 0.09
Nodes (9): AxesHelper, Box3Helper, getBoneList(), GridHelper, LineBasicMaterial, LineSegments, PolarGridHelper, SkeletonHelper (+1 more)

### Community 74 - "WebXRManager"
Cohesion: 0.11
Nodes (11): WebGLAnimation(), onAnimationFrame(), onAnimationFrame(), WebXRManager, onAnimationFrame(), onInputSourcesChange(), onSessionEnd(), onSessionEvent() (+3 more)

### Community 75 - "InterleavedBufferAttribute"
Cohesion: 0.09
Nodes (3): denormalize(), fromHalfFloat(), InterleavedBufferAttribute

### Community 77 - "Line"
Cohesion: 0.10
Nodes (5): ArrowHelper, DirectionalLightHelper, HemisphereLightHelper, Line, PlaneHelper

### Community 79 - "AGENT 3: Camera System + UI Menus"
Cohesion: 0.08
Nodes (23): A. Mode Toggle Input (Main Loop Integration), AGENT 3: Camera System + UI Menus, B. New: DrawPauseMenu() Implementation, B. ThirdPersonLocked Implementation, C. Helper Function: Raycast Occlusion, C. Update main.cpp Game Loop, Compile Test, 🚨 CRITICAL NOTES (+15 more)

### Community 80 - "MissionRecord"
Cohesion: 0.14
Nodes (14): MissionRecord, elapsed, state, targetX, targetZ, timeLimit, type, MissionSystem (+6 more)

### Community 81 - "ParticleInstance"
Cohesion: 0.12
Nodes (21): ParticleInstance, active, colorA, colorB, colorG, colorR, life, maxLife (+13 more)

### Community 82 - "Texture"
Cohesion: 0.09
Nodes (6): CanvasTexture, CubeTexture, DepthTexture, FramebufferTexture, Texture, warnOnce()

### Community 87 - "Frustum"
Cohesion: 0.10
Nodes (3): Frustum, LightShadow, PointLightShadow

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
Cohesion: 0.14
Nodes (17): checkMaterialsReady(), deallocateMaterial(), getProgram(), getTargetPixelRatio(), getUniformList(), markUniformsLightsNeedsUpdate(), materialNeedsLights(), onContextCreationError() (+9 more)

### Community 93 - "InterleavedBuffer"
Cohesion: 0.10
Nodes (4): generateUUID(), InstancedInterleavedBuffer, InterleavedBuffer, Sprite

### Community 94 - ".constructor"
Cohesion: 0.14
Nodes (18): checkMaterialsReady(), deallocateMaterial(), getProgram(), getTargetPixelRatio(), getUniformList(), markUniformsLightsNeedsUpdate(), materialNeedsLights(), onContextCreationError() (+10 more)

### Community 98 - "WebGLPrograms"
Cohesion: 0.12
Nodes (9): WebGLPrograms(), acquireProgram(), getChannel(), getParameters(), getProgramCacheKey(), getProgramCacheKeyBooleans(), getProgramCacheKeyParameters(), WebGLShaderCache (+1 more)

### Community 99 - "Triangle"
Cohesion: 0.12
Nodes (3): checkGeometryIntersection(), checkIntersection(), Triangle

### Community 100 - "WebGLRenderList"
Cohesion: 0.10
Nodes (12): CubicPoly(), init(), shadowCastingAndTexturingLightsFirst(), ShadowUniformsCache(), UniformsCache(), WebGLLights(), setup(), WebGLRenderList() (+4 more)

### Community 101 - "Light"
Cohesion: 0.10
Nodes (5): DirectionalLight, HemisphereLight, Light, LightProbe, RectAreaLight

### Community 103 - ".constructor"
Cohesion: 0.15
Nodes (16): applyRadius(), azimuth(), correctSeam(), correctUV(), correctUVs(), generateUVs(), getVertexByIndex(), inclination() (+8 more)

### Community 104 - "BuildingInstance"
Cohesion: 0.12
Nodes (17): BuildingInstance, active, districtId, height, maxX, maxZ, minX, minZ (+9 more)

### Community 107 - "arraysEqual"
Cohesion: 0.21
Nodes (19): allocTexUnits(), arraysEqual(), copyArray(), setValueM2(), setValueM3(), setValueM4(), setValueT1Array(), setValueT2DArrayArray() (+11 more)

### Community 108 - ".parseObject"
Cohesion: 0.11
Nodes (5): AmbientLight, Fog, FogExp2, LineLoop, Scene

### Community 109 - "AnimationClip"
Cohesion: 0.13
Nodes (7): AnimationClip, flattenJSON(), getKeyframeOrder(), getTrackTypeForValueTypeName(), NumberKeyframeTrack, parseKeyframeTrack(), sortedArray()

### Community 110 - "Layers"
Cohesion: 0.12
Nodes (4): ascSort(), intersectObject(), Layers, Raycaster

### Community 111 - "AudioListener"
Cohesion: 0.13
Nodes (4): AudioContext, AudioListener, Clock, now()

### Community 114 - "LightShadow"
Cohesion: 0.11
Nodes (3): LightShadow, SpotLight, SpotLightShadow

### Community 116 - "arraysEqual"
Cohesion: 0.21
Nodes (19): allocTexUnits(), arraysEqual(), copyArray(), setValueM2(), setValueM3(), setValueM4(), setValueT1Array(), setValueT2DArrayArray() (+11 more)

### Community 117 - "AnimationClip"
Cohesion: 0.13
Nodes (7): AnimationClip, flattenJSON(), getKeyframeOrder(), getTrackTypeForValueTypeName(), NumberKeyframeTrack, parseKeyframeTrack(), sortedArray()

### Community 118 - "AudioListener"
Cohesion: 0.13
Nodes (4): AudioContext, AudioListener, Clock, now()

### Community 119 - "WebGLRenderList"
Cohesion: 0.12
Nodes (8): CubicPoly(), init(), MultiDrawRenderList, WebGLRenderList(), getNextRenderItem(), push(), unshift(), WebGLRenderState()

### Community 120 - "main.js"
Cohesion: 0.11
Nodes (15): AVIATION_GPS_TARGETS, COMBO_LABELS, COMMODITIES, DEALERS, EASTER_EGG_DEFS, RAMPAGE_DEFS, STASH_SPOTS, TIKI_PACKAGE_DEFS (+7 more)

### Community 122 - "PerspectiveCamera"
Cohesion: 0.16
Nodes (3): ArrayCamera, PerspectiveCamera, StereoCamera

### Community 123 - "Loader"
Cohesion: 0.11
Nodes (4): AudioLoader, CompressedTextureLoader, ImageBitmapLoader, Loader

### Community 127 - "PerspectiveCamera"
Cohesion: 0.16
Nodes (3): ArrayCamera, PerspectiveCamera, StereoCamera

### Community 132 - "WebGLUniforms"
Cohesion: 0.12
Nodes (8): addUniform(), getPureArraySetter(), getSingularSetter(), parseUniform(), PureArrayUniform, SingleUniform, StructuredUniform, WebGLUniforms

### Community 133 - "CubicBezierCurve"
Cohesion: 0.12
Nodes (7): CubicBezier(), CubicBezierCurve, CubicBezierCurve3, CubicBezierP0(), CubicBezierP1(), CubicBezierP2(), CubicBezierP3()

### Community 134 - "addShape"
Cohesion: 0.17
Nodes (11): ExtrudeGeometry, addShape(), addUV(), addVertex(), buildLidFaces(), buildSideFaces(), f3(), f4() (+3 more)

### Community 135 - "WebGLUniforms"
Cohesion: 0.12
Nodes (8): addUniform(), getPureArraySetter(), getSingularSetter(), parseUniform(), PureArrayUniform, SingleUniform, StructuredUniform, WebGLUniforms

### Community 137 - "WebGLUniformsGroups"
Cohesion: 0.18
Nodes (12): WebGLAttributes(), update(), updateBuffer(), WebGLUniformsGroups(), allocateBindingPointIndex(), createBuffer(), getUniformSize(), hasUniformChanged() (+4 more)

### Community 138 - ".parse"
Cohesion: 0.13
Nodes (6): convertBufferAttribute(), getArrayBuffer(), getInterleavedBuffer(), InstancedBufferGeometry, ShapeGeometry, addShape()

### Community 141 - "QuadraticBezierCurve"
Cohesion: 0.12
Nodes (6): QuadraticBezier(), QuadraticBezierCurve, QuadraticBezierCurve3, QuadraticBezierP0(), QuadraticBezierP1(), QuadraticBezierP2()

### Community 145 - "VehicleSpec"
Cohesion: 0.13
Nodes (15): VehicleSpec, accel, brake, driftGrip, height, isBoat, isPolice, length (+7 more)

### Community 146 - ".update"
Cohesion: 0.18
Nodes (7): arrayNeedsUint32(), BoxHelper, WebGLGeometries(), get(), getWireframeAttribute(), onGeometryDispose(), updateWireframeAttribute()

### Community 148 - "PolyhedronGeometry"
Cohesion: 0.13
Nodes (5): DodecahedronGeometry, IcosahedronGeometry, OctahedronGeometry, PolyhedronGeometry, TetrahedronGeometry

### Community 150 - "LoadingManager"
Cohesion: 0.15
Nodes (5): getTypedArray(), LoadingManager, deserializeImage(), loadImage(), deserializeImage()

### Community 152 - "PolyhedronGeometry"
Cohesion: 0.13
Nodes (5): DodecahedronGeometry, IcosahedronGeometry, OctahedronGeometry, PolyhedronGeometry, TetrahedronGeometry

### Community 153 - "LoadingManager"
Cohesion: 0.15
Nodes (5): getTypedArray(), LoadingManager, deserializeImage(), loadImage(), deserializeImage()

### Community 155 - "WebGLShadowMap"
Cohesion: 0.22
Nodes (12): _createRenderTarget(), floorPowerOfTwo(), renderObject(), renderObjects(), renderScene(), renderTransmissionPass(), WebGLRenderTarget, WebGLShadowMap() (+4 more)

### Community 156 - "WebGLMaterials"
Cohesion: 0.33
Nodes (14): WebGLMaterials(), refreshMaterialUniforms(), refreshTransformUniform(), refreshUniformsCommon(), refreshUniformsDash(), refreshUniformsDistance(), refreshUniformsLine(), refreshUniformsMatcap() (+6 more)

### Community 158 - "WebGLMaterials"
Cohesion: 0.33
Nodes (14): WebGLMaterials(), refreshMaterialUniforms(), refreshTransformUniform(), refreshUniformsCommon(), refreshUniformsDash(), refreshUniformsDistance(), refreshUniformsLine(), refreshUniformsMatcap() (+6 more)

### Community 159 - "CommodityRecord"
Cohesion: 0.27
Nodes (9): CommodityRecord, briefcaseQty, flags, marketPrice, vaultQty, EconomySystem::BuyCommodity(), EconomySystem::Init(), EconomySystem::SellCommodity() (+1 more)

### Community 160 - "WebGLAttributes"
Cohesion: 0.19
Nodes (5): CubeCamera, WebGLAttributes(), update(), updateBuffer(), WebGLCubeRenderTarget

### Community 161 - "ImageLoader"
Cohesion: 0.18
Nodes (7): CubeTextureLoader, loadTexture(), ImageLoader, onImageError(), onImageLoad(), removeEventListeners(), TextureLoader

### Community 163 - ".render"
Cohesion: 0.15
Nodes (5): WebGLBufferRenderer(), renderMultiDraw(), WebGLIndexedBufferRenderer(), renderMultiDraw(), projectObject()

### Community 164 - "WebGLShadowMap"
Cohesion: 0.24
Nodes (10): floorPowerOfTwo(), renderObject(), renderObjects(), renderScene(), renderTransmissionPass(), WebGLRenderTarget, WebGLShadowMap(), getDepthMaterial() (+2 more)

### Community 168 - ".constructor"
Cohesion: 0.30
Nodes (11): applyRadius(), azimuth(), correctSeam(), correctUV(), correctUVs(), generateUVs(), getVertexByIndex(), inclination() (+3 more)

### Community 172 - "image_edge_proc.cpp"
Cohesion: 0.24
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

### Community 180 - "WebGLUniformsGroups"
Cohesion: 0.33
Nodes (9): WebGLUniformsGroups(), allocateBindingPointIndex(), createBuffer(), getUniformSize(), hasUniformChanged(), onUniformsGroupsDispose(), prepareUniformsGroup(), update() (+1 more)

### Community 182 - "addShape"
Cohesion: 0.31
Nodes (9): addShape(), addUV(), addVertex(), buildLidFaces(), buildSideFaces(), f3(), f4(), getBevelVec() (+1 more)

### Community 184 - "WebGLIndexedBufferRenderer"
Cohesion: 0.18
Nodes (4): WebGLBufferRenderer(), renderMultiDraw(), WebGLIndexedBufferRenderer(), renderMultiDraw()

### Community 185 - "WebGLPrograms"
Cohesion: 0.24
Nodes (7): WebGLPrograms(), acquireProgram(), getChannel(), getParameters(), getProgramCacheKey(), getProgramCacheKeyBooleans(), getProgramCacheKeyParameters()

### Community 187 - "GameUIState"
Cohesion: 0.20
Nodes (10): GameUIState, AudioVideoSettings, ControlRemap, GameOver, Gameplay, MissionBriefing, PauseMenu, PdaEconomy (+2 more)

### Community 192 - "disable"
Cohesion: 0.38
Nodes (10): DepthBuffer(), disable(), enable(), setBlending(), setCullFace(), setFlipSided(), setMaterial(), setPolygonOffset() (+2 more)

### Community 194 - "createElementNS"
Cohesion: 0.27
Nodes (7): createCanvasElement(), createElementNS(), onImageError(), onImageLoad(), removeEventListeners(), ImageUtils, serializeImage()

### Community 195 - "update"
Cohesion: 0.22
Nodes (6): absNumericalSort(), DataArrayTexture, numericalSort(), WebGLArrayRenderTarget, WebGLMorphtargets(), update()

### Community 200 - ".constructor"
Cohesion: 0.31
Nodes (5): TubeGeometry, generateBufferData(), generateIndices(), generateSegment(), generateUVs()

### Community 201 - "Raycaster"
Cohesion: 0.28
Nodes (3): ascSort(), intersectObject(), Raycaster

### Community 206 - "BoxGeometry"
Cohesion: 0.29
Nodes (6): BoxGeometry, getUnlitUniformColorSpace(), WebGLBackground(), render(), setClear(), refreshFogUniforms()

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
Cohesion: 0.38
Nodes (6): arrayNeedsUint32(), WebGLGeometries(), get(), getWireframeAttribute(), onGeometryDispose(), updateWireframeAttribute()

### Community 226 - "CompressedTexture"
Cohesion: 0.33
Nodes (3): CompressedArrayTexture, CompressedCubeTexture, CompressedTexture

### Community 228 - "createElementNS"
Cohesion: 0.40
Nodes (4): createCanvasElement(), createElementNS(), ImageUtils, serializeImage()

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
- **246 isolated node(s):** `DISTANCE_PRESETS`, `PITCH_MIN`, `PITCH_MAX`, `MOUSE_SENSITIVITY`, `TitleScreen` (+241 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2326 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **122 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Vector3` connect `Vector3` to `three.module.js`, `addShape`, `.parse`, `SphericalHarmonics3`, `Sphere`, `.constructor`, `.setAttribute`, `WebGLTextures`, `Matrix4`, `.clamp`, `BufferGeometry`, `Mesh`, `.constructor`, `WebXRManager`, `.parse`, `PointLight`, `.constructor`, `CatmullRomCurve3`, `Euler`, `Triangle`, `WebGLRenderList`, `Ray`, `WebXRController`, `Curve`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **What connects `DISTANCE_PRESETS`, `PITCH_MIN`, `PITCH_MAX` to the rest of the system?**
  _246 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `three.module.js` be split into smaller, more focused modules?**
  _Cohesion score 0.007325812873258129 - nodes in this community are weakly interconnected._
- **Why does `CombatWeaponsSystem` connect `CombatWeaponsSystem` to `main.js`, `.applyScenePreset`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `bundle.js` be split into smaller, more focused modules?**
  _Cohesion score 0.025442477876106196 - nodes in this community are weakly interconnected._
- **Why does `ViceCityWorld` connect `ViceCityWorld` to `main.js`, `.applyScenePreset`, `MiniGamesAndEconomySystem`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `BufferGeometry` be split into smaller, more focused modules?**
  _Cohesion score 0.031777231777231775 - nodes in this community are weakly interconnected._