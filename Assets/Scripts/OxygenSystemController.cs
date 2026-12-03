using UnityEngine;
using System.Collections;
using System.Collections.Generic;

public class OxygenSystemController : MonoBehaviour
{
    public static OxygenSystemController Instance;

    [Header("State")]
    public bool isRepaired = false;
    public string correctCode = "4815";
    public string currentEnteredCode = "";
    public int valvesTurnedInOrder = 0;
    public int totalValves = 2;

    [Header("References")]
    public GameObject mainPanel;
    public GameObject screen;
    public List<Light> emergencyLights;
    public List<ParticleSystem> steamParticles;
    public AudioSource alarmAudio;
    public AudioSource ambientSteamAudio;

    [Header("Audio Clips")]
    public AudioClip keypadSuccessClip;
    public AudioClip keypadErrorClip;
    public AudioClip valveTurnClip;
    public AudioClip restoreSuccessClip;

    [Header("Materials")]
    public Material screenOkMaterial;
    public Material screenErrorMaterial;

    private AudioSource sfxSource;

    private void Awake()
    {
        Instance = this;
        sfxSource = gameObject.AddComponent<AudioSource>();
    }

    private void Start()
    {
        SetUnstableState();
    }

    public void SetUnstableState()
    {
        isRepaired = false;
        foreach (var ps in steamParticles) ps.Play();
        foreach (var light in emergencyLights)
        {
            light.color = Color.red;
            if (light.GetComponent<FlickeringLight>() == null)
                light.gameObject.AddComponent<FlickeringLight>();
            else
                light.GetComponent<FlickeringLight>().enabled = true;
        }
        if (alarmAudio) alarmAudio.Play();
        if (ambientSteamAudio) ambientSteamAudio.Play();
        if (screen && screenErrorMaterial) screen.GetComponent<Renderer>().material = screenErrorMaterial;
    }

    public void OnKeypadPress(string key)
    {
        if (isRepaired) return;
        if (MissionManager.Instance.currentStep < MissionStep.FindTool)
        {
            Debug.Log("Must leave quarters first.");
            return;
        }
        
        if (key == "C") 
{
            currentEnteredCode = "";
        }
        else if (key == "E") 
        {
            CheckCode();
        }
        else
        {
            if (currentEnteredCode.Length < 4)
                currentEnteredCode += key;
            // Play a generic beep? For now just log
        }
    }

    private void CheckCode()
    {
        if (currentEnteredCode == correctCode)
        {
            if (keypadSuccessClip) sfxSource.PlayOneShot(keypadSuccessClip);
            currentEnteredCode = "OK";
            Debug.Log("Code Correct! Panel Activated.");
        }
        else
        {
            if (keypadErrorClip) sfxSource.PlayOneShot(keypadErrorClip);
            currentEnteredCode = "";
            Debug.Log("Code Wrong!");
        }
    }

    public void OnValveTurn(int valveIndex)
    {
        if (isRepaired) return;
        if (currentEnteredCode != "OK") return;

        if (valveTurnClip) sfxSource.PlayOneShot(valveTurnClip);

        if (valveIndex == valvesTurnedInOrder)
        {
            valvesTurnedInOrder++;
            if (valvesTurnedInOrder >= totalValves)
            {
                RestoreSystem();
            }
        }
        else
        {
            valvesTurnedInOrder = 0;
        }
    }

    public void RestoreSystem()
    {
        isRepaired = true;
        foreach (var ps in steamParticles) ps.Stop();
        foreach (var light in emergencyLights)
        {
            light.color = Color.white;
            if (light.GetComponent<FlickeringLight>())
                light.GetComponent<FlickeringLight>().enabled = false;
        }
        if (alarmAudio) alarmAudio.Stop();
        if (ambientSteamAudio) ambientSteamAudio.Stop();
        if (screen && screenOkMaterial) screen.GetComponent<Renderer>().sharedMaterial = screenOkMaterial;
        if (restoreSuccessClip) AudioSource.PlayClipAtPoint(restoreSuccessClip, transform.position);
        
        if (MissionManager.Instance != null)
            MissionManager.Instance.AdvanceStep(MissionStep.OxygenRepair);

        Debug.Log("OXYGEN SYSTEM RESTORED!");
        }
        }

