using System;
using UnityEngine;
using UnityEngine.AI;

namespace GTAIndia.Traffic
{
    public enum TrafficState
    {
        Despawned,
        Driving,
        Yielding,
        HardBraking,
        Stuck
    }

    /// <summary>
    /// Autonomous NPC vehicle AI controller using Unity NavMeshAgent.
    /// Features staggered obstacle detection, graph waypoint following, and jam self-healing.
    /// Optimized for low-spec i3 CPU (0 B GC per frame, staggered raycasting).
    /// </summary>
    [RequireComponent(typeof(NavMeshAgent))]
    public class TrafficAgent : MonoBehaviour
    {
        [Header("Vehicle Specifications")]
        [Tooltip("Base cruising speed in m/s (default: 9 m/s ~ 32 km/h).")]
        [SerializeField] private float baseSpeed = 9f;

        [Tooltip("Angular turning speed in degrees per second.")]
        [SerializeField] private float turnSpeed = 160f;

        [Tooltip("Acceleration rate in m/s^2.")]
        [SerializeField] private float accelerationRate = 8f;

        [Header("Obstacle Avoidance")]
        [Tooltip("Forward raycast detection distance for vehicle and pedestrian detection.")]
        [SerializeField] private float forwardSensorDistance = 8f;

        [Tooltip("Distance threshold for emergency hard braking.")]
        [SerializeField] private float emergencyBrakeDistance = 3.5f;

        [Tooltip("Layers checked for forward obstacles (Vehicles, Player, Obstacles).")]
        [SerializeField] private LayerMask obstacleLayers = ~0;

        [Header("State Tracking")]
        [SerializeField] private TrafficState currentState = TrafficState.Despawned;

        // Component references
        private NavMeshAgent navAgent;
        private WaypointNode currentWaypoint;
        private WaypointNode previousWaypoint;

        // Raycast staggering
        private static int s_CadenceCounter = 0;
        private int agentCadenceId;
        private const int CADENCE_INTERVAL = 3; // Raycast once every 3 frames

        // Stuck detection
        private Vector3 lastCheckedPosition;
        private float stuckTimer;
        private const float STUCK_DISTANCE_THRESHOLD = 0.5f;
        private const float STUCK_TIMEOUT_SECONDS = 8f;

        // Speed interpolation
        private float targetSpeed;
        private float currentDesiredSpeed;

        // Mesh renderer for visual variety
        [SerializeField] private Renderer bodyRenderer;
        private MaterialPropertyBlock propBlock;
        private static readonly int BaseColorProp = Shader.PropertyToID("_BaseColor");
        private static readonly int ColorProp = Shader.PropertyToID("_Color");

        public TrafficState CurrentState => currentState;
        public NavMeshAgent Agent => navAgent;
        public Action<TrafficAgent> OnDespawnRequested;

        private void Awake()
        {
            navAgent = GetComponent<NavMeshAgent>();
            navAgent.speed = baseSpeed;
            navAgent.angularSpeed = turnSpeed;
            navAgent.acceleration = accelerationRate;
            navAgent.stoppingDistance = 2.5f;
            navAgent.autoBraking = false;
            navAgent.obstacleAvoidanceType = ObstacleAvoidanceType.LowQualityObstacleAvoidance;

            // Generate unique offset for staggered execution
            agentCadenceId = s_CadenceCounter++;
            propBlock = new MaterialPropertyBlock();

            if (bodyRenderer == null)
            {
                bodyRenderer = GetComponentInChildren<Renderer>();
            }

            navAgent.enabled = false;
        }

        /// <summary>
        /// Activates and spawns this vehicle at the designated waypoint.
        /// </summary>
        public bool Spawn(WaypointNode spawnNode, float speedVariation = 1f)
        {
            if (spawnNode == null) return false;

            currentWaypoint = spawnNode;
            previousWaypoint = null;
            stuckTimer = 0f;
            lastCheckedPosition = spawnNode.Position;

            // Place GameObject first before enabling agent
            gameObject.SetActive(true);

            Vector3 spawnPos = spawnNode.Position;
            if (NavMesh.SamplePosition(spawnNode.Position, out NavMeshHit hit, 6f, NavMesh.AllAreas))
            {
                spawnPos = hit.position;
            }

            transform.position = spawnPos;

            // Enable and warp agent onto NavMesh
            navAgent.enabled = true;
            if (navAgent.isOnNavMesh)
            {
                navAgent.Warp(spawnPos);

                // Speed tuning with variation
                targetSpeed = baseSpeed * UnityEngine.Random.Range(0.85f, 1.15f) * speedVariation;
                currentDesiredSpeed = targetSpeed;
                navAgent.speed = targetSpeed;
                navAgent.isStopped = false;
                navAgent.avoidancePriority = UnityEngine.Random.Range(30, 80);

                // Set initial destination
                WaypointNode nextNode = currentWaypoint.GetNextWaypoint(null);
                if (nextNode != null)
                {
                    previousWaypoint = currentWaypoint;
                    currentWaypoint = nextNode;
                    navAgent.SetDestination(currentWaypoint.Position);
                }
                else
                {
                    navAgent.SetDestination(currentWaypoint.Position);
                }
            }
            else
            {
                navAgent.enabled = false;
                gameObject.SetActive(false);
                return false;
            }

            // Apply random visual color variant (Mumbai cab yellow/black, white, red, blue, green rickshaw)
            ApplyRandomVehicleColor();

            currentState = TrafficState.Driving;
            return true;
        }

        /// <summary>
        /// Despawns and stops this vehicle, returning it to the pool.
        /// </summary>
        public void Despawn()
        {
            currentState = TrafficState.Despawned;
            if (navAgent != null)
            {
                if (navAgent.enabled && navAgent.isOnNavMesh)
                {
                    navAgent.isStopped = true;
                    navAgent.ResetPath();
                }
                navAgent.enabled = false;
            }
            gameObject.SetActive(false);
        }

        private void Update()
        {
            if (currentState == TrafficState.Despawned) return;

            // Staggered forward sensor raycasting (1 out of every 3 frames per agent)
            if ((Time.frameCount + agentCadenceId) % CADENCE_INTERVAL == 0)
            {
                EvaluateForwardSensor();
            }

            // Update movement towards target speed
            UpdateSpeed();

            // Check waypoint progress
            CheckWaypointDistance();

            // Self-healing stuck monitor
            UpdateStuckDetector();
        }

        /// <summary>
        /// Performs a lightweight forward raycast to detect obstacles ahead.
        /// </summary>
        private void EvaluateForwardSensor()
        {
            Vector3 origin = transform.position + Vector3.up * 0.6f + transform.forward * 1.2f;
            float checkDist = forwardSensorDistance;

            if (Physics.Raycast(origin, transform.forward, out RaycastHit hit, checkDist, obstacleLayers, QueryTriggerInteraction.Ignore))
            {
                // Don't collide with self
                if (hit.collider.transform.root == transform.root)
                    return;

                float hitDistance = hit.distance;

                if (hitDistance < emergencyBrakeDistance)
                {
                    // Hard stop
                    currentState = TrafficState.HardBraking;
                    currentDesiredSpeed = 0f;
                    navAgent.isStopped = true;
                }
                else
                {
                    // Yield / slow down proportionally
                    currentState = TrafficState.Yielding;
                    float factor = Mathf.Clamp01((hitDistance - emergencyBrakeDistance) / (forwardSensorDistance - emergencyBrakeDistance));
                    currentDesiredSpeed = targetSpeed * Mathf.Max(0.25f, factor);
                    navAgent.isStopped = false;
                }
            }
            else
            {
                // Clear road ahead
                if (currentState == TrafficState.HardBraking || currentState == TrafficState.Yielding)
                {
                    currentState = TrafficState.Driving;
                    navAgent.isStopped = false;
                }
                currentDesiredSpeed = targetSpeed;
            }
        }

        /// <summary>
        /// Smoothly interpolates the NavMeshAgent's actual speed to avoid jerky stops.
        /// </summary>
        private void UpdateSpeed()
        {
            if (!navAgent.isActiveAndEnabled || !navAgent.isOnNavMesh) return;
            if (navAgent.isStopped) return;

            if (navAgent.speed != currentDesiredSpeed)
            {
                navAgent.speed = Mathf.MoveTowards(navAgent.speed, currentDesiredSpeed, accelerationRate * Time.deltaTime);
            }
        }

        /// <summary>
        /// Checks distance to the current waypoint and advances to the next node in the graph.
        /// </summary>
        private void CheckWaypointDistance()
        {
            if (!navAgent.isActiveAndEnabled || !navAgent.isOnNavMesh) return;

            // Handle direct TrafficManager waypoint routing
            if (currentWaypoint == null)
            {
                if (!navAgent.pathPending && (navAgent.remainingDistance <= navAgent.stoppingDistance + 0.8f || !navAgent.hasPath))
                {
                    if (TrafficManager.Instance != null)
                    {
                        Vector3 nextPos = TrafficManager.Instance.GetNextWaypoint(transform.position);
                        navAgent.SetDestination(nextPos);
                    }
                }
                return;
            }

            if (!navAgent.pathPending && navAgent.remainingDistance <= navAgent.stoppingDistance + 0.5f)
            {
                WaypointNode nextNode = currentWaypoint.GetNextWaypoint(previousWaypoint);
                if (nextNode != null)
                {
                    previousWaypoint = currentWaypoint;
                    currentWaypoint = nextNode;
                    navAgent.SetDestination(currentWaypoint.Position);
                }
                else
                {
                    // Dead-end: pick any alternative from WaypointManager or turnaround
                    if (WaypointManager.Instance != null)
                    {
                        WaypointNode randomNode = WaypointManager.Instance.GetRandomWaypoint();
                        if (randomNode != null && randomNode != currentWaypoint)
                        {
                            previousWaypoint = currentWaypoint;
                            currentWaypoint = randomNode;
                            navAgent.SetDestination(currentWaypoint.Position);
                        }
                    }
                }
            }
        }

        private void OnCollisionEnter(Collision collision)
        {
            if (collision.gameObject.name.Contains("Rickshaw") || collision.gameObject.CompareTag("Player"))
            {
                TriggerPlayerCollision(collision);
            }
        }

        private void TriggerPlayerCollision(Collision collision)
        {
            currentState = TrafficState.HardBraking;
            currentDesiredSpeed = 0f;

            if (navAgent != null && navAgent.isActiveAndEnabled && navAgent.isOnNavMesh)
            {
                navAgent.isStopped = true;
                if (collision.contactCount > 0)
                {
                    Vector3 recoilDir = -collision.contacts[0].normal;
                    recoilDir.y = 0f;
                    if (recoilDir.sqrMagnitude > 0.01f)
                    {
                        Vector3 targetPos = transform.position + recoilDir.normalized * 1.0f;
                        if (NavMesh.SamplePosition(targetPos, out NavMeshHit hit, 2f, NavMesh.AllAreas))
                        {
                            transform.position = hit.position;
                        }
                    }
                }
            }

            CancelInvoke(nameof(ResumeDrivingAfterCollision));
            Invoke(nameof(ResumeDrivingAfterCollision), 1.2f);
        }

        private void ResumeDrivingAfterCollision()
        {
            if (currentState == TrafficState.Despawned) return;
            currentState = TrafficState.Driving;
            if (navAgent != null && navAgent.isActiveAndEnabled && navAgent.isOnNavMesh)
            {
                navAgent.isStopped = false;
                currentDesiredSpeed = targetSpeed;
            }
        }

        /// <summary>
        /// Detects if the agent is stuck or wedged against an obstacle for too long.
        /// Automatically triggers self-healing despawn.
        /// </summary>
        private void UpdateStuckDetector()
        {
            stuckTimer += Time.deltaTime;

            if (stuckTimer >= 2.0f)
            {
                float movedDistance = Vector3.Distance(transform.position, lastCheckedPosition);
                lastCheckedPosition = transform.position;
                stuckTimer = 0f;

                if (movedDistance < STUCK_DISTANCE_THRESHOLD && currentState != TrafficState.HardBraking)
                {
                    // Agent has not moved
                    currentState = TrafficState.Stuck;
                    
                    // Request despawn to clear road congestion
                    OnDespawnRequested?.Invoke(this);
                }
            }
        }

        /// <summary>
        /// Checks distance to the player and requests despawn if beyond active radius.
        /// </summary>
        public void CheckPlayerDistance(Vector3 playerPosition, float despawnRadiusSq)
        {
            float distSq = (transform.position - playerPosition).sqrMagnitude;
            if (distSq > despawnRadiusSq)
            {
                OnDespawnRequested?.Invoke(this);
            }
        }

        /// <summary>
        /// Randomizes vehicle color across authentic Indian city vehicle palettes.
        /// </summary>
        private void ApplyRandomVehicleColor()
        {
            if (bodyRenderer == null) return;

            // Palette: 0=Mumbai Taxi Yellow, 1=Rickshaw Green, 2=City White, 3=Sedan Silver, 4=Rickshaw Dark Yellow, 5=Auto Black
            Color[] colors = new Color[]
            {
                new Color(0.95f, 0.75f, 0.05f), // Taxi Yellow
                new Color(0.05f, 0.55f, 0.22f), // Rickshaw Green
                new Color(0.90f, 0.90f, 0.92f), // White
                new Color(0.45f, 0.48f, 0.52f), // Silver/Gray
                new Color(0.85f, 0.15f, 0.15f), // Crimson
                new Color(0.12f, 0.12f, 0.15f)  // Taxi Black
            };

            Color selectedColor = colors[UnityEngine.Random.Range(0, colors.Length)];

            bodyRenderer.GetPropertyBlock(propBlock);
            propBlock.SetColor(BaseColorProp, selectedColor);
            propBlock.SetColor(ColorProp, selectedColor);
            bodyRenderer.SetPropertyBlock(propBlock);
        }

#if UNITY_EDITOR
        private void OnDrawGizmosSelected()
        {
            // Draw forward obstacle sensor
            Vector3 origin = transform.position + Vector3.up * 0.6f + transform.forward * 1.2f;
            Gizmos.color = currentState == TrafficState.HardBraking ? Color.red :
                          currentState == TrafficState.Yielding ? Color.yellow : Color.green;
            Gizmos.DrawRay(origin, transform.forward * forwardSensorDistance);
            Gizmos.DrawWireSphere(origin + transform.forward * emergencyBrakeDistance, 0.3f);
        }
#endif
    }
}
