using UnityEngine;

[DisallowMultipleComponent]
public class CarGeometry : MonoBehaviour
{
    [Header("Dimensions")]
    public float bodyLength = 4f;
    public float bodyWidth = 1.8f;
    public float bodyHeight = 0.9f;
    public float cabinHeight = 1f;
    public float wheelRadius = 0.35f;
    public float wheelWidth = 0.25f;

    [Header("Colors")]
    public Color bodyColor = new Color(0.85f, 0.1f, 0.1f, 1f);
    public Color wheelColor = new Color(0.12f, 0.12f, 0.12f, 1f);
    public Color windshieldColor = new Color(0.55f, 0.8f, 0.95f, 0.8f);

    private void Awake()
    {
        ApplyColors();
    }

    public void ApplyColors()
    {
        Shader litShader = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");

        // Chassis & Cabin
        Material bodyMat = new Material(litShader) { color = bodyColor };
        Transform chassis = transform.Find("Chassis");
        if (chassis != null && chassis.TryGetComponent<Renderer>(out var r1)) r1.material = bodyMat;

        Transform cabin = transform.Find("Cabin");
        if (cabin != null && cabin.TryGetComponent<Renderer>(out var r2)) r2.material = bodyMat;

        // Windshield
        Material windMat = new Material(litShader) { color = windshieldColor };
        Transform windshield = transform.Find("Windshield");
        if (windshield != null && windshield.TryGetComponent<Renderer>(out var r3)) r3.material = windMat;

        // Wheels
        Material wheelMat = new Material(litShader) { color = wheelColor };
        string[] wheelNames = { "Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR" };
        foreach (var wName in wheelNames)
        {
            Transform w = transform.Find(wName);
            if (w != null && w.TryGetComponent<Renderer>(out var wr)) wr.material = wheelMat;
        }
    }
}
