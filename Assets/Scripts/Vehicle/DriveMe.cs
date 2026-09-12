// ============================================================================
// File: DriveMe.cs
// Physics-driven vehicle controller that solidly COLLIDES with buildings,
// traffic vehicles, and walls using Rigidbody physics.
// W/Up = forward, S/Down = reverse, A/Left = steer left, D/Right = steer right
// Space = handbrake
// Automatically ensures Rigidbody is Dynamic + Continuous collision detection.
// ============================================================================

using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

[RequireComponent(typeof(Rigidbody))]
public class DriveMe : MonoBehaviour
{
    [Header("Movement")]
    public float speed = 15f;           // Max forward speed (m/s) (~54 km/h)
    public float acceleration = 25f;    // Acceleration rate (m/s^2)
    public float reverseSpeed = 7f;     // Max reverse speed (m/s)
    public float turnSpeed = 90f;       // Degrees per second
    public float brakePower = 35f;      // Braking deceleration (m/s^2)

    private Rigidbody rb;
    private BoxCollider boxCol;
    private float moveInput;
    private float turnInput;
    private bool brakeInput;

    public float CurrentSpeedKmh => rb != null ? rb.linearVelocity.magnitude * 3.6f : 0f;

    private void Awake()
    {
        rb = GetComponent<Rigidbody>();
        boxCol = GetComponent<BoxCollider>();

        // 1. Configure Dynamic Rigidbody for solid physical collisions
        if (rb != null)
        {
            rb.isKinematic = false;
            rb.useGravity = true;
            rb.mass = 600f;
            rb.linearDamping = 0.05f;
            rb.angularDamping = 0.1f;
            rb.collisionDetectionMode = CollisionDetectionMode.Continuous;

            // Keep upright — only rotate around Y
            rb.constraints = RigidbodyConstraints.FreezeRotationX | RigidbodyConstraints.FreezeRotationZ;
        }

        // 2. Ensure frictionless contact with the ground plane so wheels/chassis don't stick
        if (boxCol != null)
        {
            PhysicsMaterial smoothMat = new PhysicsMaterial("Vehicle_NoFriction")
            {
                dynamicFriction = 0f,
                staticFriction = 0f,
                frictionCombine = PhysicsMaterialCombine.Minimum,
                bounciness = 0.1f,
                bounceCombine = PhysicsMaterialCombine.Minimum
            };
            boxCol.sharedMaterial = smoothMat;
        }

        // 3. Ensure CollisionDebugger is present
        if (GetComponent<CollisionDebugger>() == null)
        {
            gameObject.AddComponent<CollisionDebugger>();
        }
    }

    private void Update()
    {
        ReadInputs();
    }

    private void FixedUpdate()
    {
        ApplyPhysicsMovement();
    }

    private void ReadInputs()
    {
        moveInput = 0f;
        turnInput = 0f;
        brakeInput = false;

#if ENABLE_INPUT_SYSTEM
        var kb = Keyboard.current;
        if (kb != null)
        {
            if (kb.wKey.isPressed || kb.upArrowKey.isPressed)    moveInput += 1f;
            if (kb.sKey.isPressed || kb.downArrowKey.isPressed)  moveInput -= 1f;
            if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) turnInput += 1f;
            if (kb.aKey.isPressed || kb.leftArrowKey.isPressed)  turnInput -= 1f;
            brakeInput = kb.spaceKey.isPressed;

            if (moveInput != 0f || turnInput != 0f || brakeInput) return;
        }
#endif
        // Legacy fallback
        try
        {
            if (Input.GetKey(KeyCode.W) || Input.GetKey(KeyCode.UpArrow))    moveInput += 1f;
            if (Input.GetKey(KeyCode.S) || Input.GetKey(KeyCode.DownArrow))  moveInput -= 1f;
            if (Input.GetKey(KeyCode.D) || Input.GetKey(KeyCode.RightArrow)) turnInput += 1f;
            if (Input.GetKey(KeyCode.A) || Input.GetKey(KeyCode.LeftArrow))  turnInput -= 1f;
            brakeInput = Input.GetKey(KeyCode.Space);
        }
        catch { /* Legacy input not configured — ignore */ }
    }

    private void ApplyPhysicsMovement()
    {
        if (rb == null) return;

        // Guarantee dynamic state every physics tick
        if (rb.isKinematic) rb.isKinematic = false;

        Vector3 forward = transform.forward;
        Vector3 currentVel = rb.linearVelocity;
        float currentForwardSpeed = Vector3.Dot(currentVel, forward);

        // 1. BRAKING
        if (brakeInput)
        {
            float newForwardSpeed = Mathf.MoveTowards(currentForwardSpeed, 0f, brakePower * Time.fixedDeltaTime);
            Vector3 velWithoutForward = currentVel - forward * currentForwardSpeed;
            rb.linearVelocity = velWithoutForward + forward * newForwardSpeed;
            return;
        }

        // 2. FORWARD / REVERSE DRIVE
        float targetSpeed = 0f;
        if (moveInput > 0.01f)
        {
            targetSpeed = speed * moveInput;
        }
        else if (moveInput < -0.01f)
        {
            targetSpeed = reverseSpeed * moveInput;
        }
        else
        {
            targetSpeed = 0f;
        }

        float accelRate = (Mathf.Abs(moveInput) > 0.01f) ? acceleration : 8f;
        float updatedForwardSpeed = Mathf.MoveTowards(currentForwardSpeed, targetSpeed, accelRate * Time.fixedDeltaTime);

        // Lateral friction: dampen sideways slide for responsive handling
        Vector3 right = transform.right;
        float lateralSpeed = Vector3.Dot(currentVel, right);
        float correctedLateral = Mathf.MoveTowards(lateralSpeed, 0f, 20f * Time.fixedDeltaTime);

        // Retain vertical gravity velocity
        rb.linearVelocity = (forward * updatedForwardSpeed) + (Vector3.up * currentVel.y) + (right * correctedLateral);

        // 3. STEERING
        if (Mathf.Abs(turnInput) > 0.01f)
        {
            float steerDirection = (currentForwardSpeed < -0.1f) ? -1f : 1f;
            float speedScale = Mathf.Clamp(Mathf.Abs(currentForwardSpeed) / 3f, 0.4f, 1f);
            if (Mathf.Abs(moveInput) > 0.01f) speedScale = Mathf.Max(speedScale, 0.6f);

            float yaw = turnInput * turnSpeed * steerDirection * speedScale * Time.fixedDeltaTime;
            Quaternion deltaRotation = Quaternion.Euler(0f, yaw, 0f);
            rb.MoveRotation(rb.rotation * deltaRotation);
        }
    }

    private void OnGUI()
    {
        GUI.color = Color.white;
        GUI.Label(new Rect(10, 10, 350, 25), $"Speed: {CurrentSpeedKmh:F1} km/h | Mode: {(rb != null && !rb.isKinematic ? "DYNAMIC (Solid Collisions)" : "KINEMATIC")}");
        GUI.Label(new Rect(10, 35, 350, 25), $"Throttle: {moveInput:F1} | Steer: {turnInput:F1} | Brake: {brakeInput}");
        GUI.Label(new Rect(10, 60, 350, 25), "WASD = Drive | Space = Brake | Physical Collisions Active");
    }
}
