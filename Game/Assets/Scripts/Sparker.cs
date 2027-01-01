using UnityEngine;

/// A torn cable that still has power: short bursts of sparks, a flicker of light and a quiet crackle.
public class Sparker : MonoBehaviour
{
    public Light glow; public float rest = 3; float wait, burst, flick; int left;
    void Start() => wait = Random.Range(.3f, rest);
    void Update()
    {
        float dt = Time.deltaTime; wait -= dt; flick = Mathf.Max(0, flick - dt * 9); if (glow) { glow.intensity = flick * 3.2f; glow.enabled = flick > .01f; }
        if (wait > 0) return; if ((transform.position - Rig.Eye).sqrMagnitude > 32 * 32) { wait = 1; return; } if (left <= 0) { left = Random.Range(2, 6); Sound.At("zap", transform.position, .38f, Random.Range(.85f, 1.25f)); }
        FX.Arc(transform.position, Random.Range(5, 15)); flick = Random.Range(.5f, 1); wait = --left > 0 ? Random.Range(.03f, .16f) : Random.Range(rest * .4f, rest * 1.6f);
    }
}
