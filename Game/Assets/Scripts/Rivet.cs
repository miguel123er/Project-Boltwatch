using UnityEngine;

/// A rivet from the hero's gun: fast, nearly straight, gone at the first thing it meets.
public class Rivet : MonoBehaviour
{
    const float Speed = 36, Life = .75f; Hero hero; Vector3 v, start; float life; TrailRenderer trail; bool spent;
    public static void Shoot(Hero hero, Vector3 at, Vector3 way)
    {
        var g = new GameObject("rivet"); g.transform.position = at; var r = g.AddComponent<Rivet>(); r.hero = hero; r.start = at; r.v = way.normalized * Speed;
        var t = r.trail = g.AddComponent<TrailRenderer>(); t.time = .09f; t.minVertexDistance = .05f; t.widthCurve = AnimationCurve.Linear(0, .07f, 1, 0); t.sharedMaterial = FX.Soft; t.startColor = new Color(1, .84f, .55f, .95f); t.endColor = new Color(.9f, .5f, .2f, 0);
    }
    void Update()
    {
        float dt = Time.deltaTime; if (dt <= 0) return; if (spent || (life += dt) > Life) { if (!spent) End(); return; } Vector3 a = transform.position, b = a + v * dt; bool wall = Physics.Linecast(a, b, out var hit, 1 << 6, QueryTriggerInteraction.Ignore); if (wall) b = hit.point;
        Foe best = null; Vector3 at = b; string what = ""; float near = 1e9f;
        foreach (var f in Foe.All) { if (f.Ending || (f.Pos - b).sqrMagnitude > 36 || !f.Touch(a, b, .09f, out var on, out var part)) continue; float d = (on - a).sqrMagnitude; if (d < near) { near = d; best = f; at = on; what = part; } }
        if (best)
        {
            float k = (at - start).magnitude > Offs.Near ? Offs.Far : 1, was = best.health; best.Struck(Offs.ShotHarm * k * (best.open ? Gear.Open : 1), Offs.ShotStrain * k, at, false, what); best.open = false; Stats.Landed("riveter", was - best.health); Sound.At("rivet_hit", at, .7f, Random.Range(.94f, 1.06f)); transform.position = at; End(); return;
        }
        Breakable.Sweep(a, a, b, b, .08f, a - v.normalized, 2.6f); transform.position = b; if (!wall) return;
        if (hit.collider.TryGetComponent<Breakable>(out var thing)) thing.Break(a, 2.6f); Sound.At("rivet_hit", b, .45f, Random.Range(1.1f, 1.3f)); FX.Sparks(b, 6); FX.Chips(b, 3); End();
    }
    void End() { spent = true; trail.emitting = false; Destroy(gameObject, .2f); }
}
