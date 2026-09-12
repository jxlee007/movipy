// ============================================================================
// File: SimpleCarController.cs
// Description: Reliable vehicle controller that drives the Rickshaw without
//              any ground-check dependency. Pure Rigidbody physics.
//              Input: W/S = throttle/reverse, A/D = steer, Space = brake.
//              Works with BOTH Unity Input System and Legacy Input.
// ============================================================================

using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

[RequireComponent(typeof(Rigidbody))]
public class SimpleCarController : MonoBehaviour
{
    [Header("Engine")]
    [SerializeField] private float accelerationForce = 2500f;
    [SerializeField] private float maxSpeed          = 15f;      // m/s (~54 km/h)
    [SerializeField] private float brakeForce        = 4000f;
    [SerializeField] private float reverseMultiplier = 0.5f;

    [Header("Steering")]
    [SerializeField] private float maxSteerDegPerSec = 90f;

    [Header("Friction")]
    [Range(0f, 1f)]
    [SerializeField] private float lateralDamping = 0.88f;       // sideways velocity killer per frame

    [Header("Stability")]
    [SerializeField] private Vector3 centerOfMass   = new Vector3(0f, -0.4f, 0f);

    // ── Runtime ──────────────────────────────────────────────────────────────
    private Rigidbody rb;
    private float throttle;
    private float steer;
    private bool  braking;

    public float  SpeedKmh => rb != null ? rb.linearVelocity.magnitude * 3.6f : 0f;

    // ─────────────────────────────────────────────────────────────────────────
    private void Awake()
    {
        rb = GetComponent<Rigidbody>();
        rb.mass        = 600f;
        rb.linearDamping  = 0.05f;
        rb.angularDamping = 2f;
        rb.centerOfMass   = centerOfMass;

        // Keep car upright — only rotate on Y
        rb.constraints = RigidbodyConstraints.FreezeRotationX | RigidbodyConstraints.FreezeRotationZ;
    }

    // ─────────────────────────────────────────────────────────────────────────
    private void Update()
    {
        ReadInput();
    }

    private void FixedUpdate()
    {
        ApplyDrive();
        ApplySteering();
        ApplyLateralFriction();
    }

    // ─────────────────────────────────────────────────────────────────────────
    //  Input — supports both New and Legacy Input systems
    // ─────────────────────────────────────────────────────────────────────────
    private void ReadInput()
    {
        throttle = 0f;
        steer    = 0f;
        braking  = false;

#if ENABLE_INPUT_SYSTEM
        var kb = Keyboard.current;
        if (kb != null)
        {
            if (kb.wKey.isPressed || kb.upArrowKey.isPressed)    throttle += 1f;
            if (kb.sKey.isPressed || kb.downArrowKey.isPressed)  throttle -= 1f;
            if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) steer    += 1f;
            if (kb.aKey.isPressed || kb.leftArrowKey.isPressed)  steer    -= 1f;
            braking = kb.spaceKey.isPressed;

            if (throttle != 0f || steer != 0f || braking) return;   // new input consumed
        }
#endif
        // Legacy fallback
        try
        {
            throttle = Input.GetAxis("Vertical");
            steer    = Input.GetAxis("Horizontal");
            braking  = Input.GetKey(KeyCode.Space);
        }
        catch { /* Legacy input not mapped — ignore */ }
    }

    // ─────────────────────────────────────────────────────────────────────────
    //  Drive
    // ─────────────────────────────────────────────────────────────────────────
    private void ApplyDrive()
    {
        float forwardSpeed = Vector3.Dot(rb.linearVelocity, transform.forward);

        if (braking)
        {
            // Brake force opposes current motion
            if (Mathf.Abs(forwardSpeed) > 0.05f)
                rb.AddForce(-transform.forward * Mathf.Sign(forwardSpeed) * brakeForce, ForceMode.Force);
            return;
        }

        if (Mathf.Abs(throttle) < 0.01f) return;

        bool goingForward = throttle > 0f;
        float speedLimit  = goingForward ? maxSpeed : maxSpeed * reverseMultiplier;

        // Only push if under speed limit
        if (goingForward  && forwardSpeed <  speedLimit ||
            !goingForward && forwardSpeed > -speedLimit)
        {
            float force = throttle * accelerationForce;
            if (!goingForward) force *= reverseMultiplier;
            rb.AddForce(transform.forward * force, ForceMode.Force);
        }
    }

    // ─────────────────────────────────────────────────────────────────────────
    //  Steering — rotate on Y axis scaled by current speed
    // ─────────────────────────────────────────────────────────────────────────
    private void ApplySteering()
    {
        if (Mathf.Abs(steer) < 0.01f) return;

        float speed         = rb.linearVelocity.magnitude;
        float speedFactor   = Mathf.Clamp01(speed / 4f);          // ramp in above 4 m/s
        float yawDelta      = steer * maxSteerDegPerSec * speedFactor * Time.fixedDeltaTime;
        rb.MoveRotation(rb.rotation * Quaternion.Euler(0f, yawDelta, 0f));
    }

    // ─────────────────────────────────────────────────────────────────────────
    //  Lateral friction — kills sideways sliding (drift control)
    // ─────────────────────────────────────────────────────────────────────────
    private void ApplyLateralFriction()
    {
        Vector3 lateralVel = Vector3.Dot(rb.linearVelocity, transform.right) * transform.right;
        rb.linearVelocity -= lateralVel * (1f - lateralDamping);
    }

    // ─────────────────────────────────────────────────────────────────────────
    //  Debug HUD
    // ─────────────────────────────────────────────────────────────────────────
    private void OnGUI()
    {
        GUI.color = Color.white;
        GUI.Label(new Rect(10, 10, 200, 30), $"Speed: {SpeedKmh:F1} km/h");
        GUI.Label(new Rect(10, 35, 200, 30), $"Throttle: {throttle:F2}  Steer: {steer:F2}");
        GUI.Label(new Rect(10, 60, 200, 30), braking ? "BRAKING" : "");
    }
}
