using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;

public class KeypadButton : MonoBehaviour
{
    public string keyValue;
    private XRSimpleInteractable interactable;

    private void Start()
    {
        interactable = GetComponent<XRSimpleInteractable>();
        if (interactable != null)
        {
            interactable.selectEntered.AddListener((args) => OnPress());
        }
    }
    
    public void OnPress()
    {
        if (OxygenSystemController.Instance != null)
            OxygenSystemController.Instance.OnKeypadPress(keyValue);
    }
}
