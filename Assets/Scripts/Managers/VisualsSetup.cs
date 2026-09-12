using UnityEngine;

public class VisualsSetup : MonoBehaviour
{
    void Start()
    {
        // Color the Rickshaw RED
        GameObject rickshaw = GameObject.Find("Rickshaw");
        if (rickshaw != null)
        {
            Renderer renderer = rickshaw.GetComponent<Renderer>();
            if (renderer != null)
            {
                Material mat = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                mat.color = Color.red;
                renderer.material = mat;
            }
        }

        // Color the Ground DARK GRAY with white grid lines (only if no material assigned)
        GameObject ground = GameObject.Find("Ground");
        if (ground != null)
        {
            Renderer renderer = ground.GetComponent<Renderer>();
            if (renderer != null && renderer.sharedMaterial == null)
            {
                Material mat = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                mat.color = new Color(0.3f, 0.3f, 0.3f); // Dark gray
                renderer.material = mat;
            }
        }
    }

    void OnDrawGizmos()
    {
        // Draw grid on ground (only in editor, not runtime)
        Gizmos.color = Color.white;
        float gridSize = 100f;
        float gridStep = 5f;

        for (float x = -gridSize / 2; x <= gridSize / 2; x += gridStep)
        {
            Gizmos.DrawLine(new Vector3(x, 0.01f, -gridSize / 2), new Vector3(x, 0.01f, gridSize / 2));
        }

        for (float z = -gridSize / 2; z <= gridSize / 2; z += gridStep)
        {
            Gizmos.DrawLine(new Vector3(-gridSize / 2, 0.01f, z), new Vector3(gridSize / 2, 0.01f, z));
        }
    }
}
