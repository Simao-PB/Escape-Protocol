using UnityEngine;
using System.Collections;
using System.Collections.Generic;

public class CockpitSystemController : MonoBehaviour
{
    public static CockpitSystemController Instance;

    [Header("Screens")]
    public Renderer oxygenScreen;
    public Renderer engineScreen;
    public Renderer communicationScreen;
    public Renderer energyScreen;

    [Header("Materials")]
    public Material okMaterial;
    public Material errorMaterial;

    private void Awake()
    {
        Instance = this;
    }

    private void Start()
    {
        UpdateStatus();
    }

    public void UpdateStatus()
    {
        if (MissionManager.Instance == null) return;

        MissionStep step = MissionManager.Instance.currentStep;

        if (oxygenScreen) oxygenScreen.sharedMaterial = (step >= MissionStep.OxygenRepair) ? okMaterial : errorMaterial;
        if (engineScreen) engineScreen.sharedMaterial = (step >= MissionStep.EngineRepair) ? okMaterial : errorMaterial;
        if (communicationScreen) communicationScreen.sharedMaterial = (step >= MissionStep.EmergencySignal) ? okMaterial : errorMaterial;
        if (energyScreen) energyScreen.sharedMaterial = okMaterial; // Energy starts OK for simple logic
    }
}
