// ============================================================================
// File: EnvironmentSetup.cs
// Description: Master bootstrapper that builds the procedural road, spawns 20
//              curbside buildings, hooks CameraFollow onto Main Camera, and
//              configures a crisp blue sky gradient.
// Inputs:  None (Runs automatically on Start or via ManualSetup).
// Outputs: Populated road, buildings, configured CameraFollow, and blue skybox.
// ============================================================================

using UnityEngine;

public class EnvironmentSetup : MonoBehaviour
{
    [Header("Sky Settings")]
    [SerializeField] private Color skyColor = new Color(0.35f, 0.65f, 0.95f, 1f);
    [SerializeField] private Color horizonColor = new Color(0.75f, 0.85f, 0.98f, 1f);

    private void Start()
    {
        InitializeEnvironment();
    }

    /// <summary>
    /// Instantly generates road, buildings, camera tracking, and sky environment.
    /// </summary>
    public void InitializeEnvironment()
    {
        // 1. Ensure BuildingManager loads OSM buildings
        if (FindFirstObjectByType<GTAIndia.Environment.BuildingManager>() == null)
        {
            GameObject bmObj = new GameObject("BuildingManager");
            bmObj.AddComponent<GTAIndia.Environment.BuildingManager>();
        }

        // 2. Attach CameraFollow to Main Camera
        SetupCameraFollow();

        // 3. Configure Blue Skybox / Gradient
        SetupSkybox();
    }

    private void SetupCameraFollow()
    {
        Camera mainCam = Camera.main;
        if (mainCam == null)
        {
            mainCam = Object.FindFirstObjectByType<Camera>();
        }

        if (mainCam != null)
        {
            CameraFollow follow = mainCam.GetComponent<CameraFollow>();
            if (follow == null)
            {
                follow = mainCam.gameObject.AddComponent<CameraFollow>();
            }

            GameObject player = GameObject.Find("Rickshaw");
            if (player != null)
            {
                follow.Target = player.transform;
            }
        }
        else
        {
            Debug.LogWarning("[EnvironmentSetup] No Main Camera found in scene to attach CameraFollow.");
        }
    }

    private void SetupSkybox()
    {
        // Create procedural skybox material with blue gradient tints
        Shader skyShader = Shader.Find("Skybox/Procedural");
        if (skyShader != null)
        {
            Material skyMat = new Material(skyShader);
            skyMat.SetColor("_SkyTint", skyColor);
            skyMat.SetColor("_GroundColor", horizonColor);
            skyMat.SetFloat("_AtmosphereThickness", 1.0f);
            skyMat.SetFloat("_Exposure", 1.2f);
            RenderSettings.skybox = skyMat;
        }

        // Configure Camera clear flags and solid color fallback
        Camera mainCam = Camera.main;
        if (mainCam != null)
        {
            mainCam.clearFlags = CameraClearFlags.Skybox;
            mainCam.backgroundColor = skyColor;
        }
    }
}
