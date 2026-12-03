using UnityEngine;
using TMPro;

public class O2CodePanel : MonoBehaviour
{
    [Header("Código correto")]
    public string correctCode = "2486";
    public int maxDigits = 4;

    [Header("Sistema de O2")]
    public O2SystemController o2System;

    [Header("Display")]
    public TMP_Text displayText;

    [Header("Sons opcionais")]
    public AudioSource buttonSound;
    public AudioSource wrongSound;
    public AudioSource correctSound;

    private string currentCode = "";
    private bool solved = false;

    public void PressNumber(string number)
    {
        if (solved) return;

        if (currentCode.Length >= maxDigits)
            return;

        currentCode += number;

        if (buttonSound != null)
            buttonSound.Play();

        UpdateDisplay();
    }

    public void SubmitCode()
    {
        if (solved) return;

        if (currentCode == correctCode)
        {
            solved = true;

            if (correctSound != null)
                correctSound.Play();

            if (displayText != null)
                displayText.text = "O2 RESTORED";

            if (o2System != null)
                o2System.RestoreOxygen();
        }
        else
        {
            if (wrongSound != null)
                wrongSound.Play();

            currentCode = "";

            if (displayText != null)
                displayText.text = "ERROR";
        }
    }

    public void ClearCode()
    {
        if (solved) return;

        currentCode = "";
        UpdateDisplay();
    }

    private void UpdateDisplay()
    {
        if (displayText == null) return;

        string hidden = "";

        for (int i = 0; i < currentCode.Length; i++)
        {
            hidden += "*";
        }

        displayText.text = hidden;
    }
}