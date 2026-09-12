// ============================================================================
// File: DriveMe.cs
// NO physics dependency. NO ground check. NO input system complexity.
// Pure transform movement. Guaranteed to work.
// W/Up = forward, S/Down = back, A/Left = turn left, D/Right = turn right
// Supports both New Input System and Legacy Input.
// ============================================================================
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

public class DriveMe : MonoBehaviour
{
    public float speed     = 12f;   // metres per second
    public float turnSpeed = 80f;   // degrees per second

    private float moveInput;
    private float turnInput;

    void Update()
    {
        moveInput = 0f;
        turnInput = 0f;

#if ENABLE_INPUT_SYSTEM
        var kb = Keyboard.current;
        if (kb != null)
        {
            if (kb.wKey.isPressed || kb.upArrowKey.isPressed)    moveInput =  1f;
            if (kb.sKey.isPressed || kb.downArrowKey.isPressed)  moveInput = -1f;
            if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) turnInput =  1f;
            if (kb.aKey.isPressed || kb.leftArrowKey.isPressed)  turnInput = -1f;

            if (moveInput != 0f || turnInput != 0f) goto Apply; // consumed by new system
        }
#endif
        // Legacy fallback
        try
        {
            if (Input.GetKey(KeyCode.W) || Input.GetKey(KeyCode.UpArrow))    moveInput =  1f;
            if (Input.GetKey(KeyCode.S) || Input.GetKey(KeyCode.DownArrow))  moveInput = -1f;
            if (Input.GetKey(KeyCode.D) || Input.GetKey(KeyCode.RightArrow)) turnInput =  1f;
            if (Input.GetKey(KeyCode.A) || Input.GetKey(KeyCode.LeftArrow))  turnInput = -1f;
        }
        catch { /* Legacy input not configured — ignore */ }

    Apply:
        // Move
        transform.Translate(Vector3.forward * moveInput * speed * Time.deltaTime);

        // Rotate (only when moving)
        if (Mathf.Abs(moveInput) > 0.01f)
            transform.Rotate(Vector3.up * turnInput * turnSpeed * Time.deltaTime);
    }

    void OnGUI()
    {
        GUI.color = Color.yellow;
        GUI.Label(new Rect(10, 10, 300, 25), "WASD / Arrow Keys to drive");
        GUI.Label(new Rect(10, 35, 300, 25), $"Pos: {transform.position:F1}  Move: {moveInput:F0}");
    }
}
