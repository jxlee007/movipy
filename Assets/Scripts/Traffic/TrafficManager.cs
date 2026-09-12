using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using GTAIndia.Streaming;

namespace GTAIndia.Traffic
{
    /// <summary>
    /// Central traffic coordinator and high-performance object pooling system.
    /// Manages 20-30 NPC vehicles, maintains population density around the player,
    /// and seamlessly coordinates with StreamingManager async district sector loading.
    /// CPU Budget: < 2ms per frame on low-spec Intel Core i3.
    /// </summary>
    public class TrafficManager : MonoBehaviour
    {
        public static TrafficManager Instance { get; private set; }

        [Header("Target Tracking")]
        [Tooltip("Transform of the player vehicle. Auto-finds Rickshaw if null.")]
        [SerializeField] private Transform playerTransform;

        [Header("Vehicle Pooling Configuration")]
        [Tooltip("Prefab instantiated for traffic vehicles.")]
        [SerializeField] private GameObject npcVehiclePrefab;

        [Tooltip("Total pre-allocated pool size (20-30 for i3 60fps target).")]
        [Range(10, 40)]
        [SerializeField] private int poolCapacity = 25;

        [Tooltip("Target number of simultaneously active vehicles around player.")]
        [Range(5, 30)]
        [SerializeField] private int targetActiveCount = 18;

        [Header("Spawning & Despawning Boundaries")]
        [Tooltip("Minimum distance from player for spawning (prevents popping in player view).")]
        [SerializeField] private float minSpawnDistance = 45f;

        [Tooltip("Maximum distance from player for spawning.")]
        [SerializeField] private float maxSpawnDistance = 140f;

        [Tooltip("Distance from player beyond which vehicles are recycled to pool.")]
        [SerializeField] private float despawnDistance = 220f;

        [Tooltip("Interval in seconds between traffic balance and despawn sweeps.")]
        [SerializeField] private float monitorInterval = 0.8f;

        // Object Pool Containers
        private readonly List<TrafficAgent> allAgents = new List<TrafficAgent>();
        private readonly List<TrafficAgent> activeAgents = new List<TrafficAgent>();
        private readonly Queue<TrafficAgent> inactivePool = new Queue<TrafficAgent>();

        private Coroutine monitorRoutine;
        private Transform poolContainer;
        private float despawnDistSq;

        public int ActiveCount => activeAgents.Count;
        public int TotalCount => allAgents.Count;

        private void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(gameObject);
                return;
            }
            Instance = this;

            despawnDistSq = despawnDistance * despawnDistance;
            CreatePoolHierarchy();
        }

        private void Start()
        {
            ValidatePlayer();
            HookStreamingEvents();
            InitializePool();

            monitorRoutine = StartCoroutine(TrafficMonitorLoop());
        }

        private void OnDestroy()
        {
            if (monitorRoutine != null)
            {
                StopCoroutine(monitorRoutine);
            }

            UnhookStreamingEvents();

            if (Instance == this)
            {
                Instance = null;
            }
        }

        private void CreatePoolHierarchy()
        {
            GameObject containerObj = new GameObject("[Traffic_Pool]");
            containerObj.transform.SetParent(transform);
            poolContainer = containerObj.transform;
        }

        private void ValidatePlayer()
        {
            if (playerTransform != null) return;

            GameObject rickshaw = GameObject.Find("Rickshaw");
            if (rickshaw != null)
            {
                playerTransform = rickshaw.transform;
                return;
            }

            Camera mainCam = Camera.main;
            if (mainCam != null)
            {
                playerTransform = mainCam.transform;
            }
        }

        private void HookStreamingEvents()
        {
            if (StreamingManager.Instance != null)
            {
                StreamingManager.Instance.OnSectorLoaded += HandleSectorLoaded;
                StreamingManager.Instance.OnSectorUnloaded += HandleSectorUnloaded;
            }
        }

        private void UnhookStreamingEvents()
        {
            if (StreamingManager.Instance != null)
            {
                StreamingManager.Instance.OnSectorLoaded -= HandleSectorLoaded;
                StreamingManager.Instance.OnSectorUnloaded -= HandleSectorUnloaded;
            }
        }

        private void HandleSectorLoaded(string sceneName)
        {
            Debug.Log($"[TrafficManager] District sector loaded: {sceneName}. Refreshing road waypoints...");
            if (WaypointManager.Instance != null)
            {
                WaypointManager.Instance.RefreshWaypoints();
            }
        }

        private void HandleSectorUnloaded(string sceneName)
        {
            Debug.Log($"[TrafficManager] District sector unloaded: {sceneName}. Performing cleanup sweep.");
            SweepDistantVehicles();
        }

        /// <summary>
        /// Pre-allocates all traffic agents in the pool.
        /// Zero heap allocation after this method completes.
        /// </summary>
        public void InitializePool()
        {
            if (npcVehiclePrefab == null)
            {
                Debug.LogWarning("[TrafficManager] NPC Vehicle Prefab not assigned! Creating procedural fallback vehicle.");
                npcVehiclePrefab = CreateDefaultNpcPrefab();
            }

            for (int i = 0; i < poolCapacity; i++)
            {
                GameObject vehicleObj = Instantiate(npcVehiclePrefab, poolContainer);
                vehicleObj.name = $"NPC_Vehicle_{i:02d}";

                TrafficAgent agent = vehicleObj.GetComponent<TrafficAgent>();
                if (agent == null)
                {
                    agent = vehicleObj.AddComponent<TrafficAgent>();
                }

                agent.OnDespawnRequested += HandleAgentDespawnRequest;
                agent.Despawn();

                allAgents.Add(agent);
                inactivePool.Enqueue(agent);
            }

            Debug.Log($"[TrafficManager] Pre-allocated {allAgents.Count} vehicles in object pool.");
        }

        /// <summary>
        /// Periodic background routine to monitor population density and cull distant vehicles.
        /// </summary>
        private IEnumerator TrafficMonitorLoop()
        {
            WaitForSeconds wait = new WaitForSeconds(monitorInterval);

            while (true)
            {
                yield return wait;

                if (playerTransform == null)
                {
                    ValidatePlayer();
                    continue;
                }

                // 1. Cull vehicles too far from player
                SweepDistantVehicles();

                // 2. Spawn replacement vehicles if below target density
                BalanceTrafficPopulation();
            }
        }

        /// <summary>
        /// Checks all active agents and recycles those that exceeded despawn radius.
        /// </summary>
        private void SweepDistantVehicles()
        {
            if (playerTransform == null) return;
            Vector3 playerPos = playerTransform.position;

            for (int i = activeAgents.Count - 1; i >= 0; i--)
            {
                TrafficAgent agent = activeAgents[i];
                if (agent == null || !agent.gameObject.activeSelf)
                {
                    activeAgents.RemoveAt(i);
                    continue;
                }

                agent.CheckPlayerDistance(playerPos, despawnDistSq);
            }
        }

        /// <summary>
        /// Spawns inactive vehicles at nearby valid road waypoints until target active count is met.
        /// </summary>
        private void BalanceTrafficPopulation()
        {
            if (WaypointManager.Instance == null) return;
            if (WaypointManager.Instance.WaypointCount == 0)
            {
                WaypointManager.Instance.RefreshWaypoints();
                if (WaypointManager.Instance.WaypointCount == 0) return;
            }

            Vector3 playerPos = playerTransform.position;
            Vector3 playerFwd = playerTransform.forward;

            int needed = targetActiveCount - activeAgents.Count;
            int spawnBudget = Mathf.Min(needed, 2); // Max 2 spawns per tick to prevent CPU hiccups

            for (int i = 0; i < spawnBudget; i++)
            {
                if (inactivePool.Count == 0) break;

                WaypointNode spawnNode = WaypointManager.Instance.GetSpawnWaypoint(
                    playerPos, playerFwd, minSpawnDistance, maxSpawnDistance);

                if (spawnNode == null) break;

                TrafficAgent agent = inactivePool.Dequeue();
                if (agent.Spawn(spawnNode))
                {
                    activeAgents.Add(agent);
                }
                else
                {
                    inactivePool.Enqueue(agent);
                }
            }
        }

        private void HandleAgentDespawnRequest(TrafficAgent agent)
        {
            if (agent == null) return;

            activeAgents.Remove(agent);
            agent.Despawn();

            if (!inactivePool.Contains(agent))
            {
                inactivePool.Enqueue(agent);
            }
        }

        /// <summary>
        /// Generates a procedural placeholder vehicle if no prefab was assigned in inspector.
        /// </summary>
        private GameObject CreateDefaultNpcPrefab()
        {
            GameObject proto = GameObject.CreatePrimitive(PrimitiveType.Cube);
            proto.name = "NPC_Vehicle_Prototype";
            proto.transform.localScale = new Vector3(1.6f, 1.4f, 3.2f);

            BoxCollider collider = proto.GetComponent<BoxCollider>();
            if (collider != null)
            {
                collider.center = new Vector3(0f, 0f, 0f);
                collider.size = new Vector3(1.6f, 1.4f, 3.2f);
            }

            UnityEngine.AI.NavMeshAgent agent = proto.AddComponent<UnityEngine.AI.NavMeshAgent>();
            agent.radius = 0.9f;
            agent.height = 1.5f;
            agent.speed = 9f;
            agent.angularSpeed = 160f;
            agent.acceleration = 8f;
            agent.stoppingDistance = 2.5f;

            TrafficAgent trafficAgent = proto.AddComponent<TrafficAgent>();
            proto.SetActive(false);
            return proto;
        }
    }
}
