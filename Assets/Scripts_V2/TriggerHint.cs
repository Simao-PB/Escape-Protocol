using UnityEngine;

public class TriggerHint : MonoBehaviour
{
    [Header("Mensagem")]
    [TextArea(3, 6)]
    public string hintMessage;

    [Header("Objetivo opcional")]
    public bool updateObjective = false;

    [TextArea(2, 4)]
    public string newObjective;

    [Header("Configuração")]
    public bool onlyOnce = true;
    public float duration = 6f;

    private bool used = false;

    private void OnTriggerEnter(Collider other)
    {
        if (onlyOnce && used) return;

        if (!other.CompareTag("Player"))
            return;

        used = true;

        Debug.Log("Trigger de dica ativado: " + gameObject.name);

        if (HintManager.Instance != null)
        {
            HintManager.Instance.ShowHintForSeconds(hintMessage, duration);

            if (updateObjective)
                HintManager.Instance.SetObjective(newObjective);
        }
        else
        {
            Debug.LogWarning("Não existe HintManager na cena.");
        }
    }
}