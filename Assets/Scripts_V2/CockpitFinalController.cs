using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

public class CockpitFinalController : MonoBehaviour
{
    [Header("Estado das alavancas")]
    public bool lever1Done = false;
    public bool lever2Done = false;
    public bool lever3Done = false;

    [Header("Estado final")]
    public bool gameFinished = false;

    [Header("Cena para voltar")]
    public string startSceneName = "Start";
    public float returnDelay = 5f;

    [Header("Objetos para ativar no fim")]
    public GameObject[] objectsToEnableOnFinish;

    [Header("Objetos para desativar no fim")]
    public GameObject[] objectsToDisableOnFinish;

    [Header("Luzes")]
    public Light[] warningLights;
    public Light[] successLights;

    [Header("Áudio")]
    public AudioSource audioSource;
    public AudioClip leverClip;
    public AudioClip finishClip;

    public void LeverActivated(int leverIndex)
    {
        if (gameFinished) return;

        if (leverIndex == 0)
            lever1Done = true;
        else if (leverIndex == 1)
            lever2Done = true;
        else if (leverIndex == 2)
            lever3Done = true;

        PlaySound(leverClip);

        Debug.Log("Alavanca " + leverIndex + " ativada.");

        if (AllLeversDone())
        {
            Debug.Log("Todas as alavancas foram ativadas. Botão final desbloqueado.");
        }
    }

    public void FinishGame()
    {
        if (!AllLeversDone())
        {
            Debug.Log("Ainda falta ativar uma ou mais alavancas.");
            return;
        }

        if (gameFinished) return;

        gameFinished = true;

        PlaySound(finishClip);

        foreach (Light light in warningLights)
        {
            if (light != null)
                light.enabled = false;
        }

        foreach (Light light in successLights)
        {
            if (light != null)
                light.enabled = true;
        }

        foreach (GameObject obj in objectsToEnableOnFinish)
        {
            if (obj != null)
                obj.SetActive(true);
        }

        foreach (GameObject obj in objectsToDisableOnFinish)
        {
            if (obj != null)
                obj.SetActive(false);
        }

        Debug.Log("MISSÃO COMPLETA. A voltar ao menu em " + returnDelay + " segundos.");

        StartCoroutine(ReturnToMenuAfterDelay());
    }

    private IEnumerator ReturnToMenuAfterDelay()
    {
        yield return new WaitForSeconds(returnDelay);

        Time.timeScale = 1f;
        SceneManager.LoadScene(startSceneName);
    }

    private bool AllLeversDone()
    {
        return lever1Done && lever2Done && lever3Done;
    }

    private void PlaySound(AudioClip clip)
    {
        if (audioSource != null && clip != null)
            audioSource.PlayOneShot(clip);
    }
}