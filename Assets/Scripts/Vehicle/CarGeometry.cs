// ============================================================================
// File: CarGeometry.cs
// Description: Replaces the default 1x1x1 cube mesh on the Rickshaw GameObject
//              with a proper low-poly rickshaw silhouette. Keeps Rigidbody intact.
//              Adds: main body (4m long x 2m wide x 1.5m tall), raised cabin roof,
//              a windshield quad, and 4 wheel cylinders at corners.
//              All parts are red. The BoxCollider is resized to match body.
// Inputs:  Attach this to the Rickshaw GameObject alongside RickshawController.
// Outputs: On Start(), destroys the default cube renderer/filter, builds geometry.
// ============================================================================

using UnityEngine;

[RequireComponent(typeof(Rigidbody))]
public class CarGeometry : MonoBehaviour
{
    // ──────────────────────────────────────────────
    //  Geometry constants  (tweak in Inspector)
    // ──────────────────────────────────────────────
    [Header("Body Dimensions")]
    [SerializeField] private float bodyLength   = 4.0f;   // Z axis
    [SerializeField] private float bodyWidth    = 1.8f;   // X axis
    [SerializeField] private float bodyHeight   = 0.9f;   // Lower chassis height
    [SerializeField] private float cabinHeight  = 1.0f;   // Cabin on top of chassis

    [Header("Wheels")]
    [SerializeField] private float wheelRadius  = 0.35f;
    [SerializeField] private float wheelWidth   = 0.25f;

    [Header("Colors")]
    [SerializeField] private Color bodyColor      = new Color(0.85f, 0.10f, 0.10f, 1f); // Red
    [SerializeField] private Color wheelColor     = new Color(0.12f, 0.12f, 0.12f, 1f); // Dark rubber
    [SerializeField] private Color windshieldColor = new Color(0.55f, 0.80f, 0.95f, 0.8f); // Light blue glass

    private void Start()
    {
        RemoveDefaultCubeMesh();
        BuildRickshawGeometry();
        ResizeCollider();
    }

    // ─────────────────────────────────────────────────────────────────
    //  Step 1: Destroy the original cube Renderer/Filter on root object
    // ─────────────────────────────────────────────────────────────────
    private void RemoveDefaultCubeMesh()
    {
        MeshRenderer mr = GetComponent<MeshRenderer>();
        MeshFilter mf = GetComponent<MeshFilter>();
        if (mr != null) Destroy(mr);
        if (mf != null) Destroy(mf);
    }

    // ─────────────────────────────────────────────────────────────────
    //  Step 2: Build new geometry as child GameObjects (primitives)
    // ─────────────────────────────────────────────────────────────────
    private void BuildRickshawGeometry()
    {
        Shader litShader = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");

        // ── CHASSIS (lower body) ──────────────────────────────────────
        // Sits from Y = 0 to Y = bodyHeight; pivot is at Rickshaw root (Y=0 = bottom)
        GameObject chassis = CreateBox(
            name: "Chassis",
            parent: transform,
            localPos: new Vector3(0f, bodyHeight * 0.5f, 0f),
            size: new Vector3(bodyWidth, bodyHeight, bodyLength),
            mat: MakeMat(litShader, bodyColor)
        );

        // ── CABIN (upper box) ─────────────────────────────────────────
        // Sits on top of chassis, narrower and shorter, shifted slightly forward
        float cabinLength = bodyLength * 0.6f;
        float cabinY = bodyHeight + cabinHeight * 0.5f;
        CreateBox(
            name: "Cabin",
            parent: transform,
            localPos: new Vector3(0f, cabinY, bodyLength * 0.05f),
            size: new Vector3(bodyWidth * 0.92f, cabinHeight, cabinLength),
            mat: MakeMat(litShader, bodyColor)
        );

        // ── WINDSHIELD (angled quad at front of cabin) ────────────────
        // Front face of cabin is at z = cabin center + cabinLength/2
        float cabinFrontZ = bodyLength * 0.05f + cabinLength * 0.5f;
        float windshieldBottom = bodyHeight;
        float windshieldTop = bodyHeight + cabinHeight;
        GameObject ws = new GameObject("Windshield");
        ws.transform.SetParent(transform, false);
        ws.transform.localPosition = new Vector3(0f, (windshieldBottom + windshieldTop) * 0.5f, cabinFrontZ);
        ws.transform.localRotation = Quaternion.Euler(15f, 0f, 0f); // slight tilt back

        MeshFilter wsMF = ws.AddComponent<MeshFilter>();
        MeshRenderer wsMR = ws.AddComponent<MeshRenderer>();
        wsMF.mesh = BuildQuadMesh(bodyWidth * 0.88f, cabinHeight);
        wsMR.material = MakeMat(litShader, windshieldColor);
        // No collider on windshield

        // ── WHEELS (4 corners) ────────────────────────────────────────
        float halfL = bodyLength * 0.5f - wheelRadius * 0.4f;
        float halfW = bodyWidth  * 0.5f + wheelWidth  * 0.3f;
        float wheelY = wheelRadius;

        SpawnWheel("Wheel_FL", transform, new Vector3(-halfW, wheelY,  halfL), litShader, wheelColor);
        SpawnWheel("Wheel_FR", transform, new Vector3( halfW, wheelY,  halfL), litShader, wheelColor);
        SpawnWheel("Wheel_RL", transform, new Vector3(-halfW, wheelY, -halfL), litShader, wheelColor);
        SpawnWheel("Wheel_RR", transform, new Vector3( halfW, wheelY, -halfL), litShader, wheelColor);
    }

    // ─────────────────────────────────────────────────────────────────
    //  Step 3: Resize root BoxCollider to match new car body
    // ─────────────────────────────────────────────────────────────────
    private void ResizeCollider()
    {
        // Remove old colliders (the default cube's box collider)
        foreach (var col in GetComponents<Collider>())
            Destroy(col);

        // Add a fresh BoxCollider sized to the full body envelope
        BoxCollider bc = gameObject.AddComponent<BoxCollider>();
        float totalHeight = bodyHeight + cabinHeight;
        bc.center = new Vector3(0f, totalHeight * 0.5f, 0f);
        bc.size   = new Vector3(bodyWidth, totalHeight, bodyLength);
    }

    // ─────────────────────────────────────────────────────────────────
    //  Helpers
    // ─────────────────────────────────────────────────────────────────
    private static GameObject CreateBox(string name, Transform parent, Vector3 localPos, Vector3 size, Material mat)
    {
        GameObject go = GameObject.CreatePrimitive(PrimitiveType.Cube);
        go.name = name;
        go.transform.SetParent(parent, false);
        go.transform.localPosition = localPos;
        go.transform.localScale = size;
        go.GetComponent<Renderer>().material = mat;

        // Remove extra colliders — root BoxCollider handles all physics
        Collider col = go.GetComponent<Collider>();
        if (col != null) Destroy(col);

        return go;
    }

    private void SpawnWheel(string name, Transform parent, Vector3 localPos, Shader shader, Color color)
    {
        GameObject wheel = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
        wheel.name = name;
        wheel.transform.SetParent(parent, false);
        wheel.transform.localPosition = localPos;
        // Cylinder's default axis is Y; rotate 90° on Z to make it roll on Z axis
        wheel.transform.localRotation = Quaternion.Euler(0f, 0f, 90f);
        wheel.transform.localScale = new Vector3(wheelRadius * 2f, wheelWidth * 0.5f, wheelRadius * 2f);
        wheel.GetComponent<Renderer>().material = MakeMat(shader, color);

        Collider col = wheel.GetComponent<Collider>();
        if (col != null) Destroy(col);
    }

    private static Mesh BuildQuadMesh(float w, float h)
    {
        Mesh m = new Mesh();
        float hw = w * 0.5f, hh = h * 0.5f;
        m.vertices = new Vector3[]
        {
            new Vector3(-hw, -hh, 0f),
            new Vector3( hw, -hh, 0f),
            new Vector3( hw,  hh, 0f),
            new Vector3(-hw,  hh, 0f)
        };
        m.triangles = new int[] { 0, 2, 1, 0, 3, 2 };
        m.RecalculateNormals();
        return m;
    }

    private static Material MakeMat(Shader shader, Color color)
    {
        Material mat = new Material(shader);
        mat.color = color;
        return mat;
    }
}
