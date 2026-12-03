using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;

public class CockpitLever : MonoBehaviour
{
    [Header("Referências")]
    public CockpitFinalController cockpitController;
    public XRSimpleInteractable interactable;
    public Transform leverPivot;

    [Header("ID da alavanca")]
    public int leverIndex = 0;

    [Header("Rotação")]
    public Vector3 rotationAxis = new Vector3(1, 0, 0);
    public float rotationDegrees = -45f;
    public float rotationSpeed = 5f;

    private bool activated = false;
    private Quaternion startRotation;
    private Quaternion targetRotation;

    private void Awake()
    {
        if (interactable == null)
            interactable = GetComponent<XRSimpleInteractable>();

        if (leverPivot == null)
            leverPivot = transform;
    }

    private void Start()
    {
        startRotation = leverPivot.localRotation;
        targetRotation = startRotation;

        if (interactable != null)
            interactable.selectEntered.AddListener(OnSelected);
    }

    private void Update()
    {
        leverPivot.localRotation = Quaternion.Lerp(
            leverPivot.localRotation,
            targetRotation,
            Time.deltaTime * rotationSpeed
        );
    }

    private void OnSelected(SelectEnterEventArgs args)
    {
        if (activated) return;

        activated = true;

        targetRotation = startRotation * Quaternion.Euler(rotationAxis * rotationDegrees);

        if (cockpitController != null)
            cockpitController.LeverActivated(leverIndex);
    }
}