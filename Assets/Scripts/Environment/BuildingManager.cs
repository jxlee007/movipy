// ============================================================================
// File: BuildingManager.cs
// Namespace: GTAIndia.Environment
// Description: Master manager responsible for reading OSM building CSV footprints,
//              instantiating optimized low-poly building geometry, verifying
//              world-space placement, and parenting under a single root GameObject.
//              Optimized for mobile / Intel HD 520 GPU.
// ============================================================================

using System.Collections.Generic;
using UnityEngine;
using GTAIndia.Data;

namespace GTAIndia.Environment
{
    /// <summary>
    /// Orchestrates loading, generation, and lifecycle management of OSM buildings.
    /// </summary>
    [DisallowMultipleComponent]
    public class BuildingManager : MonoBehaviour
    {
        public static BuildingManager Instance { get; private set; }

        [Header("Data Configuration")]
        [Tooltip("Relative or absolute path to the BuildingGridMap CSV file.")]
        [SerializeField] private string csvRelativePath = "Assets/Data/BuildingGridMap.csv";

        [Header("Hierarchy & Organization")]
        [Tooltip("Name of the root GameObject that will parent all instantiated buildings.")]
        [SerializeField] private string rootContainerName = "Buildings_FromOSM";

        [Header("Runtime Options")]
        [Tooltip("Automatically load and spawn buildings when Start() runs.")]
        [SerializeField] private bool loadOnStart = true;

        [Tooltip("Clear any existing generated buildings before spawning new ones.")]
        [SerializeField] private bool clearExistingOnLoad = true;

        private GameObject rootContainer;
        private readonly List<GameObject> spawnedBuildings = new List<GameObject>(160);
        private bool isLoaded;

        public int LoadedBuildingCount => spawnedBuildings.Count;
        public bool IsLoaded => isLoaded;
        public IReadOnlyList<GameObject> SpawnedBuildings => spawnedBuildings;

        private void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(gameObject);
                return;
            }
            Instance = this;
        }

        private void Start()
        {
            if (loadOnStart && !isLoaded)
            {
                LoadAndSpawnBuildings();
            }
        }

        private void OnDestroy()
        {
            if (Instance == this)
            {
                Instance = null;
            }
        }

        /// <summary>
        /// Loads the building CSV data and instantiates all building GameObjects under the root container.
        /// Can be called at runtime or from editor scripts / setup managers.
        /// </summary>
        [ContextMenu("Load And Spawn Buildings")]
        public void LoadAndSpawnBuildings()
        {
            if (clearExistingOnLoad)
            {
                ClearBuildings();
            }
            else if (isLoaded && spawnedBuildings.Count > 0)
            {
                Debug.LogWarning("[BuildingManager] Buildings are already loaded and clearExistingOnLoad is false. Skipping spawn.");
                return;
            }

            // 1. Load CSV data
            List<BuildingData> buildingDataList = BuildingDataLoader.LoadBuildingsFromCSV(csvRelativePath);
            if (buildingDataList == null || buildingDataList.Count == 0)
            {
                Debug.LogError($"[BuildingManager] Failed to load any building data from path: '{csvRelativePath}'.");
                return;
            }

            // 2. Prepare root hierarchy container
            if (rootContainer == null)
            {
                rootContainer = GameObject.Find(rootContainerName);
                if (rootContainer == null)
                {
                    rootContainer = new GameObject(rootContainerName);
                    rootContainer.transform.position = Vector3.zero;
                    rootContainer.transform.rotation = Quaternion.identity;
                }
            }

            // 3. Instantiate buildings
            Transform containerTransform = rootContainer.transform;
            int count = buildingDataList.Count;

            for (int i = 0; i < count; i++)
            {
                BuildingData data = buildingDataList[i];
                GameObject buildingObj = BuildingMeshGenerator.CreateBuildingFromData(data, containerTransform);

                if (buildingObj != null)
                {
                    spawnedBuildings.Add(buildingObj);
                }
            }

            isLoaded = true;

            // 4. Log required confirmation
            Debug.Log($"[BuildingManager] Loaded {spawnedBuildings.Count} buildings from OSM data.");

            // 5. Verification: check and log first 3 buildings
            VerifyInitialBuildings(buildingDataList);
        }

        /// <summary>
        /// Verifies coordinates and bounds of the first 3 buildings in the dataset for sanity checking.
        /// </summary>
        private void VerifyInitialBuildings(List<BuildingData> dataList)
        {
            int verifyCount = Mathf.Min(3, spawnedBuildings.Count);
            if (verifyCount == 0) return;

            System.Text.StringBuilder sb = new System.Text.StringBuilder();
            sb.AppendLine($"[BuildingManager] === VERIFICATION OF FIRST {verifyCount} OSM BUILDINGS ===");

            for (int i = 0; i < verifyCount; i++)
            {
                BuildingData data = dataList[i];
                GameObject obj = spawnedBuildings[i];

                Vector3 pos = obj.transform.position;
                BoxCollider col = obj.GetComponent<BoxCollider>();
                Vector3 colSize = col != null ? col.size : Vector3.zero;

                sb.AppendLine($"  [{i + 1}] ID: {data.buildingId} | Name: '{obj.name}' | " +
                              $"Pos: ({pos.x:F2}, {pos.y:F2}, {pos.z:F2}) (Expected Center: X={data.centerX:F2}, Z={data.centerZ:F2}, Y={data.height * 0.5f:F2}) | " +
                              $"Size: {colSize.x:F2}w x {colSize.y:F2}h x {colSize.z:F2}d (Expected: {data.width:F2}w x {data.height:F2}h x {data.depth:F2}d)");
            }

            Debug.Log(sb.ToString());
        }

        /// <summary>
        /// Destroys all spawned building GameObjects and cleans up the container.
        /// </summary>
        [ContextMenu("Clear Buildings")]
        public void ClearBuildings()
        {
            for (int i = 0; i < spawnedBuildings.Count; i++)
            {
                if (spawnedBuildings[i] != null)
                {
                    if (Application.isPlaying)
                    {
                        Destroy(spawnedBuildings[i]);
                    }
                    else
                    {
                        DestroyImmediate(spawnedBuildings[i]);
                    }
                }
            }

            spawnedBuildings.Clear();

            if (rootContainer != null)
            {
                if (Application.isPlaying)
                {
                    Destroy(rootContainer);
                }
                else
                {
                    DestroyImmediate(rootContainer);
                }
                rootContainer = null;
            }

            isLoaded = false;
        }
    }
}
