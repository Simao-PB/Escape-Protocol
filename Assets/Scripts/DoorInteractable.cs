using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;

public class DoorInteractable : MonoBehaviour
{
    public Vector3 openRotation = new Vector3(0, 90, 0);
    public Vector3 closedRotation = Vector3.zero;
    public float speed = 2f;
    public bool isOpen = false;

    private Quaternion targetRotation;

    private void Start()
    {
        targetRotation = Quaternion.Euler(closedRotation);
        var interactable = GetComponent<XRSimpleInteractable>();
        if (interactable != null)
        {
            interactable.selectEntered.AddListener((args) => ToggleDoor());
        }
    }

    private void Update()
    {
        transform.localRotation = Quaternion.Slerp(transform.localRotation, targetRotation, Time.deltaTime * speed);
    }

    public void ToggleDoor()
    {
        isOpen = !isOpen;
        targetRotation = Quaternion.Euler(isOpen ? openRotation : closedRotation);
    }
}
