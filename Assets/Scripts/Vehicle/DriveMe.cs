// ============================================================================
// File: DriveMe.cs
// NO physics dependency. NO ground check. NO input system complexity.
// Pure transform movement. Guaranteed to work.
// W/Up = forward, S/Down = back, A/Left = turn left, D/Right = turn right
// ============================================================================
using UnityEngine;

public class DriveMe : MonoBehaviour
{
    public float speed  = 12f;   // metres per second
    public float turnSpeed = 80f; // degrees per second

    void Update()
    {
        float moveInput  = 0f;
        float turnInput  = 0f;

        // Forward / back
        if (Input.GetKey(KeyCode.W) || Input.GetKey(KeyCode.UpArrow))    moveInput  =  1f;
        if (Input.GetKey(KeyCode.S) || Input.GetKey(KeyCode.DownArrow))  moveInput  = -1f;

        // Turn
        if (Input.GetKey(KeyCode.D) || Input.GetKey(KeyCode.RightArrow)) turnInput  =  1f;
        if (Input.GetKey(KeyCode.A) || Input.GetKey(KeyCode.LeftArrow))  turnInput  = -1f;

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
        GUI.Label(new Rect(10, 35, 300, 25), $"Pos: {transform.position:F1}");
    }
}
