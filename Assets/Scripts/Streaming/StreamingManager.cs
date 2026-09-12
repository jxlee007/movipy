using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace GTAIndia.Streaming
{
    /// <summary>
    /// Configuration and state representation for a streamable district sector.
    /// </summary>
    [Serializable]
    public class DistrictSector
    {
        [Tooltip("Exact name of the scene asset in Build Settings")]
        public string sceneName;

        [Tooltip("World-space center position of this district sector")]
        public Vector3 sectorCenter;

        [Tooltip("Distance from player where async loading is initiated")]
        public float loadRadius = 150f;

        [Tooltip("Distance from player where async unloading is initiated (must be > loadRadius to prevent thrashing)")]
        public float unloadRadius = 200f;

        // Runtime state tracking
        [NonSerialized] public bool isLoaded;
        [NonSerialized] public bool isLoading;
        [NonSerialized] public bool isUnloading;
        [NonSerialized] public float lastDistanceToPlayer;
    }

    /// <summary>
    /// Production-ready asynchronous district scene streaming manager.
    /// Optimized for low-spec systems (i3 CPU, SSD, 12GB RAM).
    /// Prevents frame spikes by queueing async loads and applying hysteresis.
    /// </summary>
    public class StreamingManager : MonoBehaviour
    {
        public static StreamingManager Instance { get; private set; }

        [Header("Target Tracking")]
        [Tooltip("Reference to the player vehicle/rigidbody. If unassigned, automatically finds Rickshaw/Player.")]
        [SerializeField] private Transform playerTransform;

        [Header("Streaming Configuration")]
        [Tooltip("Maximum number of district sectors allowed in memory simultaneously.")]
        [Range(1, 5)]
        [SerializeField] private int maxActiveScenes = 3;

        [Tooltip("Interval (in seconds) between distance checks. Avoids per-frame overhead on low-spec CPUs.")]
        [Range(0.1f, 2f)]
        [SerializeField] private float checkInterval = 0.5f;

        [Tooltip("Thread priority for background loading. BelowNormal prevents rendering/physics frame hiccups while maintaining steady streaming.")]
        [SerializeField] private ThreadPriority backgroundPriority = ThreadPriority.BelowNormal;

        [Header("Sectors Setup")]
        [SerializeField] private List<DistrictSector> sectors = new List<DistrictSector>();

        // Events for downstream systems (NavMesh, Traffic AI, Lighting)
        public event Action<string> OnSectorLoaded;
        public event Action<string> OnSectorUnloaded;

        // Internal queues and bookkeeping
        private readonly Queue<DistrictSector> loadQueue = new Queue<DistrictSector>();
        private readonly Queue<DistrictSector> unloadQueue = new Queue<DistrictSector>();
        private readonly HashSet<string> activeLoadedScenes = new HashSet<string>();
        private bool isProcessingQueue;
        private Coroutine checkRoutine;

        public int LoadedSectorCount => activeLoadedScenes.Count;
        public IReadOnlyList<DistrictSector> Sectors => sectors;

        private void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(gameObject);
                return;
            }
            Instance = this;

            Application.backgroundLoadingPriority = backgroundPriority;
        }

        private void Start()
        {
            ValidatePlayerReference();
            SynchronizeInitialSceneState();

            checkRoutine = StartCoroutine(CheckDistanceLoop());
        }

        private void OnDestroy()
        {
            if (checkRoutine != null)
            {
                StopCoroutine(checkRoutine);
            }

            if (Instance == this)
            {
                Instance = null;
            }
        }

        private void ValidatePlayerReference()
        {
            if (playerTransform != null) return;

            // 1. Try finding player by Rickshaw GameObject or component
            GameObject rickshaw = GameObject.Find("Rickshaw");
            if (rickshaw != null)
            {
                playerTransform = rickshaw.transform;
                return;
            }

            // 2. Try finding by Player tag
            GameObject taggedPlayer = GameObject.FindGameObjectWithTag("Player");
            if (taggedPlayer != null)
            {
                playerTransform = taggedPlayer.transform;
                return;
            }

            // 3. Fallback to Main Camera
            if (Camera.main != null)
            {
                playerTransform = Camera.main.transform;
                Debug.LogWarning("[StreamingManager] Player reference not set; defaulting to Main Camera.");
            }
        }

        /// <summary>
        /// Scans already loaded scenes at startup to prevent double-loading
        /// or orphaned scene handles if scenes were open in editor.
        /// </summary>
        private void SynchronizeInitialSceneState()
        {
            int sceneCount = SceneManager.sceneCount;
            for (int i = 0; i < sceneCount; i++)
            {
                Scene scene = SceneManager.GetSceneAt(i);
                if (scene.isLoaded)
                {
                    DistrictSector sector = sectors.Find(s => s.sceneName == scene.name);
                    if (sector != null)
                    {
                        sector.isLoaded = true;
                        activeLoadedScenes.Add(sector.sceneName);
                        OnSectorLoaded?.Invoke(sector.sceneName);
                    }
                }
            }
        }

        /// <summary>
        /// Periodic check loop running at checkInterval seconds.
        /// Dramatically reduces CPU load compared to doing distance math in Update().
        /// </summary>
        private IEnumerator CheckDistanceLoop()
        {
            WaitForSeconds wait = new WaitForSeconds(checkInterval);

            while (true)
            {
                if (playerTransform == null)
                {
                    ValidatePlayerReference();
                }

                if (playerTransform != null)
                {
                    EvaluateSectors();
                }

                yield return wait;
            }
        }

        private void EvaluateSectors()
        {
            Vector3 playerPos = playerTransform.position;

            for (int i = 0; i < sectors.Count; i++)
            {
                DistrictSector sector = sectors[i];
                if (string.IsNullOrEmpty(sector.sceneName)) continue;

                float distance = Vector3.Distance(playerPos, sector.sectorCenter);
                sector.lastDistanceToPlayer = distance;

                // Load candidate: within loadRadius, not currently loaded or in-progress
                if (distance <= sector.loadRadius)
                {
                    if (!sector.isLoaded && !sector.isLoading)
                    {
                        QueueLoad(sector);
                    }
                }
                // Unload candidate: exceeded unloadRadius, currently loaded and not in-progress
                else if (distance >= sector.unloadRadius)
                {
                    if (sector.isLoaded && !sector.isUnloading)
                    {
                        QueueUnload(sector);
                    }
                }
            }

            // Memory guard: If we have reached or exceeded maxActiveScenes,
            // force unload of the furthest sector that is outside its load radius
            EnforceMaxSceneConstraint(playerPos);

            if (!isProcessingQueue)
            {
                StartCoroutine(ProcessQueuePipeline());
            }
        }

        private void EnforceMaxSceneConstraint(Vector3 playerPos)
        {
            int pendingActive = activeLoadedScenes.Count + loadQueue.Count - unloadQueue.Count;
            if (pendingActive <= maxActiveScenes) return;

            DistrictSector furthest = null;
            float maxDist = -1f;

            foreach (var sector in sectors)
            {
                if (sector.isLoaded && !sector.isUnloading && !unloadQueue.Contains(sector))
                {
                    float d = Vector3.Distance(playerPos, sector.sectorCenter);
                    if (d > sector.loadRadius && d > maxDist)
                    {
                        maxDist = d;
                        furthest = sector;
                    }
                }
            }

            if (furthest != null)
            {
                Debug.Log($"[StreamingManager] Memory safety triggered: Enforcing limit ({maxActiveScenes}). Unloading furthest sector: {furthest.sceneName}");
                QueueUnload(furthest);
            }
        }

        private void QueueLoad(DistrictSector sector)
        {
            if (!loadQueue.Contains(sector))
            {
                loadQueue.Enqueue(sector);
            }
        }

        private void QueueUnload(DistrictSector sector)
        {
            if (!unloadQueue.Contains(sector))
            {
                unloadQueue.Enqueue(sector);
            }
        }

        public Transform PlayerTransform
        {
            get => playerTransform;
            set => playerTransform = value;
        }

        /// <summary>
        /// Serialized async queue pipeline.
        /// Processes 1 async operation at a time to keep CPU & disk I/O smooth on i3 + SSD.
        /// </summary>
        private IEnumerator ProcessQueuePipeline()
        {
            isProcessingQueue = true;
            try
            {
                while (unloadQueue.Count > 0 || loadQueue.Count > 0)
                {
                    // Prioritize unloads first to free memory before loading new content
                    if (unloadQueue.Count > 0)
                    {
                        DistrictSector toUnload = unloadQueue.Dequeue();
                        yield return StartCoroutine(UnloadSectorAsync(toUnload));
                    }
                    else if (loadQueue.Count > 0)
                    {
                        DistrictSector toLoad = loadQueue.Dequeue();
                        yield return StartCoroutine(LoadSectorAsync(toLoad));
                    }

                    // Yield a frame between operations to allow GC and garbage cleanup
                    yield return null;
                }
            }
            finally
            {
                isProcessingQueue = false;
            }
        }

        private IEnumerator LoadSectorAsync(DistrictSector sector)
        {
            if (sector.isLoaded || sector.isLoading) yield break;

            sector.isLoading = true;

            // Verify scene exists in build settings
            if (!Application.CanStreamedLevelBeLoaded(sector.sceneName))
            {
                Debug.LogError($"[StreamingManager] Cannot stream scene '{sector.sceneName}'. Verify it is added and enabled in Build Settings!");
                sector.isLoading = false;
                yield break;
            }

            AsyncOperation asyncLoad = SceneManager.LoadSceneAsync(sector.sceneName, LoadSceneMode.Additive);
            if (asyncLoad != null)
            {
                asyncLoad.allowSceneActivation = true;
                while (!asyncLoad.isDone)
                {
                    yield return null;
                }
            }

            sector.isLoading = false;
            sector.isLoaded = true;
            activeLoadedScenes.Add(sector.sceneName);

            Debug.Log($"[StreamingManager] Sector loaded: {sector.sceneName} (Active: {activeLoadedScenes.Count})");
            OnSectorLoaded?.Invoke(sector.sceneName);
        }

        private IEnumerator UnloadSectorAsync(DistrictSector sector)
        {
            if (!sector.isLoaded || sector.isUnloading) yield break;

            sector.isUnloading = true;

            Scene sceneToUnload = SceneManager.GetSceneByName(sector.sceneName);
            if (!sceneToUnload.IsValid() || !sceneToUnload.isLoaded)
            {
                sector.isLoaded = false;
                sector.isUnloading = false;
                activeLoadedScenes.Remove(sector.sceneName);
                yield break;
            }

            AsyncOperation asyncUnload = SceneManager.UnloadSceneAsync(sceneToUnload);
            if (asyncUnload != null)
            {
                while (!asyncUnload.isDone)
                {
                    yield return null;
                }
            }

            sector.isUnloading = false;
            sector.isLoaded = false;
            activeLoadedScenes.Remove(sector.sceneName);

            Debug.Log($"[StreamingManager] Sector unloaded: {sector.sceneName} (Active: {activeLoadedScenes.Count})");
            OnSectorUnloaded?.Invoke(sector.sceneName);
        }

        /// <summary>
        /// Public API to add or configure sectors dynamically at runtime or in editor scripts.
        /// </summary>
        public void RegisterSector(string sceneName, Vector3 center, float loadRadius = 150f, float unloadRadius = 200f)
        {
            DistrictSector existing = sectors.Find(s => s.sceneName == sceneName);
            if (existing != null)
            {
                existing.sectorCenter = center;
                existing.loadRadius = loadRadius;
                existing.unloadRadius = unloadRadius;
                return;
            }

            sectors.Add(new DistrictSector
            {
                sceneName = sceneName,
                sectorCenter = center,
                loadRadius = loadRadius,
                unloadRadius = unloadRadius
            });
        }

#if UNITY_EDITOR
        private void OnDrawGizmosSelected()
        {
            if (sectors == null) return;

            foreach (var sector in sectors)
            {
                if (string.IsNullOrEmpty(sector.sceneName)) continue;

                // Center position marker
                Gizmos.color = sector.isLoaded ? Color.green : Color.cyan;
                Gizmos.DrawSphere(sector.sectorCenter, 3f);

                // Load radius (Yellow)
                Gizmos.color = new Color(1f, 0.92f, 0.016f, 0.4f);
                Gizmos.DrawWireSphere(sector.sectorCenter, sector.loadRadius);

                // Unload radius (Red)
                Gizmos.color = new Color(1f, 0.2f, 0.2f, 0.3f);
                Gizmos.DrawWireSphere(sector.sectorCenter, sector.unloadRadius);
            }
        }
#endif
    }
}
