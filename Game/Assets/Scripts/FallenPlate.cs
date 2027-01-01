using UnityEngine;

/// Tumbles through the air, rings on the stone and settles flat.
public class FallenPlate : MonoBehaviour
{
    Vector3 v; Vector3 spin; int bounces; Quaternion flat; float settle = -1; Quaternion from;
    public void Throw(Vector3 velocity) { v = velocity; spin = new Vector3(260, 90, 150); }
    void Update()
    {
        float dt = Time.deltaTime;
        if (settle >= 0) { settle += dt * 4; transform.rotation = Quaternion.Slerp(from, flat, Mathf.SmoothStep(0, 1, settle)); var q = transform.position; q.y = Mathf.Lerp(q.y, .06f, dt * 14); transform.position = q; if (settle > 2) enabled = false; return; }
        v += Vector3.down * 14 * dt; transform.position += v * dt; transform.Rotate(spin * dt, Space.World);
        if (transform.position.y < .22f && v.y < 0)
        {
            var p = transform.position; p.y = .22f; transform.position = p; Sound.At("plate", p, .9f - bounces * .25f, 1 + bounces * .1f); FX.Puff(p, FX.Dust, 10, 1.2f); v = new Vector3(v.x * .5f, -v.y * .35f, v.z * .5f); spin *= .5f;
            if (++bounces >= 3) { from = transform.rotation; var f = transform.forward; f.y = 0; if (f.sqrMagnitude < .01f) f = Vector3.forward; flat = Quaternion.LookRotation(f, transform.up.y >= 0 ? Vector3.up : Vector3.down); settle = 0; }
        }
    }
}
