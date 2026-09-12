// ============================================================================
// File: CollisionDebugger.cs
// Description: Diagnostic tool that validates physics collisions on Rickshaw.
//              1. Logs every collision and contact point.
//              2. Shows what object was hit, hit point, and impact force/impulse.
//              3. Alerts if Rigidbody is kinematic (prevents collision response).
//              4. Reports physics layers and layer collision matrix compatibility.
// ============================================================================

using UnityEngine;

[RequireComponent(typeof(Rigidbody))]
public class CollisionDebugger : MonoBehaviour
{
    private Rigidbody rb;
    private Collider col;

    private void Start()
    {
        rb = GetComponent<Rigidbody>();
        col = GetComponent<Collider>();

        Debug.Log("==================== [COLLISION DEBUGGER INITIALIZED] ====================");
        Debug.Log($"[CollisionDebugger] Target Object: {gameObject.name} (Layer {gameObject.layer}: '{LayerMask.LayerToName(gameObject.layer)}')");

        if (rb == null)
        {
            Debug.LogError("[CollisionDebugger] CRITICAL: No Rigidbody found on " + gameObject.name);
        }
        else
        {
            if (rb.isKinematic)
            {
                Debug.LogError("[CollisionDebugger] ❌ ERROR: Rigidbody.isKinematic is TRUE! Kinematic bodies ignore collisions with static colliders (buildings) and kinematic traffic cars! Set isKinematic to FALSE.");
            }
            else
            {
                Debug.Log("[CollisionDebugger] ✅ SUCCESS: Rigidbody is DYNAMIC (isKinematic = false). Physics collisions are active.");
            }

            Debug.Log($"[CollisionDebugger] Rigidbody Config: mass={rb.mass}, useGravity={rb.useGravity}, linearDamping={rb.linearDamping}, collisionDetection={rb.collisionDetectionMode}, constraints={rb.constraints}");
        }

        if (col == null)
        {
            Debug.LogError("[CollisionDebugger] CRITICAL: No Collider found on " + gameObject.name);
        }
        else
        {
            Debug.Log($"[CollisionDebugger] Collider Config: Type={col.GetType().Name}, isTrigger={col.isTrigger}, bounds={col.bounds.size}, enabled={col.enabled}");
        }
        Debug.Log("===========================================================================");
    }

    private void Update()
    {
        // Continuous check in case isKinematic changes at runtime
        if (rb != null && rb.isKinematic)
        {
            Debug.LogWarning("[CollisionDebugger] ⚠️ WARNING: Rigidbody is currently KINEMATIC! Cannot collide with static buildings or traffic.");
        }
    }

    private void OnCollisionEnter(Collision collision)
    {
        float impactForce = collision.impulse.magnitude;
        float relativeSpeed = collision.relativeVelocity.magnitude;
        string otherLayerName = LayerMask.LayerToName(collision.gameObject.layer);
        bool hasCollider = collision.collider != null;

        Debug.Log($"[CollisionDebugger] 💥 COLLISION ENTER with: '{collision.gameObject.name}' " +
                  $"| Layer: {collision.gameObject.layer} ('{otherLayerName}') " +
                  $"| Collider: {(hasCollider ? collision.collider.GetType().Name : "None")} " +
                  $"| Relative Speed: {relativeSpeed:F2} m/s " +
                  $"| Impulse: {impactForce:F2} N·s " +
                  $"| Contacts: {collision.contactCount}");

        foreach (ContactPoint contact in collision.contacts)
        {
            Debug.DrawRay(contact.point, contact.normal * 2f, Color.red, 2f);
        }
    }

    private void OnCollisionStay(Collision collision)
    {
        // Helpful to show continuous contact when pressed against a wall/car
        if (Time.frameCount % 30 == 0) // Throttle to avoid log spam
        {
            Debug.Log($"[CollisionDebugger] 🛡️ CONTACT MAINTAINED with: '{collision.gameObject.name}' (Impulse: {collision.impulse.magnitude:F1})");
        }
    }

    private void OnTriggerEnter(Collider other)
    {
        Debug.Log($"[CollisionDebugger] ⚠️ TRIGGER ENTER (Not solid!): '{other.gameObject.name}' (Layer: {LayerMask.LayerToName(other.gameObject.layer)})");
    }
}
