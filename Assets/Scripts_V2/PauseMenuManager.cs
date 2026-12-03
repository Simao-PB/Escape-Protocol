using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.XR;

public class PauseMenuManager : MonoBehaviour
{
    [Header("Menu")]
    public GameObject pauseCanvas;

    [Header("Cenas")]
    public string startSceneName = "Start";
    public string gameSceneName = "Mapa Completo";

    [Header("Componentes de movimento para desligar durante pausa")]
    public Behaviour[] movementComponentsToDisable;

    private bool isPaused = false;

    private bool previousMenuButton = false;
    private bool previousPrimaryButton = false;

    void Start()
    {
        if (pauseCanvas != null)
            pauseCanvas.SetActive(false);

        Time.timeScale = 1f;
    }

    void Update()
    {
        bool menuPressed = false;
        bool primaryPressed = false;

        InputDevice leftHand = InputDevices.GetDeviceAtXRNode(XRNode.LeftHand);

        if (leftHand.isValid)
        {
            leftHand.TryGetFeatureValue(CommonUsages.menuButton, out menuPressed);
            leftHand.TryGetFeatureValue(CommonUsages.primaryButton, out primaryPressed);
        }

        bool pressedNow =
            (menuPressed && !previousMenuButton) ||
            (primaryPressed && !previousPrimaryButton) ||
            Input.GetKeyDown(KeyCode.Escape);

        if (pressedNow)
        {
            TogglePause();
        }

        previousMenuButton = menuPressed;
        previousPrimaryButton = primaryPressed;
    }

    public void TogglePause()
    {
        if (isPaused)
            ContinueGame();
        else
            PauseGame();
    }

    public void PauseGame()
    {
        isPaused = true;

        if (pauseCanvas != null)
            pauseCanvas.SetActive(true);

        foreach (Behaviour component in movementComponentsToDisable)
        {
            if (component != null)
                component.enabled = false;
        }

        Time.timeScale = 0f;

        Debug.Log("Jogo em pausa.");
    }

    public void ContinueGame()
    {
        isPaused = false;

        Time.timeScale = 1f;

        if (pauseCanvas != null)
            pauseCanvas.SetActive(false);

        foreach (Behaviour component in movementComponentsToDisable)
        {
            if (component != null)
                component.enabled = true;
        }

        Debug.Log("Jogo retomado.");
    }

    public void RestartGame()
    {
        Time.timeScale = 1f;
        SceneManager.LoadScene(gameSceneName);
    }

    public void QuitToMenu()
    {
        Time.timeScale = 1f;
        SceneManager.LoadScene(startSceneName);
    }

    public void QuitGame()
    {
        Time.timeScale = 1f;
        Application.Quit();
    }
}