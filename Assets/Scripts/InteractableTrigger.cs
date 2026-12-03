using UnityEngine;
using UnityEngine.Events;
using UnityEngine.XR.Interaction.Toolkit;

public class InteractableTrigger : MonoBehaviour
{
    public UnityEvent onInteract = new UnityEvent();
    
    private void Start()
    {
        var interactable = GetComponent<XRSimpleInteractable>();
        if (interactable != null)
        {
            interactable.selectEntered.AddListener((args) => onInteract.Invoke());
        }
    }
}
