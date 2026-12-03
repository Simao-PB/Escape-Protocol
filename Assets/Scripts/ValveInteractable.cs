using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;

public class ValveInteractable : MonoBehaviour
{
    public int valveIndex;
    private bool isTurned = false;
    private XRSimpleInteractable interactable;

    private void Start()
    {
        interactable = GetComponent<XRSimpleInteractable>();
        if (interactable != null)
        {
            interactable.selectEntered.AddListener((args) => OnTurn());
        }
    }

    public void OnTurn()
    {
        if (isTurned) return;
        isTurned = true;
        // Visual rotation
        transform.Rotate(Vector3.up, 90f);
        if (OxygenSystemController.Instance != null)
            OxygenSystemController.Instance.OnValveTurn(valveIndex);
    }
}
