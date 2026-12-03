using UnityEngine;

public class ReactorPuzzleController : MonoBehaviour
{
    [Header("Estado")]
    public bool moduleInserted = false;
    public bool coolantPressed = false;
    public bool pressurePressed = false;
    public bool reactorActivated = false;

    [Header("Luzes vermelhas")]
    public GameObject redLightRight; // Coolant
    public GameObject redLightLeft;  // Pressure

    [Header("Luzes verdes")]
    public GameObject greenLightRight; // Coolant
    public GameObject greenLightLeft;  // Pressure

    [Header("Cartão do cockpit")]
    public GameObject cockpitCardBox;
    public GameObject cockpitCard;

    [Header("Sons")]
    public AudioSource audioSource;
    public AudioClip moduleClip;
    public AudioClip buttonClip;
    public AudioClip successClip;

    private void Start()
    {
        if (redLightRight != null) redLightRight.SetActive(true);
        if (redLightLeft != null) redLightLeft.SetActive(true);

        if (greenLightRight != null) greenLightRight.SetActive(false);
        if (greenLightLeft != null) greenLightLeft.SetActive(false);

        if (cockpitCardBox != null) cockpitCardBox.SetActive(false);
        if (cockpitCard != null) cockpitCard.SetActive(false);

        Debug.Log("Sistema do reator iniciado.");
    }

    public void ModuleInserted()
    {
        if (moduleInserted) return;

        moduleInserted = true;

        PlaySound(moduleClip);

        Debug.Log("Módulo inserido. Botões Coolant e Pressure desbloqueados.");
    }

    public void PressCoolant()
    {
        if (!moduleInserted)
        {
            Debug.Log("Coolant bloqueado. Falta colocar o módulo.");
            return;
        }

        if (coolantPressed) return;

        coolantPressed = true;

        if (redLightRight != null)
            redLightRight.SetActive(false);

        PlaySound(buttonClip);

        Debug.Log("Coolant pressionado. Luz vermelha da direita apagada.");
    }

    public void PressPressure()
    {
        if (!moduleInserted)
        {
            Debug.Log("Pressure bloqueado. Falta colocar o módulo.");
            return;
        }

        if (pressurePressed) return;

        pressurePressed = true;

        if (redLightLeft != null)
            redLightLeft.SetActive(false);

        PlaySound(buttonClip);

        Debug.Log("Pressure pressionado. Luz vermelha da esquerda apagada.");
    }

    // Estes dois métodos existem para não estragar eventos antigos
    public void ActivateCoolant()
    {
        PressCoolant();
    }

    public void ActivatePressure()
    {
        PressPressure();
    }

    public void ActivateReactor()
    {
        if (!moduleInserted)
        {
            Debug.Log("Falta colocar o módulo.");
            return;
        }

        if (!coolantPressed)
        {
            Debug.Log("Falta carregar no botão Coolant.");
            return;
        }

        if (!pressurePressed)
        {
            Debug.Log("Falta carregar no botão Pressure.");
            return;
        }

        if (reactorActivated) return;

        reactorActivated = true;

        if (greenLightRight != null)
            greenLightRight.SetActive(true);

        if (greenLightLeft != null)
            greenLightLeft.SetActive(true);

        PlaySound(successClip);

        if (cockpitCardBox != null)
            cockpitCardBox.SetActive(true);

        if (cockpitCard != null)
            cockpitCard.SetActive(true);

        Debug.Log("Reator ativado. Luzes verdes ligadas. Cartão do cockpit desbloqueado.");
    }

    private void PlaySound(AudioClip clip)
    {
        if (audioSource != null && clip != null)
            audioSource.PlayOneShot(clip);
    }
}