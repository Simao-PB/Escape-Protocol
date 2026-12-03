using UnityEngine;
using System.Collections;
using System.Collections.Generic;

public enum MissionStep
{
    WakeUp,
    FindTool,
    OxygenRepair,
    EmergencySignal,
    EngineRepair,
    EarthProtocol,
    Completed
}

public class MissionManager : MonoBehaviour
{
    public static MissionManager Instance;

    public MissionStep currentStep = MissionStep.WakeUp;

    [Header("UI & Feedback")]
    public AudioSource voiceOverSource;
    public AudioClip emergencyWarningClip;
    public AudioClip o2RestoredClip;
    public AudioClip signalRestoredClip;
    public AudioClip engineRestoredClip;
    public AudioClip missionCompleteClip;

    private void Awake()
    {
        if (Instance == null) Instance = this;
        else Destroy(gameObject);
    }

    private void Start()
    {
        // Start game with Step 2 (Warning)
        StartCoroutine(IntroSequence());
    }

    private IEnumerator IntroSequence()
    {
        yield return new WaitForSeconds(2f);
        PlayVoiceOver(emergencyWarningClip);
    }

    public void AdvanceStep(MissionStep nextStep)
    {
        if (nextStep > currentStep)
        {
            currentStep = nextStep;
            Debug.Log("Mission Advanced: " + currentStep);
            
            switch (currentStep)
            {
                case MissionStep.OxygenRepair:
                    PlayVoiceOver(o2RestoredClip);
                    break;
                case MissionStep.EmergencySignal:
                    PlayVoiceOver(signalRestoredClip);
                    break;
                case MissionStep.EngineRepair:
                    PlayVoiceOver(engineRestoredClip);
                    break;
                case MissionStep.Completed:
                    PlayVoiceOver(missionCompleteClip);
                    OnMissionComplete();
                    break;
            }

            if (CockpitSystemController.Instance != null)
                CockpitSystemController.Instance.UpdateStatus();
            }
            }

    public void PlayVoiceOver(AudioClip clip)
    {
        if (clip != null && voiceOverSource != null)
        {
            voiceOverSource.PlayOneShot(clip);
        }
    }

    private void OnMissionComplete()
    {
        Debug.Log("SHIP LIBERTAS STABILIZED. MISSION COMPLETE.");
        
        if (OxygenSystemController.Instance != null)
            OxygenSystemController.Instance.RestoreSystem();
            
        if (EngineSystemController.Instance != null)
        {
            EngineSystemController.Instance.applyVibration = false;
            EngineSystemController.Instance.RestartEngine();
        }

        // Global lighting cleanup
        Light[] allLights = Object.FindObjectsByType<Light>(FindObjectsInactive.Include, FindObjectsSortMode.None);
        foreach (var l in allLights)
        {
            if (l.color == Color.red)
            {
                l.color = Color.white;
                l.intensity = 1.0f;
                var flick = l.GetComponent<FlickeringLight>();
                if (flick != null) flick.enabled = false;
            }
        }
    }
    }
