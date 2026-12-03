using UnityEngine;

public class FlickeringLight : MonoBehaviour
{
    private Light lightComponent;
    public float minIntensity = 0.5f;
    public float maxIntensity = 1.5f;
    public float speed = 1.0f;

    private void Start()
    {
        lightComponent = GetComponent<Light>();
    }

    private void Update()
    {
        if (lightComponent == null) return;
        lightComponent.intensity = Mathf.Lerp(minIntensity, maxIntensity, Mathf.PingPong(Time.time * speed, 1.0f));
    }
}
