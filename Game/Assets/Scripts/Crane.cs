using UnityEngine;

/// The big harbor crane that nobody steers any more: its top swings slowly a little to either side, stops as if it had found something to lift, and swings back.
public class Crane : MonoBehaviour
{
    public Vector3 middle; public float reach = 34, speed = 2.2f; float at, v, rest = 3; int way = 1; Vector3 home; Quaternion turn;
    void Start() { home = transform.position; turn = transform.rotation; }
    void Update()
    {
        float dt = Mathf.Min(Time.deltaTime, .05f); if (rest > 0) { rest -= dt; return; }
        // It gathers speed and loses it slowly: there are forty tons on that ring
        float left = reach * way - at, want = way * Mathf.Min(speed, Mathf.Sqrt(Mathf.Max(0, left * way)) * .9f + .05f); v = Mathf.MoveTowards(v, want, .7f * dt); at += v * dt; if (left * way < .05f) { way = -way; v = 0; rest = Random.Range(5f, 11f); }
        transform.SetPositionAndRotation(home, turn); transform.RotateAround(middle, Vector3.up, at);
    }
}
