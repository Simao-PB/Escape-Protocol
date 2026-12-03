using UnityEngine;
using UnityEngine.SceneManagement;

public class StartMenuController : MonoBehaviour
{
    public void StartGame()
    {
        SceneManager.LoadScene("Mapa Completo");
    }

    public void QuitGame()
    {
        Application.Quit();
    }
}