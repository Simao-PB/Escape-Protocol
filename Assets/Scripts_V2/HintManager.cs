using System.Collections;
using TMPro;
using UnityEngine;

public class HintManager : MonoBehaviour
{
    public static HintManager Instance;

    [Header("Textos")]
    public TMP_Text hintText;
    public TMP_Text objectiveText;

    [Header("Painel da dica")]
    public CanvasGroup hintCanvasGroup;

    [Header("Tempo")]
    public float defaultDuration = 6f;

    [Header("Som opcional")]
    public AudioSource audioSource;
    public AudioClip hintSound;

    private Coroutine hideCoroutine;

    private void Awake()
    {
        Instance = this;

        if (hintCanvasGroup != null)
            hintCanvasGroup.alpha = 0f;

        if (hintText != null)
            hintText.text = "";
    }

    public void ShowHint(string message)
    {
        ShowHintForSeconds(message, defaultDuration);
    }

    public void ShowHintForSeconds(string message, float duration)
    {
        if (hintText != null)
            hintText.text = message;

        if (hintCanvasGroup != null)
            hintCanvasGroup.alpha = 1f;

        if (audioSource != null && hintSound != null)
            audioSource.PlayOneShot(hintSound);

        if (hideCoroutine != null)
            StopCoroutine(hideCoroutine);

        hideCoroutine = StartCoroutine(HideAfterSeconds(duration));
    }

    public void SetObjective(string objective)
    {
        if (objectiveText != null)
            objectiveText.text = objective;
    }

    public void HideHint()
    {
        if (hintCanvasGroup != null)
            hintCanvasGroup.alpha = 0f;
    }

    private IEnumerator HideAfterSeconds(float seconds)
    {
        yield return new WaitForSeconds(seconds);

        if (hintCanvasGroup != null)
            hintCanvasGroup.alpha = 0f;
    }
}