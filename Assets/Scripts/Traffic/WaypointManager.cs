using System.Collections.Generic;
using UnityEngine;

namespace GTAIndia.Traffic
{
    /// <summary>
    /// Manages the registry of road navigation waypoints across active districts.
    /// Provides spatial queries for NPC spawning, lane routing, and dynamic graph linkage.
    /// </summary>
    public class WaypointManager : MonoBehaviour
    {
        public static WaypointManager Instance { get; private set; }

        [Header("Waypoints Storage")]
        [SerializeField] private List<WaypointNode> allWaypoints = new List<WaypointNode>();

        [Header("Auto Graph Linking")]
        [Tooltip("Maximum connection distance when automatically stitching unlinked waypoints.")]
        [SerializeField] private float autoLinkMaxDistance = 120f;

        [Tooltip("Maximum neighbors to link per node during automatic graph construction.")]
        [SerializeField] private int maxNeighborsPerNode = 3;

        public int WaypointCount => allWaypoints.Count;
        public IReadOnlyList<WaypointNode> AllWaypoints => allWaypoints;

        private void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(gameObject);
                return;
            }
            Instance = this;

            RefreshWaypoints();
        }

        private void OnDestroy()
        {
            if (Instance == this)
            {
                Instance = null;
            }
        }

        /// <summary>
        /// Refreshes the waypoint list by finding all WaypointNode instances in active scenes.
        /// Stitches unlinked nodes automatically.
        /// </summary>
        public void RefreshWaypoints()
        {
            allWaypoints.Clear();
            WaypointNode[] foundNodes = FindObjectsByType<WaypointNode>();
            
            for (int i = 0; i < foundNodes.Length; i++)
            {
                if (foundNodes[i] != null && !allWaypoints.Contains(foundNodes[i]))
                {
                    allWaypoints.Add(foundNodes[i]);
                }
            }

            AutoLinkUnconnectedNodes();
            Debug.Log($"[WaypointManager] Registered {allWaypoints.Count} traffic waypoints.");
        }

        /// <summary>
        /// Automatically links nodes that have 0 or few connections to nearest valid neighbors.
        /// </summary>
        public void AutoLinkUnconnectedNodes()
        {
            if (allWaypoints.Count < 2) return;

            for (int i = 0; i < allWaypoints.Count; i++)
            {
                WaypointNode current = allWaypoints[i];
                if (current == null) continue;

                if (current.neighbors.Count < maxNeighborsPerNode)
                {
                    // Find closest nodes
                    List<WaypointNode> candidates = new List<WaypointNode>();
                    for (int j = 0; j < allWaypoints.Count; j++)
                    {
                        if (i == j) continue;
                        WaypointNode other = allWaypoints[j];
                        if (other == null) continue;

                        float dist = Vector3.Distance(current.Position, other.Position);
                        if (dist <= autoLinkMaxDistance && !current.neighbors.Contains(other))
                        {
                            candidates.Add(other);
                        }
                    }

                    // Sort candidates by distance
                    candidates.Sort((a, b) =>
                        Vector3.Distance(current.Position, a.Position)
                            .CompareTo(Vector3.Distance(current.Position, b.Position)));

                    int linkLimit = Mathf.Min(candidates.Count, maxNeighborsPerNode - current.neighbors.Count);
                    for (int k = 0; k < linkLimit; k++)
                    {
                        current.neighbors.Add(candidates[k]);
                        if (!candidates[k].neighbors.Contains(current))
                        {
                            candidates[k].neighbors.Add(current);
                        }
                    }
                }
            }
        }

        /// <summary>
        /// Selects a random waypoint from the registry.
        /// </summary>
        public WaypointNode GetRandomWaypoint()
        {
            if (allWaypoints.Count == 0) return null;
            return allWaypoints[Random.Range(0, allWaypoints.Count)];
        }

        /// <summary>
        /// Finds the closest waypoint to a world position within a radius envelope.
        /// </summary>
        public WaypointNode GetNearestWaypoint(Vector3 position, float minDistance = 0f, float maxDistance = float.MaxValue)
        {
            WaypointNode bestNode = null;
            float bestDistSq = float.MaxValue;
            float minDistSq = minDistance * minDistance;
            float maxDistSq = maxDistance * maxDistance;

            for (int i = 0; i < allWaypoints.Count; i++)
            {
                WaypointNode node = allWaypoints[i];
                if (node == null) continue;

                float distSq = (node.Position - position).sqrMagnitude;
                if (distSq >= minDistSq && distSq <= maxDistSq && distSq < bestDistSq)
                {
                    bestDistSq = distSq;
                    bestNode = node;
                }
            }

            return bestNode;
        }

        /// <summary>
        /// Finds a suitable waypoint for spawning an NPC within an annular ring around the player.
        /// Avoids spawning directly inside the camera line-of-sight when possible.
        /// </summary>
        public WaypointNode GetSpawnWaypoint(Vector3 playerPosition, Vector3 playerForward, float minDistance, float maxDistance)
        {
            if (allWaypoints.Count == 0) return null;

            List<WaypointNode> candidates = new List<WaypointNode>();
            float minDistSq = minDistance * minDistance;
            float maxDistSq = maxDistance * maxDistance;

            for (int i = 0; i < allWaypoints.Count; i++)
            {
                WaypointNode node = allWaypoints[i];
                if (node == null) continue;

                float distSq = (node.Position - playerPosition).sqrMagnitude;
                if (distSq >= minDistSq && distSq <= maxDistSq)
                {
                    // Check angle relative to player forward vector
                    Vector3 toNode = (node.Position - playerPosition).normalized;
                    float dot = Vector3.Dot(playerForward, toNode);

                    // Prefer nodes not directly in front of camera cone (dot < 0.7 = outside ~45 deg forward cone)
                    if (dot < 0.75f)
                    {
                        candidates.Add(node);
                    }
                }
            }

            if (candidates.Count > 0)
            {
                return candidates[Random.Range(0, candidates.Count)];
            }

            // Fallback: any node within distance range
            return GetNearestWaypoint(playerPosition, minDistance, maxDistance);
        }
    }
}
