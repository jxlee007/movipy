// ============================================================================
// File: RoadGenerator.cs
// Description: Procedurally generates a straight 500m x 8m road with a yellow
//              center line quad overlay and a baked walkable NavMesh surface.
// ============================================================================

using UnityEngine;
using Unity.AI.Navigation;

public class RoadGenerator : MonoBehaviour
{
    [Header("Road Dimensions")]
    [SerializeField] private float roadLength = 500f;
    [SerializeField] private float roadWidth = 8f;
    [SerializeField] private float roadThickness = 0.2f;

    [Header("Center Line")]
    [SerializeField] private float lineWidth = 0.25f;
    [SerializeField] private Color roadColor = new Color(0.2f, 0.2f, 0.2f, 1f);
    [SerializeField] private Color lineColor = new Color(1f, 0.82f, 0.05f, 1f);

    private void Start()
    {
        Generate();
    }

    /// <summary>
    /// Generates the straight road with asphalt material, center stripe, and NavMesh.
    /// Can be invoked statically from anywhere or via component instance.
    /// </summary>
    /// <returns>The root road GameObject.</returns>
    public static GameObject Generate()
    {
        GameObject existing = GameObject.Find("Procedural_Road");
        if (existing != null)
        {
            var existingNav = existing.GetComponent<NavMeshSurface>();
            if (existingNav != null)
            {
                existingNav.BuildNavMesh();
            }
            return existing;
        }

        GameObject root = new GameObject("Procedural_Road");
        root.transform.position = Vector3.zero;

        // 1. Asphalt Road Surface (500m x 8m)
        GameObject road = GameObject.CreatePrimitive(PrimitiveType.Cube);
        road.name = "Road_Asphalt";
        road.transform.SetParent(root.transform, false);

        // Position road so start is at origin (0, 0, 0) and top surface aligns with Y = 0
        float halfLength = 250f;
        road.transform.localPosition = new Vector3(0f, -0.1f, halfLength);
        road.transform.localScale = new Vector3(8f, 0.2f, 500f);

        // Asphalt Material (URP Lit / Fallback)
        Shader litShader = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");
        Material asphaltMat = new Material(litShader);
        asphaltMat.color = new Color(0.2f, 0.2f, 0.2f, 1f);
        road.GetComponent<Renderer>().material = asphaltMat;

        // 2. Yellow Center Line (Quad Overlay slightly above road surface)
        GameObject centerLine = GameObject.CreatePrimitive(PrimitiveType.Quad);
        centerLine.name = "Road_CenterLine";
        centerLine.transform.SetParent(root.transform, false);

        centerLine.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
        centerLine.transform.localPosition = new Vector3(0f, 0.015f, halfLength);
        centerLine.transform.localScale = new Vector3(0.25f, 500f, 1f);

        // Remove collider from visual stripe to prevent wheel bounce
        Collider lineCol = centerLine.GetComponent<Collider>();
        if (lineCol != null) Object.Destroy(lineCol);

        // Yellow Stripe Material (URP Unlit / Fallback)
        Shader unlitShader = Shader.Find("Universal Render Pipeline/Unlit") ?? Shader.Find("Unlit/Color") ?? litShader;
        Material lineMat = new Material(unlitShader);
        lineMat.color = new Color(1f, 0.82f, 0.05f, 1f);
        centerLine.GetComponent<Renderer>().material = lineMat;

        // 3. NavMesh Walkable Surface across Road and Ground
        NavMeshSurface navSurface = root.AddComponent<NavMeshSurface>();
        navSurface.collectObjects = CollectObjects.All;
        navSurface.useGeometry = UnityEngine.AI.NavMeshCollectGeometry.PhysicsColliders;
        navSurface.BuildNavMesh();

        Debug.Log("[RoadGenerator] Successfully generated road and baked NavMeshSurface.");
        return root;
    }
}
