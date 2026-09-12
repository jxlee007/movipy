using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.AI;
using GTAIndia.Traffic;

namespace GTAIndia.EditorTools
{
    [System.Serializable]
    public class WaypointJsonEntry
    {
        public float x;
        public float y;
        public float z;
        public string type;
    }

    [System.Serializable]
    public class WaypointsJsonContainer
    {
        public List<WaypointJsonEntry> waypoints;
        public int count;
    }

    public static class TrafficSetupEditor
    {
        [MenuItem("GTA India/Traffic/Generate NPC Vehicle Prefab")]
        public static void GenerateNpcVehiclePrefab()
        {
            // 1. Ensure Materials
            Shader litShader = Shader.Find("Universal Render Pipeline/Lit");
            if (litShader == null) litShader = Shader.Find("Standard");

            string bodyMatPath = "Assets/Materials/Traffic_Vehicle.mat";
            Material bodyMat = AssetDatabase.LoadAssetAtPath<Material>(bodyMatPath);
            if (bodyMat == null)
            {
                bodyMat = new Material(litShader);
                bodyMat.color = new Color(0.95f, 0.75f, 0.05f); // Taxi Yellow
                AssetDatabase.CreateAsset(bodyMat, bodyMatPath);
            }

            string wheelMatPath = "Assets/Materials/Traffic_Wheel.mat";
            Material wheelMat = AssetDatabase.LoadAssetAtPath<Material>(wheelMatPath);
            if (wheelMat == null)
            {
                wheelMat = new Material(litShader);
                wheelMat.color = new Color(0.12f, 0.12f, 0.12f);
                AssetDatabase.CreateAsset(wheelMat, wheelMatPath);
            }

            string trimMatPath = "Assets/Materials/Traffic_Trim.mat";
            Material trimMat = AssetDatabase.LoadAssetAtPath<Material>(trimMatPath);
            if (trimMat == null)
            {
                trimMat = new Material(litShader);
                trimMat.color = new Color(0.15f, 0.15f, 0.18f);
                AssetDatabase.CreateAsset(trimMat, trimMatPath);
            }

            AssetDatabase.SaveAssets();

            // 2. Build Root GameObject
            GameObject root = new GameObject("NPC_Vehicle");
            root.layer = LayerMask.NameToLayer("Default");

            // Physics Rigidbody (Kinematic for lightweight collision & raycasts)
            Rigidbody rb = root.AddComponent<Rigidbody>();
            rb.isKinematic = true;
            rb.useGravity = false;

            // Box Collider
            BoxCollider boxCol = root.AddComponent<BoxCollider>();
            boxCol.center = new Vector3(0f, 0.75f, 0f);
            boxCol.size = new Vector3(1.6f, 1.4f, 3.2f);

            // NavMeshAgent
            NavMeshAgent agent = root.AddComponent<NavMeshAgent>();
            agent.radius = 0.85f;
            agent.height = 1.5f;
            agent.speed = 9f;
            agent.angularSpeed = 160f;
            agent.acceleration = 8f;
            agent.stoppingDistance = 2.5f;
            agent.autoBraking = false;
            agent.obstacleAvoidanceType = ObstacleAvoidanceType.LowQualityObstacleAvoidance;
            agent.avoidancePriority = 50;
            agent.enabled = false;

            // Visual Model Hierarchy
            GameObject visuals = new GameObject("Visuals");
            visuals.transform.SetParent(root.transform);
            visuals.transform.localPosition = Vector3.zero;

            // Chassis
            GameObject chassis = GameObject.CreatePrimitive(PrimitiveType.Cube);
            chassis.name = "Chassis";
            chassis.transform.SetParent(visuals.transform);
            chassis.transform.localPosition = new Vector3(0f, 0.5f, 0f);
            chassis.transform.localScale = new Vector3(1.5f, 0.6f, 3.0f);
            Object.DestroyImmediate(chassis.GetComponent<Collider>());
            MeshRenderer chassisRen = chassis.GetComponent<MeshRenderer>();
            chassisRen.sharedMaterial = bodyMat;

            // Cabin Roof
            GameObject cabin = GameObject.CreatePrimitive(PrimitiveType.Cube);
            cabin.name = "Cabin";
            cabin.transform.SetParent(visuals.transform);
            cabin.transform.localPosition = new Vector3(0f, 1.05f, -0.2f);
            cabin.transform.localScale = new Vector3(1.3f, 0.6f, 1.8f);
            Object.DestroyImmediate(cabin.GetComponent<Collider>());
            cabin.GetComponent<MeshRenderer>().sharedMaterial = trimMat;

            // Hood
            GameObject hood = GameObject.CreatePrimitive(PrimitiveType.Cube);
            hood.name = "Hood";
            hood.transform.SetParent(visuals.transform);
            hood.transform.localPosition = new Vector3(0f, 0.7f, 1.0f);
            hood.transform.localScale = new Vector3(1.4f, 0.35f, 0.9f);
            Object.DestroyImmediate(hood.GetComponent<Collider>());
            hood.GetComponent<MeshRenderer>().sharedMaterial = bodyMat;

            // 4 Wheels
            Vector3[] wheelPositions = new Vector3[]
            {
                new Vector3(-0.8f, 0.3f, 0.9f),
                new Vector3(0.8f, 0.3f, 0.9f),
                new Vector3(-0.8f, 0.3f, -0.9f),
                new Vector3(0.8f, 0.3f, -0.9f)
            };

            for (int i = 0; i < wheelPositions.Length; i++)
            {
                GameObject wheel = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                wheel.name = $"Wheel_{i}";
                wheel.transform.SetParent(visuals.transform);
                wheel.transform.localPosition = wheelPositions[i];
                wheel.transform.localRotation = Quaternion.Euler(0f, 0f, 90f);
                wheel.transform.localScale = new Vector3(0.6f, 0.15f, 0.6f);
                Object.DestroyImmediate(wheel.GetComponent<Collider>());
                wheel.GetComponent<MeshRenderer>().sharedMaterial = wheelMat;
            }

            // Headlights
            Material lightMat = new Material(litShader);
            lightMat.color = new Color(1f, 0.95f, 0.7f);
            Vector3[] lightPositions = new Vector3[]
            {
                new Vector3(-0.55f, 0.55f, 1.51f),
                new Vector3(0.55f, 0.55f, 1.51f)
            };
            for (int i = 0; i < lightPositions.Length; i++)
            {
                GameObject light = GameObject.CreatePrimitive(PrimitiveType.Cube);
                light.name = $"Headlight_{i}";
                light.transform.SetParent(visuals.transform);
                light.transform.localPosition = lightPositions[i];
                light.transform.localScale = new Vector3(0.2f, 0.12f, 0.05f);
                Object.DestroyImmediate(light.GetComponent<Collider>());
                light.GetComponent<MeshRenderer>().sharedMaterial = lightMat;
            }

            // TrafficAgent Component
            TrafficAgent trafficAgent = root.AddComponent<TrafficAgent>();
            SerializedObject so = new SerializedObject(trafficAgent);
            so.FindProperty("bodyRenderer").objectReferenceValue = chassisRen;
            so.FindProperty("baseSpeed").floatValue = 9f;
            so.FindProperty("turnSpeed").floatValue = 160f;
            so.FindProperty("accelerationRate").floatValue = 8f;
            so.FindProperty("forwardSensorDistance").floatValue = 8.5f;
            so.FindProperty("emergencyBrakeDistance").floatValue = 3.5f;
            so.ApplyModifiedProperties();

            // Save Prefab
            string prefabPath = "Assets/Prefabs/NPC_Vehicle.prefab";
            PrefabUtility.SaveAsPrefabAsset(root, prefabPath);
            Object.DestroyImmediate(root);

            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            Debug.Log($"[Phase 4] Generated NPC_Vehicle prefab at: {prefabPath}");
        }

        [MenuItem("GTA India/Traffic/Setup District 01 Waypoints")]
        public static void SetupDistrict01Waypoints()
        {
            string scenePath = "Assets/Scenes/District_01.unity";
            var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);

            GameObject waypointsRoot = GameObject.Find("Traffic_Waypoints");
            if (waypointsRoot == null)
            {
                Debug.LogError("Could not find Traffic_Waypoints in District_01!");
                return;
            }

            List<WaypointNode> nodes = new List<WaypointNode>();

            // If children don't exist yet, populate from Assets/Data/TrafficWaypoints.json
            if (waypointsRoot.transform.childCount == 0)
            {
                string jsonPath = "Assets/Data/TrafficWaypoints.json";
                TextAsset jsonAsset = AssetDatabase.LoadAssetAtPath<TextAsset>(jsonPath);
                if (jsonAsset != null)
                {
                    WaypointsJsonContainer data = JsonUtility.FromJson<WaypointsJsonContainer>(jsonAsset.text);
                    if (data != null && data.waypoints != null)
                    {
                        for (int i = 0; i < data.waypoints.Count; i++)
                        {
                            var wp = data.waypoints[i];
                            GameObject wpObj = new GameObject($"WP_{i:02d}");
                            wpObj.transform.SetParent(waypointsRoot.transform);
                            wpObj.transform.position = new Vector3(wp.x, wp.y, wp.z);

                            WaypointNode node = wpObj.AddComponent<WaypointNode>();
                            node.speedLimit = wp.type == "secondary" ? 13f : wp.type == "tertiary" ? 10f : 8f;
                            nodes.Add(node);
                            EditorUtility.SetDirty(wpObj);
                        }
                    }
                }
            }
            else
            {
                // Add WaypointNode to existing children
                for (int i = 0; i < waypointsRoot.transform.childCount; i++)
                {
                    Transform child = waypointsRoot.transform.GetChild(i);
                    WaypointNode node = child.GetComponent<WaypointNode>();
                    if (node == null)
                    {
                        node = child.gameObject.AddComponent<WaypointNode>();
                    }
                    node.neighbors.Clear();
                    nodes.Add(node);
                }
            }

            // Auto-stitch connections based on road proximity (<= 120m, max 3 links)
            float maxLinkDist = 120f;
            int maxLinks = 3;

            for (int i = 0; i < nodes.Count; i++)
            {
                WaypointNode current = nodes[i];
                List<WaypointNode> candidates = new List<WaypointNode>();

                for (int j = 0; j < nodes.Count; j++)
                {
                    if (i == j) continue;
                    float dist = Vector3.Distance(current.Position, nodes[j].Position);
                    if (dist <= maxLinkDist && !current.neighbors.Contains(nodes[j]))
                    {
                        candidates.Add(nodes[j]);
                    }
                }

                candidates.Sort((a, b) =>
                    Vector3.Distance(current.Position, a.Position)
                        .CompareTo(Vector3.Distance(current.Position, b.Position)));

                int linkCount = Mathf.Min(candidates.Count, maxLinks - current.neighbors.Count);
                for (int k = 0; k < linkCount; k++)
                {
                    current.neighbors.Add(candidates[k]);
                    if (!candidates[k].neighbors.Contains(current))
                    {
                        candidates[k].neighbors.Add(current);
                    }
                }

                if (current.neighbors.Count >= 3)
                {
                    current.isIntersection = true;
                }

                EditorUtility.SetDirty(current);
            }

            // Ensure WaypointManager exists in District_01
            GameObject wpManagerObj = GameObject.Find("WaypointManager");
            if (wpManagerObj == null)
            {
                wpManagerObj = new GameObject("WaypointManager");
            }
            WaypointManager wpManager = wpManagerObj.GetComponent<WaypointManager>();
            if (wpManager == null)
            {
                wpManager = wpManagerObj.AddComponent<WaypointManager>();
            }

            SerializedObject so = new SerializedObject(wpManager);
            SerializedProperty listProp = so.FindProperty("allWaypoints");
            listProp.ClearArray();
            for (int i = 0; i < nodes.Count; i++)
            {
                listProp.InsertArrayElementAtIndex(i);
                listProp.GetArrayElementAtIndex(i).objectReferenceValue = nodes[i];
            }
            so.ApplyModifiedProperties();

            EditorUtility.SetDirty(wpManagerObj);
            EditorUtility.SetDirty(waypointsRoot);
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);

            Debug.Log($"[Phase 4] Successfully configured {nodes.Count} waypoints with road graph links in District_01.");
        }

        [MenuItem("GTA India/Traffic/Setup SampleScene Traffic System")]
        public static void SetupSampleSceneTrafficSystem()
        {
            string scenePath = "Assets/Scenes/SampleScene.unity";
            var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);

            // 1. WaypointManager in SampleScene (for global coordination)
            GameObject wpObj = GameObject.Find("WaypointManager");
            if (wpObj == null)
            {
                wpObj = new GameObject("WaypointManager");
            }
            if (wpObj.GetComponent<WaypointManager>() == null)
            {
                wpObj.AddComponent<WaypointManager>();
            }

            // 2. TrafficManager in SampleScene
            GameObject trafficObj = GameObject.Find("TrafficManager");
            if (trafficObj == null)
            {
                trafficObj = new GameObject("TrafficManager");
            }
            TrafficManager trafficManager = trafficObj.GetComponent<TrafficManager>();
            if (trafficManager == null)
            {
                trafficManager = trafficObj.AddComponent<TrafficManager>();
            }

            // Load NPC vehicle prefab
            GameObject npcPrefab = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Prefabs/NPC_Vehicle.prefab");
            if (npcPrefab == null)
            {
                GenerateNpcVehiclePrefab();
                npcPrefab = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Prefabs/NPC_Vehicle.prefab");
            }

            GameObject rickshaw = GameObject.Find("Rickshaw");

            SerializedObject so = new SerializedObject(trafficManager);
            so.FindProperty("npcVehiclePrefab").objectReferenceValue = npcPrefab;
            so.FindProperty("poolCapacity").intValue = 25;
            so.FindProperty("targetActiveCount").intValue = 18;
            so.FindProperty("minSpawnDistance").floatValue = 45f;
            so.FindProperty("maxSpawnDistance").floatValue = 140f;
            so.FindProperty("despawnDistance").floatValue = 220f;
            if (rickshaw != null)
            {
                so.FindProperty("playerTransform").objectReferenceValue = rickshaw.transform;
            }
            so.ApplyModifiedProperties();

            EditorUtility.SetDirty(trafficObj);
            EditorUtility.SetDirty(wpObj);
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);

            Debug.Log("[Phase 4] Successfully configured TrafficManager in SampleScene.");
        }

        [MenuItem("GTA India/Traffic/Run Full Phase 4 Setup")]
        public static void RunFullPhase4Setup()
        {
            GenerateNpcVehiclePrefab();
            SetupDistrict01Waypoints();
            SetupSampleSceneTrafficSystem();
            Debug.Log(">>> PHASE 4 TRAFFIC SETUP COMPLETED SUCCESSFULLY! <<<");
        }
    }
}
