using System.Collections.Generic;
using UnityEngine;

namespace GTAIndia.Traffic
{
    /// <summary>
    /// Represents a single navigational node on the district road network.
    /// Supports graph-based connections for realistic intersection branching and lane following.
    /// </summary>
    [SelectionBase]
    public class WaypointNode : MonoBehaviour
    {
        [Header("Graph Connections")]
        [Tooltip("Directly reachable neighboring waypoints from this node.")]
        public List<WaypointNode> neighbors = new List<WaypointNode>();

        [Header("Traffic Flow Attributes")]
        [Tooltip("Recommended speed limit in m/s at this waypoint.")]
        [Range(4f, 18f)]
        public float speedLimit = 10f;

        [Tooltip("Flag to indicate if this node sits at an intersection / branching fork.")]
        public bool isIntersection = false;

        public Vector3 Position => transform.position;

        /// <summary>
        /// Selects a next waypoint from neighbors. Avoids immediate U-turns unless dead end.
        /// </summary>
        public WaypointNode GetNextWaypoint(WaypointNode previousNode)
        {
            if (neighbors == null || neighbors.Count == 0)
                return null;

            if (neighbors.Count == 1)
                return neighbors[0];

            // Filter out previous node to prevent immediate backtracking
            List<WaypointNode> forwardOptions = new List<WaypointNode>(neighbors.Count);
            for (int i = 0; i < neighbors.Count; i++)
            {
                if (neighbors[i] != null && neighbors[i] != previousNode)
                {
                    forwardOptions.Add(neighbors[i]);
                }
            }

            if (forwardOptions.Count > 0)
            {
                int randomIndex = Random.Range(0, forwardOptions.Count);
                return forwardOptions[randomIndex];
            }

            // Fallback if dead end or loop
            return neighbors[Random.Range(0, neighbors.Count)];
        }

#if UNITY_EDITOR
        private void OnDrawGizmos()
        {
            Gizmos.color = isIntersection ? new Color(1f, 0.5f, 0f, 0.7f) : new Color(0.2f, 0.8f, 1f, 0.6f);
            Gizmos.DrawSphere(transform.position, 0.6f);

            if (neighbors != null)
            {
                Gizmos.color = Color.yellow;
                for (int i = 0; i < neighbors.Count; i++)
                {
                    if (neighbors[i] != null)
                    {
                        Gizmos.DrawLine(transform.position + Vector3.up * 0.2f, neighbors[i].transform.position + Vector3.up * 0.2f);
                    }
                }
            }
        }

        private void OnDrawGizmosSelected()
        {
            Gizmos.color = Color.green;
            Gizmos.DrawWireSphere(transform.position, 1.2f);

            if (neighbors != null)
            {
                Gizmos.color = Color.green;
                for (int i = 0; i < neighbors.Count; i++)
                {
                    if (neighbors[i] != null)
                    {
                        Gizmos.DrawLine(transform.position, neighbors[i].transform.position);
                    }
                }
            }
        }
#endif
    }
}
