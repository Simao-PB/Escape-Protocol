using UnityEngine;
using TMPro;

public class O2SystemController : MonoBehaviour
{
    [Header("Estado")]
    public bool oxygenRestored = false;

    [Header("Partículas de fuga")]
    public ParticleSystem[] leakParticles;

    [Header("Luzes de emergência")]
    public Light[] redLights;
    public Light[] normalLights;

    [Header("Sons")]
    public AudioSource alarmSound;
    public AudioSource successSound;

    [Header("Texto opcional")]
    public TMP_Text statusText;

    [Header("Objetos opcionais")]
    public GameObject[] objectsToEnableWhenFixed;
    public GameObject[] objectsToDisableWhenFixed;

    void Start()
    {
        StartLeakState();
    }

    public void StartLeakState()
    {
        oxygenRestored = false;

        foreach (ParticleSystem ps in leakParticles)
        {
            if (ps != null)
                ps.Play();
        }

        foreach (Light light in redLights)
        {
            if (light != null)
                light.enabled = true;
        }

        foreach (Light light in normalLights)
        {
            if (light != null)
                light.enabled = false;
        }

        if (alarmSound != null)
            alarmSound.Play();

        if (statusText != null)
            statusText.text = "O2 CRITICAL";
    }

    public void RestoreOxygen()
    {
        if (oxygenRestored) return;

        oxygenRestored = true;

        foreach (ParticleSystem ps in leakParticles)
        {
            if (ps != null)
            {
                ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            }
        }

        foreach (Light light in redLights)
        {
            if (light != null)
                light.enabled = false;
        }

        foreach (Light light in normalLights)
        {
            if (light != null)
                light.enabled = true;
        }

        foreach (GameObject obj in objectsToEnableWhenFixed)
        {
            if (obj != null)
                obj.SetActive(true);
        }

        foreach (GameObject obj in objectsToDisableWhenFixed)
        {
            if (obj != null)
                obj.SetActive(false);
        }

        if (alarmSound != null)
            alarmSound.Stop();

        if (successSound != null)
            successSound.Play();

        if (statusText != null)
            statusText.text = "O2 STABLE";

        Debug.Log("O2 estabilizado.");
    }
}