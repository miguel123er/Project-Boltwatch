using System.Collections.Generic;
using UnityEngine;

/// A mail canister in flight. Roll through it, block it, or send it back with a perfect block or a well-timed swing. It hits whoever is in its way first, robots too.
public class Canister : MonoBehaviour
{
    public const float Speed = 15, Drop = 3;
    public static readonly List<Canister> All = new List<Canister>();
    Courier from; Hero hero; float harm; Vector3 v; bool back, passed, spent; float life; TrailRenderer trail;
    public bool Coming => !back && !passed && !spent;
    /// Seconds until it reaches the hero.
    public float Left => Vector3.Distance(transform.position, hero.Pos + Vector3.up) / Speed;

    public static void Shoot(GameObject model, Courier from, Hero hero, Vector3 at, Vector3 v, float harm)
    {
        var g = Instantiate(model, at, Quaternion.LookRotation(v)); g.SetActive(true); g.transform.localScale *= 1.4f; var c = g.AddComponent<Canister>(); c.from = from; c.hero = hero; c.v = v; c.harm = harm; All.Add(c);
        var t = c.trail = g.AddComponent<TrailRenderer>(); t.time = .22f; t.minVertexDistance = .1f; t.widthCurve = AnimationCurve.Linear(0, .12f, 1, 0); t.sharedMaterial = FX.Soft; t.startColor = new Color(.80f, .90f, .84f, .45f); t.endColor = new Color(.7f, .8f, .76f, 0);
    }
    public static void Clear() { foreach (var c in All) if (c) Destroy(c.gameObject); All.Clear(); }
    void OnDestroy() => All.Remove(this);

    void Update()
    {
        float dt = Time.deltaTime; if (dt <= 0) return; life += dt; if (life > (spent ? 6 : 4)) { Destroy(gameObject); return; }
        v.y -= (spent ? 14 : Drop) * dt; Vector3 a = transform.position, b = a + v * dt; if (!spent) Breakable.Sweep(a, a, b, b, .12f, a - v.normalized, 3);
        if (Physics.SphereCast(a, .06f, v.normalized, out var hit, v.magnitude * dt, 1 << 6, QueryTriggerInteraction.Ignore))
        {
            if (spent && v.magnitude < 1.4f) { enabled = false; Destroy(gameObject, 4); return; }
            if (!spent && hit.collider.TryGetComponent<Breakable>(out var thing)) thing.Break(a, 3); transform.position = hit.point + hit.normal * .07f; v = Vector3.Reflect(v, hit.normal) * (spent ? .42f : .28f); if (!spent) { Sound.At("clank", hit.point, .7f, 1.5f); FX.Chips(hit.point, 6); FX.Puff(hit.point, FX.Dust, 6, 1); Spend(); } else Sound.At("clank", hit.point, Mathf.Clamp01(v.magnitude * .08f), 1.9f); return;
        }
        transform.position = b; if (spent) { transform.Rotate(new Vector3(310, 90, 40) * dt, Space.Self); return; } transform.rotation = Quaternion.LookRotation(v) * Quaternion.Euler(0, 0, life * 540);
        if (back && from && from.Touch(a, b, .18f, out var own, out _)) { from.Returned(own); v = -v * .2f + Vector3.up * 2.5f; Spend(); return; }
        for (int i = Foe.All.Count - 1; i >= 0; i--) { var f = Foe.All[i]; if (f == from || !(f is Small s) || s.Ending || (f.Pos - b).sqrMagnitude > 16 || !s.Touch(a, b, .17f, out var at, out _)) continue; s.Mailed(at, v, back); v = -v * .2f + Vector3.up * 2.5f; Spend(); return; }
        if (passed || back) return; Vector3 h0 = hero.Pos + Vector3.up * .25f, h1 = hero.Pos + Vector3.up * 1.5f;
        if (hero.Swinging && Actor.SegmentDistance(a, b, hero.Along("weapon", .1f), hero.Along("weapon", .9f), out _) < .42f) { hero.Batted(transform.position); Turn(); return; }
        if (Actor.SegmentDistance(a, b, h0, h1, out _) > .34f) return;
        var r = hero.TakeHit(harm, a - v.normalized, harm * 1.2f, true, false);
        if (r == Hero.Result.Dodged || r == Hero.Result.Missed) { passed = true; return; }
        if (r == Hero.Result.Parried) { Turn(); return; }
        if (from) from.Happened?.Invoke(r.ToString().ToLowerInvariant() + " canister"); if (hero.Dead && from) from.Felled(); v = -v * .18f + Vector3.up * 2.4f + Random.insideUnitSphere; Spend();
    }
    void Spend() { spent = true; life = 0; if (trail) trail.emitting = false; }
    /// Back where it came from.
    void Turn() { back = true; life = 0; var aim = from && !from.Ending ? from.Bone("chest").position + Vector3.up * .3f - transform.position : hero.transform.forward * 8; v = aim.normalized * Speed * 1.35f; v.y += Drop * aim.magnitude / (Speed * 1.35f) * .5f; }
}
