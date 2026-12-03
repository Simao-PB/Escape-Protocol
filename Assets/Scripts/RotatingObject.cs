using UnityEngine;

public class RotatingObject : MonoBehaviour
{
    public Vector3 speed = new Vector3(0, 50, 0);

    private void Update()
    {
        transform.Rotate(speed * Time.deltaTime);
    }
}
