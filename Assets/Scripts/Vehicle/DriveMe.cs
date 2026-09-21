using System;
using UnityEngine;

[RequireComponent(typeof(Rigidbody))]
public class DriveMe : MonoBehaviour
{
    [Header("Engine & Driving")]
    [Tooltip("Maximum forward cruising speed in m/s (~54 km/h).")]
    [SerializeField] public float speed = 15f;

    [Tooltip("Forward acceleration rate in m/s^2.")]
    [SerializeField] public float acceleration = 30f;

    [Tooltip("Maximum reverse speed in m/s.")]
    [SerializeField] public float reverseSpeed = 8f;

    [Header("Steering")]
    [Tooltip("Turn speed in degrees per second.")]
    [SerializeField] public float turnSpeed = 85f;

    [Header("Braking & Grip")]
    [Tooltip("Braking deceleration force.")]
    [SerializeField] public float brakePower = 40f;

    [Range(0f, 1f)]
    [Tooltip("Lateral grip factor. 1 = zero slip/drift, 0.1 = high drift.")]
    [SerializeField] private float lateralGrip = 0.85f;

    [Header("Center of Mass & Stability")]
    [SerializeField] private Vector3 centerOfMassOffset = new Vector3(0f, -0.6f, 0f);

    [Header("Ground Check")]
    [SerializeField] private float groundCheckDistance = 1.2f;
    [SerializeField] private LayerMask groundMask = ~0;

    // Components & State
    private Rigidbody rb;
    private float throttleInput;
    private float steerInput;
    private bool isBraking;
    private bool isGrounded;

    // Visual Wheels
    private Transform wheelFL;
    private Transform wheelFR;
    private Transform wheelRL;
    private Transform wheelRR;
    private float wheelAngle;

    public float CurrentSpeed => rb != null ? rb.linearVelocity.magnitude : 0f;
    public bool IsGrounded => isGrounded;

    private void Awake()
    {
        rb = GetComponent<Rigidbody>();
        rb.centerOfMass = centerOfMassOffset;

        // Freeze pitch & roll so car stays upright and stable on the road
        rb.constraints = RigidbodyConstraints.FreezeRotationX | RigidbodyConstraints.FreezeRotationZ;

        // Auto-detect wheel transforms
        wheelFL = transform.Find("Wheel_FL");
        wheelFR = transform.Find("Wheel_FR");
        wheelRL = transform.Find("Wheel_RL");
        wheelRR = transform.Find("Wheel_RR");
    }

    private void Update()
    {
        GatherInput();
        AnimateWheels();
    }

    private void FixedUpdate()
    {
        CheckGrounded();

        if (isGrounded)
        {
            ApplyDrivingForce();
            ApplySteering();
            ApplyLateralFriction();
        }
    }

    private void GatherInput()
    {
        float v = 0f;
        float h = 0f;
        bool brake = false;

#if ENABLE_INPUT_SYSTEM
        var kb = UnityEngine.InputSystem.Keyboard.current;
        if (kb != null)
        {
            if (kb.wKey.isPressed || kb.upArrowKey.isPressed) v += 1f;
            if (kb.sKey.isPressed || kb.downArrowKey.isPressed) v -= 1f;

            if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) h += 1f;
            if (kb.aKey.isPressed || kb.leftArrowKey.isPressed) h -= 1f;

            if (kb.spaceKey.isPressed) brake = true;
        }
#endif

        if (v == 0f && h == 0f && !brake)
        {
            try
            {
                v = Input.GetAxis("Vertical");
                h = Input.GetAxis("Horizontal");
                brake = Input.GetKey(KeyCode.Space);
            }
            catch
            {
                // Fallback handled if legacy axes are unconfigured
            }
        }

        throttleInput = Mathf.Clamp(v, -1f, 1f);
        steerInput = Mathf.Clamp(h, -1f, 1f);
        isBraking = brake;
    }

    private void CheckGrounded()
    {
        Ray ray = new Ray(transform.position + Vector3.up * 0.3f, Vector3.down);
        isGrounded = Physics.Raycast(ray, groundCheckDistance, groundMask);
    }

    private void ApplyDrivingForce()
    {
        Vector3 forward = transform.forward;
        float currentForwardSpeed = Vector3.Dot(rb.linearVelocity, forward);

        // Handbrake
        if (isBraking)
        {
            if (Mathf.Abs(currentForwardSpeed) > 0.1f)
            {
                Vector3 brakeDir = -forward * Mathf.Sign(currentForwardSpeed);
                rb.AddForce(brakeDir * brakePower * rb.mass, ForceMode.Force);
            }
            return;
        }

        // Active Throttle / Reverse
        if (Mathf.Abs(throttleInput) > 0.01f)
        {
            if (throttleInput > 0f)
            {
                // Moving forward
                if (currentForwardSpeed < speed)
                {
                    float force = throttleInput * acceleration * rb.mass;
                    rb.AddForce(forward * force, ForceMode.Force);
                }
            }
            else
            {
                // Braking or reversing
                if (currentForwardSpeed > 0.5f)
                {
                    // If moving forward and pressing S/Down -> Active brake
                    rb.AddForce(-forward * (brakePower * 0.8f) * rb.mass, ForceMode.Force);
                }
                else if (currentForwardSpeed > -reverseSpeed)
                {
                    // Reverse
                    float force = throttleInput * (acceleration * 0.6f) * rb.mass;
                    rb.AddForce(forward * force, ForceMode.Force);
                }
            }
        }
        else
        {
            // Natural coasting deceleration
            if (Mathf.Abs(currentForwardSpeed) > 0.05f)
            {
                rb.AddForce(-forward * Mathf.Sign(currentForwardSpeed) * 3f * rb.mass, ForceMode.Force);
            }
        }
    }

    private void ApplySteering()
    {
        if (Mathf.Abs(steerInput) < 0.01f) return;

        float forwardSpeed = Vector3.Dot(rb.linearVelocity, transform.forward);

        // Steering agility curves: high response at low speeds, stable at high speeds
        float speedRatio = Mathf.Clamp01(Mathf.Abs(forwardSpeed) / (speed * 0.2f));
        // Allow slight turning even when stationary so player can maneuver out of tight spots
        float speedFactor = Mathf.Lerp(0.35f, 1f, speedRatio);

        float direction = forwardSpeed >= -0.1f ? 1f : -1f;
        float yawDelta = steerInput * turnSpeed * speedFactor * direction * Time.fixedDeltaTime;

        Quaternion turnRotation = Quaternion.Euler(0f, yawDelta, 0f);
        rb.MoveRotation(rb.rotation * turnRotation);
    }

    private void ApplyLateralFriction()
    {
        Vector3 currentVel = rb.linearVelocity;
        Vector3 forwardVel = transform.forward * Vector3.Dot(currentVel, transform.forward);
        Vector3 lateralVel = transform.right * Vector3.Dot(currentVel, transform.right);
        Vector3 verticalVel = Vector3.up * currentVel.y;

        // Dampen lateral velocity to give tight responsive grip
        float gripFactor = Mathf.Clamp01(lateralGrip * Time.fixedDeltaTime * 12f);
        Vector3 adjustedLateralVel = Vector3.Lerp(lateralVel, Vector3.zero, gripFactor);

        rb.linearVelocity = forwardVel + adjustedLateralVel + verticalVel;
    }

    private void AnimateWheels()
    {
        float forwardSpeed = Vector3.Dot(rb != null ? rb.linearVelocity : Vector3.zero, transform.forward);
        wheelAngle += (forwardSpeed / 0.35f) * Mathf.Rad2Deg * Time.deltaTime;

        // Front steer angle
        float steerAngle = steerInput * 28f;

        // Rotate front wheels (Steer Y + Roll X)
        if (wheelFL != null)
        {
            wheelFL.localRotation = Quaternion.Euler(wheelAngle, steerAngle, 0f);
        }
        if (wheelFR != null)
        {
            wheelFR.localRotation = Quaternion.Euler(wheelAngle, steerAngle, 0f);
        }

        // Rotate rear wheels (Roll X only)
        if (wheelRL != null)
        {
            wheelRL.localRotation = Quaternion.Euler(wheelAngle, 0f, 0f);
        }
        if (wheelRR != null)
        {
            wheelRR.localRotation = Quaternion.Euler(wheelAngle, 0f, 0f);
        }
    }
}
