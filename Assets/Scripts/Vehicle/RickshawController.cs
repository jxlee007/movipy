using UnityEngine;

[RequireComponent(typeof(Rigidbody))]
public class RickshawController : MonoBehaviour
{
    [Header("Engine & Speed")]
    [SerializeField] private float accelerationForce = 2500f;
    [SerializeField] private float maxSpeed = 15f; // ~55 km/h
    [SerializeField] private float brakeForce = 5000f;

    [Header("Steering")]
    [SerializeField] private float maxSteerAngleRate = 90f; // 90 deg/s max rotation

    [Header("Drift & Friction")]
    [Range(0f, 1f)]
    [SerializeField] private float sidewaysFriction = 0.15f; // Low sideways friction for drift

    [Header("Center of Mass & Stability")]
    [SerializeField] private Vector3 centerOfMassOffset = new Vector3(0f, -0.6f, 0f);

    [Header("Ground Check")]
    [SerializeField] private float groundCheckDistance = 0.6f;
    [SerializeField] private LayerMask groundMask = ~0;

    private Rigidbody rb;
    private float throttleInput;
    private float steerInput;
    private bool isBraking;
    private bool isGrounded;

    public float CurrentSpeed => rb != null ? rb.linearVelocity.magnitude : 0f;
    public bool IsGrounded => isGrounded;

    private void Awake()
    {
        rb = GetComponent<Rigidbody>();
        rb.centerOfMass = centerOfMassOffset;
    }

    private void Update()
    {
        GatherInput();
    }

    private void FixedUpdate()
    {
        CheckGrounded();

        if (isGrounded)
        {
            ApplyDrivingForce();
            ApplySteering();
            ApplySidewaysFriction();
        }
    }

    private void GatherInput()
    {
#if ENABLE_INPUT_SYSTEM
        var kb = UnityEngine.InputSystem.Keyboard.current;
        if (kb != null)
        {
            float v = 0f;
            if (kb.wKey.isPressed || kb.upArrowKey.isPressed) v += 1f;
            if (kb.sKey.isPressed || kb.downArrowKey.isPressed) v -= 1f;

            float h = 0f;
            if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) h += 1f;
            if (kb.aKey.isPressed || kb.leftArrowKey.isPressed) h -= 1f;

            bool brake = kb.spaceKey.isPressed;

            if (v != 0f || h != 0f || brake)
            {
                throttleInput = v;
                steerInput = h;
                isBraking = brake;
                return;
            }
        }
#endif
        try
        {
            throttleInput = Input.GetAxis("Vertical");
            steerInput = Input.GetAxis("Horizontal");
            isBraking = Input.GetKey(KeyCode.Space);
        }
        catch
        {
            // Handled when legacy input axes are not mapped or disabled
        }
    }

    public void SetInputs(float throttle, float steer, bool brake)
    {
        throttleInput = Mathf.Clamp(throttle, -1f, 1f);
        steerInput = Mathf.Clamp(steer, -1f, 1f);
        isBraking = brake;
    }

    private void CheckGrounded()
    {
        Ray ray = new Ray(transform.position + Vector3.up * 0.2f, Vector3.down);
        isGrounded = Physics.Raycast(ray, groundCheckDistance + 0.2f, groundMask);
    }

    private void ApplyDrivingForce()
    {
        Vector3 forward = transform.forward;
        float forwardSpeed = Vector3.Dot(rb.linearVelocity, forward);

        if (isBraking)
        {
            if (Mathf.Abs(forwardSpeed) > 0.1f)
            {
                Vector3 brakeDir = -forward * Mathf.Sign(forwardSpeed);
                rb.AddForce(brakeDir * brakeForce, ForceMode.Force);
            }
            return;
        }

        if (Mathf.Abs(throttleInput) > 0.01f)
        {
            if (throttleInput > 0f && forwardSpeed < maxSpeed)
            {
                rb.AddForce(forward * (throttleInput * accelerationForce), ForceMode.Force);
            }
            else if (throttleInput < 0f && forwardSpeed > -maxSpeed * 0.5f)
            {
                rb.AddForce(forward * (throttleInput * accelerationForce * 0.6f), ForceMode.Force);
            }
        }
    }

    private void ApplySteering()
    {
        if (Mathf.Abs(steerInput) < 0.01f) return;

        float forwardSpeed = Vector3.Dot(rb.linearVelocity, transform.forward);
        float speedRatio = Mathf.Clamp01(Mathf.Abs(forwardSpeed) / (maxSpeed * 0.25f));
        float direction = forwardSpeed >= -0.05f ? 1f : -1f;

        float yawDelta = steerInput * maxSteerAngleRate * speedRatio * direction * Time.fixedDeltaTime;
        Quaternion turnRotation = Quaternion.Euler(0f, yawDelta, 0f);
        rb.MoveRotation(rb.rotation * turnRotation);
    }

    private void ApplySidewaysFriction()
    {
        Vector3 currentVel = rb.linearVelocity;
        Vector3 forwardVel = transform.forward * Vector3.Dot(currentVel, transform.forward);
        Vector3 lateralVel = transform.right * Vector3.Dot(currentVel, transform.right);
        Vector3 verticalVel = Vector3.up * currentVel.y;

        // sidewaysFriction = 0.15f allows controlled lateral slip/drift
        float gripFactor = Mathf.Clamp01((1f - sidewaysFriction) * Time.fixedDeltaTime * 8f);
        Vector3 adjustedLateralVel = Vector3.Lerp(lateralVel, Vector3.zero, gripFactor);

        rb.linearVelocity = forwardVel + adjustedLateralVel + verticalVel;
    }

    private void OnDrawGizmosSelected()
    {
        Gizmos.color = Color.red;
        Gizmos.DrawSphere(transform.position + transform.TransformDirection(centerOfMassOffset), 0.1f);

        Gizmos.color = isGrounded ? Color.green : Color.yellow;
        Gizmos.DrawLine(transform.position + Vector3.up * 0.2f, transform.position + Vector3.down * groundCheckDistance);
    }
}
