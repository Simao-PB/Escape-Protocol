using UnityEngine;
using System.Collections;
using System.Collections.Generic;

public class EngineSystemController : MonoBehaviour
{
    public static EngineSystemController Instance;

    [Header("State")]
    public bool isPowerOff = false;
    public bool isComponentInstalled = false;
    public bool isEngineRunning = false;
    public int sequenceStep = 0;

    [Header("References")]
    public GameObject reactorCore;
    public Light reactorGlow;
    public List<ParticleSystem> sparkParticles;
    public AudioSource engineHumAudio;
    public AudioSource alarmAudio;
    public GameObject repairComponentSlot;

    [Header("Materials")]
    public Material coreOfflineMaterial;
    public Material coreOnlineMaterial;

    [Header("Intensity")]
    public float vibrationIntensity = 0.05f;
    public bool applyVibration = true;
    private Vector3 originalCameraPos;
    private Camera mainCam;
    private AudioSource sfxSource;

    private void Awake()
    {
        Instance = this;
        mainCam = Camera.main;
        if (mainCam != null) originalCameraPos = mainCam.transform.localPosition;
        sfxSource = gameObject.AddComponent<AudioSource>();
    }

    private void Start()
    {
        SetUnstableState();
    }

    private void Update()
    {
        if (!isEngineRunning && !isPowerOff && reactorGlow != null)
        {
            // Pulsate red light when unstable
            reactorGlow.intensity = Mathf.PingPong(Time.time * 2f, 3f) + 1f;
            
            // Apply ship vibration
            if (applyVibration && mainCam != null)
            {
                mainCam.transform.localPosition = originalCameraPos + Random.insideUnitSphere * vibrationIntensity;
            }
        }
        else if (mainCam != null && isEngineRunning)
        {
            // Subtle hum vibration when running
            mainCam.transform.localPosition = originalCameraPos + Random.insideUnitSphere * (vibrationIntensity * 0.2f);
        }
        else if (mainCam != null)
        {
            mainCam.transform.localPosition = originalCameraPos;
        }
    }

    public void SetUnstableState()
    {
        isEngineRunning = false;
        if (reactorGlow) { reactorGlow.color = Color.red; reactorGlow.enabled = true; }
        if (alarmAudio) alarmAudio.Play();
        foreach (var ps in sparkParticles) ps.Play();
        if (engineHumAudio) engineHumAudio.Stop();
    }

    public void TogglePower(bool on)
    {
        if (MissionManager.Instance.currentStep < MissionStep.EmergencySignal)
        {
            Debug.Log("Cannot operate engine systems before restoring emergency signal.");
            return;
        }
        isPowerOff = !on;
Debug.Log("Power is now: " + (on ? "ON" : "OFF"));
        if (!on)
        {
            foreach (var ps in sparkParticles) ps.Stop();
            if (reactorGlow) reactorGlow.enabled = false;
        }
        else
        {
            if (!isEngineRunning)
            {
                foreach (var ps in sparkParticles) ps.Play();
                if (reactorGlow) { reactorGlow.enabled = true; reactorGlow.color = Color.red; }
            }
        }
    }

    public void InstallComponent()
    {
        if (!isPowerOff)
        {
            Debug.Log("DANGER: Cannot install component while power is ON!");
            return;
        }
        isComponentInstalled = true;
        Debug.Log("Component Installed!");
        if (repairComponentSlot)
        {
            repairComponentSlot.SetActive(true);
            repairComponentSlot.GetComponent<Renderer>().sharedMaterial.color = Color.blue;
        }
    }

    public void OnSequenceInput(int step)
    {
        if (!isComponentInstalled || isPowerOff) return;

        if (step == sequenceStep)
        {
            sequenceStep++;
            Debug.Log("Sequence Step " + sequenceStep + " Correct!");
        }
        else
        {
            Debug.Log("Sequence Failed. Reset.");
            sequenceStep = 0;
        }
    }

    public void RestartEngine()
    {
        if (isComponentInstalled && sequenceStep >= 3)
        {
            isEngineRunning = true;
            Debug.Log("ENGINE RESTARTED!");
            RestoreSystem();
        }
        else
        {
            Debug.Log("Cannot restart engine. Requirements not met.");
        }
    }

    private void RestoreSystem()
    {
        foreach (var ps in sparkParticles) ps.Stop();
        if (reactorGlow)
        {
            reactorGlow.enabled = true;
            reactorGlow.color = Color.cyan;
            reactorGlow.intensity = 8.0f;
        }
        if (alarmAudio) alarmAudio.Stop();
        if (engineHumAudio) engineHumAudio.Play();
        
        if (reactorCore && coreOnlineMaterial) 
            reactorCore.GetComponent<Renderer>().sharedMaterial = coreOnlineMaterial;
        else if (reactorCore) 
            reactorCore.GetComponent<Renderer>().sharedMaterial.color = Color.cyan;

        if (MissionManager.Instance != null)
            MissionManager.Instance.AdvanceStep(MissionStep.EngineRepair);
        }
        }
