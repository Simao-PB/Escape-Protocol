using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;

public class MissionInteraction : MonoBehaviour
{
    public MissionStep requiredStep;
    public MissionStep nextStep;
    public string interactionMessage;

    public void OnInteract()
    {
        if (MissionManager.Instance.currentStep == requiredStep)
        {
            Debug.Log(interactionMessage);
            MissionManager.Instance.AdvanceStep(nextStep);
        }
        else
        {
            Debug.Log("Requirements not met for this interaction.");
        }
    }
}
