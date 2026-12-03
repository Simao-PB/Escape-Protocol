using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;

public class JammedDoor : MonoBehaviour
{
    public bool isJammed = true;
    public Vector3 openPosOffset = new Vector3(0, 0, 1.2f);
    public float openSpeed = 1f;
    
    private Vector3 closedPos;
    private Vector3 targetPos;
    private bool isOpening = false;

    private void Start()
    {
        closedPos = transform.localPosition;
        targetPos = closedPos;
        
        var interactable = GetComponent<XRSimpleInteractable>();
        if (interactable != null)
        {
            interactable.selectEntered.AddListener((args) => TryOpen(args.interactorObject));
        }
    }

    private void Update()
    {
        if (isOpening)
        {
            transform.localPosition = Vector3.Lerp(transform.localPosition, targetPos, Time.deltaTime * openSpeed);
        }
    }

    public void TryOpen(IXRInteractor interactor)
    {
        if (isJammed)
        {
            // Check if interactor (or the other hand) is holding the crowbar
            bool hasCrowbar = false;
            // Simple check: is there a crowbar in the scene that is being held?
            GameObject crowbar = GameObject.Find("Starter_Crowbar");
            if (crowbar != null)
            {
                var grab = crowbar.GetComponent<XRGrabInteractable>();
                if (grab != null && grab.isSelected) hasCrowbar = true;
            }

            if (hasCrowbar)
            {
                Debug.Log("Door forced open with crowbar!");
                if (MissionManager.Instance != null)
                    MissionManager.Instance.AdvanceStep(MissionStep.FindTool);
                Unjam();
            }
else
            {
                Debug.Log("Door is jammed. Need a tool to force it open.");
            }
        }
        else
        {
            Open();
        }
    }

    public void Unjam()
    {
        isJammed = false;
        Open();
    }

    private void Open()
    {
        isOpening = true;
        targetPos = closedPos + openPosOffset;
    }
}
