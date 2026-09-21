// ============================================================================
// File: CameraFollow.cs
// Description: Smoothly follows the player Rickshaw from behind and above,
//              orienting camera toward a lookahead point along the vehicle's forward vector.
// Inputs:  Target Transform (auto-finds "Rickshaw" or RickshawController if null),
//          Offset (0, 5, -8), Smooth speed (10).
// Outputs: Updates camera transform position and rotation every frame in LateUpdate.
// ============================================================================

using UnityEngine;

public class CameraFollow : MonoBehaviour
{
    [Header("Target Tracking")]
    [Tooltip("Target vehicle transform. Auto-detected if unassigned.")]
    [SerializeField] private Transform target;

    [Header("Positioning")]
    [Tooltip("Offset relative to vehicle: (0, 5, -8) places camera behind and above.")]
    [SerializeField] private Vector3 offset = new Vector3(0f, 5f, -8f);

    [Header("Damping")]
    [Tooltip("Smooth lerp interpolation speed.")]
    [SerializeField] private float smoothSpeed = 10f;

    [Tooltip("Distance ahead of vehicle to focus the camera's gaze.")]
    [SerializeField] private float lookAheadDistance = 2f;

    public Transform Target
    {
        get => target;
        set => target = value;
    }

    private void Start()
    {
        FindTargetIfMissing();
    }

    private void LateUpdate()
    {
        if (target == null)
        {
            FindTargetIfMissing();
            if (target == null) return;
        }

        // 1. Calculate desired camera position in world space behind target
        Vector3 desiredPosition = target.position + (target.rotation * offset);

        // 2. Smoothly interpolate position
        transform.position = Vector3.Lerp(transform.position, desiredPosition, smoothSpeed * Time.deltaTime);

        // 3. Look slightly ahead of the rickshaw
        Vector3 lookTarget = target.position + (target.forward * lookAheadDistance);
        Vector3 direction = (lookTarget - transform.position).normalized;

        if (direction.sqrMagnitude > 0.001f)
        {
            Quaternion targetRotation = Quaternion.LookRotation(direction);
            transform.rotation = Quaternion.Slerp(transform.rotation, targetRotation, smoothSpeed * Time.deltaTime);
        }
    }

    private void FindTargetIfMissing()
    {
        if (target != null && target.gameObject.activeInHierarchy) return;

        // Try finding player vehicle: Car, then tag Player, then fallback to Rickshaw
        GameObject playerObj = GameObject.Find("Car");
        if (playerObj == null || !playerObj.activeInHierarchy)
        {
            playerObj = GameObject.FindWithTag("Player");
        }
        if (playerObj == null || !playerObj.activeInHierarchy)
        {
            playerObj = GameObject.Find("Rickshaw");
        }

        if (playerObj != null)
        {
            target = playerObj.transform;
        }
    }
}
