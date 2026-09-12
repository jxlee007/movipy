// ============================================================================
// File: BuildingGenerator.cs
// Description: Procedurally spawns 20 building cubes flanking both sides of the
//              road with randomized heights and Indian city colors (brown/red/orange).
//              Configures NavMeshObstacle and NavMeshModifier for non-walkability.
// Inputs:  Road half-width (4m), building count (20 total: 10 left, 10 right),
//          spacing (30m), base dimensions (10m x 10m x 15m).
// Outputs: Instantiated root GameObject containing 20 non-walkable building primitives.
// ============================================================================

using UnityEngine;
using UnityEngine.AI;
using Unity.AI.Navigation;

public class BuildingGenerator : MonoBehaviour
{
    [Header("Generation Settings")]
    [SerializeField] private int buildingsPerSide = 10; // Total 20 buildings (10 left + 10 right)
    [SerializeField] private float spacing = 30f;
    [SerializeField] private float roadHalfWidth = 4f;
    [SerializeField] private float curbOffset = 6f; // Center of building placed at roadHalfWidth + curbOffset

    private static readonly Color[] BuildingPalette = new Color[]
    {
        new Color(0.55f, 0.35f, 0.22f, 1f), // Terracotta Brown
        new Color(0.72f, 0.28f, 0.22f, 1f), // Brick Red
        new Color(0.85f, 0.48f, 0.18f, 1f), // Ochre Orange
        new Color(0.62f, 0.40f, 0.28f, 1f), // Dark Tan
        new Color(0.78f, 0.38f, 0.25f, 1f)  // Warm Rust
    };

    private void Start()
    {
        Generate();
    }

    /// <summary>
    /// Spawns 20 building cubes on both sides of the 500m road with collision and NavMesh exclusion.
    /// </summary>
    /// <returns>Root GameObject holding all generated buildings.</returns>
    public static GameObject Generate()
    {
        GameObject root = new GameObject("Procedural_Buildings");
        root.transform.position = Vector3.zero;

        Shader litShader = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");

        int countPerSide = 10; // 10 on Left, 10 on Right = 20 Buildings total
        float spacingAlongRoad = 30f;
        float lateralOffset = 10f; // 4m road half-width + 6m buffer to building center

        for (int i = 0; i < countPerSide; i++)
        {
            float zPos = 20f + (i * spacingAlongRoad);

            // Left side building
            SpawnBuilding(root.transform, new Vector3(-lateralOffset, 0f, zPos), litShader, i, "L");

            // Right side building
            SpawnBuilding(root.transform, new Vector3(lateralOffset, 0f, zPos), litShader, i, "R");
        }

        return root;
    }

    private static void SpawnBuilding(Transform parent, Vector3 basePos, Shader shader, int index, string side)
    {
        GameObject building = GameObject.CreatePrimitive(PrimitiveType.Cube);
        building.name = $"Building_{side}_{index:D2}";
        building.transform.SetParent(parent, false);

        // Randomized dimensions around 10m x 10m x 15m
        float width = Random.Range(8.5f, 11.5f);
        float depth = Random.Range(8.5f, 11.5f);
        float height = Random.Range(12f, 18f);

        // Position cube so base rests on ground level (Y = 0)
        building.transform.position = new Vector3(basePos.x, height * 0.5f, basePos.z);
        building.transform.localScale = new Vector3(width, height, depth);

        // Material with random Brown, Red, or Orange color
        Material mat = new Material(shader);
        mat.color = BuildingPalette[Random.Range(0, BuildingPalette.Length)];
        building.GetComponent<Renderer>().material = mat;

        // NavMesh Exclusion: Mark Non-Walkable via NavMeshModifier and NavMeshObstacle
        NavMeshModifier modifier = building.AddComponent<NavMeshModifier>();
        modifier.overrideArea = true;
        modifier.area = 1; // Unity standard 1 = "Not Walkable"

        NavMeshObstacle obstacle = building.AddComponent<NavMeshObstacle>();
        obstacle.carving = true;
        obstacle.shape = NavMeshObstacleShape.Box;
        obstacle.size = Vector3.one;
    }
}
