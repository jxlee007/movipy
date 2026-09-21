// ============================================================================
// File: BuildingMeshGenerator.cs
// Namespace: GTAIndia.Data
// Description: Procedural low-poly box mesh generator for OSM building footprints.
//              Optimized for mobile / Intel HD 520 GPU: shared material caching,
//              minimal vertex count, deterministic Indian architectural palette,
//              and automated NavMesh exclusion configuration.
// ============================================================================

using System;
using UnityEngine;
using Unity.AI.Navigation;

namespace GTAIndia.Data
{
    /// <summary>
    /// Generates optimized low-poly building 3D geometry and collider components from BuildingData.
    /// </summary>
    public static class BuildingMeshGenerator
    {
        // ── Indian Architectural Palette ─────────────────────────────────────────
        // Realistic regional palette: terracotta, brick red, ochre orange, warm rust,
        // sandstone tan, dusty mustard, cream stucco, and dark umber.
        private static readonly Color[] PaletteColors = new Color[]
        {
            new Color(0.72f, 0.28f, 0.22f, 1f), // Brick Red
            new Color(0.85f, 0.48f, 0.18f, 1f), // Ochre Orange
            new Color(0.55f, 0.35f, 0.22f, 1f), // Terracotta Brown
            new Color(0.78f, 0.38f, 0.25f, 1f), // Warm Rust
            new Color(0.79f, 0.66f, 0.49f, 1f), // Sandstone Tan
            new Color(0.80f, 0.64f, 0.29f, 1f), // Dusty Mustard
            new Color(0.62f, 0.40f, 0.28f, 1f), // Dark Tan
            new Color(0.88f, 0.84f, 0.76f, 1f)  // Pale Stucco Cream
        };

        // Cached shared materials — prevents hundreds of redundant draw calls and material allocations
        private static Material[] cachedPaletteMaterials;

        private const float MinDimension = 0.5f;

        /// <summary>
        /// Instantiates a low-poly building GameObject positioned at ground level with mesh, collider, and NavMesh settings.
        /// </summary>
        /// <param name="data">Validated BuildingData struct containing dimensions and position.</param>
        /// <param name="parent">Optional parent Transform for organizational hierarchy.</param>
        /// <returns>The created building GameObject, or null if data is unrecoverably invalid.</returns>
        public static GameObject CreateBuildingFromData(BuildingData data, Transform parent = null)
        {
            // Defensive validation and dimension clamping
            float width = Mathf.Max(data.width, MinDimension);
            float depth = Mathf.Max(data.depth, MinDimension);
            float height = Mathf.Max(data.height, MinDimension);

            if (data.width < MinDimension || data.depth < MinDimension || data.height < MinDimension)
            {
                Debug.LogWarning($"[BuildingMeshGenerator] Building {data.buildingId} has sub-minimum dimensions ({data.width:F1}x{data.height:F1}x{data.depth:F1}). Clamped to >= {MinDimension}m.");
            }

            // 1. Create root GameObject
            GameObject buildingGo = new GameObject($"Building_{data.buildingId}");
            if (parent != null)
            {
                buildingGo.transform.SetParent(parent, false);
            }

            // Position building: CenterX, CenterZ with Y placed at half height so base rests cleanly at Y = 0
            buildingGo.transform.position = new Vector3(data.centerX, height * 0.5f, data.centerZ);
            buildingGo.transform.rotation = Quaternion.identity;
            buildingGo.transform.localScale = Vector3.one;

            // 2. Generate and assign box mesh
            MeshFilter meshFilter = buildingGo.AddComponent<MeshFilter>();
            MeshRenderer meshRenderer = buildingGo.AddComponent<MeshRenderer>();

            Mesh boxMesh = GenerateBoxMesh(width, height, depth);
            boxMesh.name = $"Mesh_Building_{data.buildingId}";
            meshFilter.sharedMesh = boxMesh;

            // 3. Assign deterministic shared material based on BuildingID
            meshRenderer.sharedMaterial = GetPaletteMaterial(data.buildingId);

            // 4. Configure BoxCollider for physics and vehicle collision
            BoxCollider collider = buildingGo.AddComponent<BoxCollider>();
            collider.center = Vector3.zero;
            collider.size = new Vector3(width, height, depth);

            // 5. Configure NavMesh exclusion (Not Walkable)
            NavMeshModifier navModifier = buildingGo.AddComponent<NavMeshModifier>();
            navModifier.overrideArea = true;
            navModifier.area = 1; // Standard Unity NavMesh area 1 = "Not Walkable"

            // 6. Mark as static for Unity static batching optimization
            buildingGo.isStatic = true;

            return buildingGo;
        }

        /// <summary>
        /// Retrieves or initializes a cached shared material corresponding deterministically to the BuildingID.
        /// </summary>
        public static Material GetPaletteMaterial(long buildingId)
        {
            EnsureMaterialsInitialized();

            int index = (int)(Math.Abs(buildingId) % PaletteColors.Length);
            return cachedPaletteMaterials[index];
        }

        /// <summary>
        /// Ensures all palette materials are created once and cached using Universal Render Pipeline/Lit.
        /// </summary>
        private static void EnsureMaterialsInitialized()
        {
            if (cachedPaletteMaterials != null && cachedPaletteMaterials.Length == PaletteColors.Length)
                return;

            Shader litShader = Shader.Find("Universal Render Pipeline/Lit") 
                            ?? Shader.Find("Standard") 
                            ?? Shader.Find("Mobile/Diffuse") 
                            ?? Shader.Find("Diffuse");

            cachedPaletteMaterials = new Material[PaletteColors.Length];

            for (int i = 0; i < PaletteColors.Length; i++)
            {
                Material mat = new Material(litShader);
                mat.name = $"Mat_BuildingPalette_{i}";
                mat.color = PaletteColors[i];

                // URP specific smoothness / metallic tuning for stone/brick masonry
                if (mat.HasProperty("_Smoothness"))
                {
                    mat.SetFloat("_Smoothness", 0.15f);
                }
                if (mat.HasProperty("_Metallic"))
                {
                    mat.SetFloat("_Metallic", 0.0f);
                }

                cachedPaletteMaterials[i] = mat;
            }
        }

        /// <summary>
        /// Generates a low-poly 24-vertex box mesh with hard face normals and UV mapping.
        /// </summary>
        private static Mesh GenerateBoxMesh(float width, float height, float depth)
        {
            Mesh mesh = new Mesh();

            float hw = width * 0.5f;
            float hh = height * 0.5f;
            float hd = depth * 0.5f;

            // 24 vertices (4 per face to maintain flat face normals)
            Vector3[] vertices = new Vector3[24]
            {
                // Front face (+Z)
                new Vector3(-hw, -hh,  hd), new Vector3( hw, -hh,  hd), new Vector3( hw,  hh,  hd), new Vector3(-hw,  hh,  hd),
                // Back face (-Z)
                new Vector3( hw, -hh, -hd), new Vector3(-hw, -hh, -hd), new Vector3(-hw,  hh, -hd), new Vector3( hw,  hh, -hd),
                // Left face (-X)
                new Vector3(-hw, -hh, -hd), new Vector3(-hw, -hh,  hd), new Vector3(-hw,  hh,  hd), new Vector3(-hw,  hh, -hd),
                // Right face (+X)
                new Vector3( hw, -hh,  hd), new Vector3( hw, -hh, -hd), new Vector3( hw,  hh, -hd), new Vector3( hw,  hh,  hd),
                // Top face (+Y)
                new Vector3(-hw,  hh,  hd), new Vector3( hw,  hh,  hd), new Vector3( hw,  hh, -hd), new Vector3(-hw,  hh, -hd),
                // Bottom face (-Y)
                new Vector3(-hw, -hh, -hd), new Vector3( hw, -hh, -hd), new Vector3( hw, -hh,  hd), new Vector3(-hw, -hh,  hd)
            };

            Vector3[] normals = new Vector3[24]
            {
                Vector3.forward,  Vector3.forward,  Vector3.forward,  Vector3.forward,
                Vector3.back,     Vector3.back,     Vector3.back,     Vector3.back,
                Vector3.left,     Vector3.left,     Vector3.left,     Vector3.left,
                Vector3.right,    Vector3.right,    Vector3.right,    Vector3.right,
                Vector3.up,       Vector3.up,       Vector3.up,       Vector3.up,
                Vector3.down,     Vector3.down,     Vector3.down,     Vector3.down
            };

            Vector2 uv0 = new Vector2(0f, 0f);
            Vector2 uv1 = new Vector2(1f, 0f);
            Vector2 uv2 = new Vector2(1f, 1f);
            Vector2 uv3 = new Vector2(0f, 1f);

            Vector2[] uvs = new Vector2[24]
            {
                uv0, uv1, uv2, uv3,
                uv0, uv1, uv2, uv3,
                uv0, uv1, uv2, uv3,
                uv0, uv1, uv2, uv3,
                uv0, uv1, uv2, uv3,
                uv0, uv1, uv2, uv3
            };

            int[] triangles = new int[36]
            {
                0, 2, 1, 0, 3, 2,       // Front
                4, 6, 5, 4, 7, 6,       // Back
                8, 10, 9, 8, 11, 10,    // Left
                12, 14, 13, 12, 15, 14, // Right
                16, 18, 17, 16, 19, 18, // Top
                20, 22, 21, 20, 23, 22  // Bottom
            };

            mesh.vertices = vertices;
            mesh.normals = normals;
            mesh.uv = uvs;
            mesh.triangles = triangles;
            mesh.RecalculateBounds();

            return mesh;
        }
    }
}
