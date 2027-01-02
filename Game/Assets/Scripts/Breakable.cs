using System;
using System.Collections.Generic;
using UnityEngine; using Random = UnityEngine.Random;

/// One thing standing about that breaks: glass shatters, clay cracks, tins are dented and fly, fruit bursts, crates come apart and drop what stood on them.
public class Breakable : MonoBehaviour
{
    public string kind; public Collider body; Props.Kind k; public bool Broken { get; private set; }
    public static readonly List<Breakable> All = new List<Breakable>(); public static int Count;
    public string Stuff => k.stuff; public float Radius => k.radius * transform.localScale.x; public float Tall => k.tall * transform.localScale.x; public Vector3 Foot => transform.position;

    void Start() { k = Props.Of(kind); if (k == null) { Debug.LogWarning("No prop " + kind); Destroy(this); return; } All.Add(this); }
    void OnDestroy() => All.Remove(this);

    public void Break(Vector3 from, float force = 2.2f)
    {
        if (Broken || !isActiveAndEnabled) return; Broken = true; Count++; var mid = Foot + Vector3.up * Tall * .5f; if (body) body.enabled = false;
        switch (k.stuff)
        {
            case "glass": Sound.At("glass" + Random.Range(0, 3), mid, Mathf.Lerp(.45f, .75f, Tall * 3), Random.Range(.92f, 1.12f) * Mathf.Lerp(1.25f, .95f, Tall * 3)); FX.Bits(mid, k.name == "bottle" ? new Color(.45f, .62f, .46f) : k.name == "amber" ? new Color(.70f, .50f, .28f) : new Color(.68f, .80f, .76f), 12, 2.6f, .022f); if (k.name == "jar") { FX.Bits(mid, new Color(.55f, .25f, .12f), 9, 1.6f, .045f); Props.Stain(mid, new Color(.12f, .045f, .02f, .8f), .55f); } else if (k.name == "bottle" || k.name == "amber") Props.Stain(mid, new Color(.045f, .04f, .028f, .6f), .45f); break;
            case "clay": Sound.At("clay" + Random.Range(0, 2), mid, .6f, Random.Range(.9f, 1.1f) * Mathf.Lerp(1.5f, .9f, Tall * 3)); FX.Puff(mid, FX.Dust, 4, .6f); FX.Bits(mid, k.name == "pot" ? new Color(.24f, .17f, .12f) : new Color(.70f, .68f, .60f), k.name == "pot" ? 16 : 6, 1.8f, .035f); break;
            case "tin": Sound.At("tin" + Random.Range(0, 2), mid, .65f, Random.Range(.9f, 1.15f)); FX.Sparks(mid, 4); break;
            case "fruit": var c = Juice(k.name); Sound.At("splat" + Random.Range(0, 2), mid, .65f, Random.Range(.9f, 1.15f) * Mathf.Lerp(1.3f, .85f, Tall * 4)); FX.Bits(mid, c, 10 + (int)(Tall * 40), 2.4f, .05f); Props.Stain(mid, new Color(c.r * .26f, c.g * .26f, c.b * .26f, .8f), .35f + Tall * 1.7f); break;
            case "wood": Sound.At("crate" + Random.Range(0, 2), mid, .8f, Random.Range(.92f, 1.08f)); FX.Puff(mid, FX.Dust, 9, 1.3f); FX.Bits(mid, new Color(.38f, .29f, .20f), 14, 2.6f, .04f); break;
        }
        if (k.stuff == "tin") Props.Knock(k, transform, from, force); else Props.Scatter(k, transform, from, force);
        foreach (var r in GetComponentsInChildren<Renderer>()) r.enabled = false;
        // Whatever stood on it comes down
        if (k.stuff == "wood") foreach (var o in All) if (o != this && !o.Broken && o.Foot.y > Foot.y + Tall * .6f - .1f && o.Foot.y < Foot.y + Tall + .25f) { var d = o.Foot - Foot; d.y = 0; if (d.magnitude < Radius + o.Radius * .4f) o.Fall(); }
    }
    void Fall()
    {
        float top = Foot.y + Tall; foreach (var o in All) if (o != this && !o.Broken && Mathf.Abs(o.Foot.y - top) < .12f) { var d = o.Foot - Foot; d.y = 0; if (d.magnitude < Radius) o.Fall(); }
        if (Broken) return; if (body) body.enabled = false; foreach (var r in GetComponentsInChildren<Renderer>()) r.enabled = false; Props.Drop(k, transform, at => { transform.position = at; Break(at + Random.insideUnitSphere * .2f, .7f); });
    }
    static Color Juice(string n) => n == "melon" ? new Color(.34f, .13f, .09f) : n == "papaya" ? new Color(.38f, .20f, .10f) : n == "coconut" || n == "banana" ? new Color(.42f, .37f, .26f) : new Color(.42f, .28f, .12f);

    /// Everything a line sweeps through between two moments.
    public static int Sweep(Vector3 a0, Vector3 b0, Vector3 a1, Vector3 b1, float r, Vector3 from, float force, System.Predicate<Breakable> only = null)
    {
        int n = 0; var mid = (a1 + b1) / 2; for (int i = All.Count - 1; i >= 0; i--)
        {
            var o = All[i]; if (o.Broken || !o.isActiveAndEnabled || (o.Foot - mid).sqrMagnitude > 9 || only != null && !only(o)) continue; float w = Mathf.Min(o.Radius, o.Tall * .5f); var lo = o.Foot + Vector3.up * w; var hi = o.Foot + Vector3.up * Mathf.Max(w, o.Tall - w);
            for (int s = 0; s <= 4; s++) if (Actor.SegmentDistance(Vector3.Lerp(a0, a1, s / 4f), Vector3.Lerp(b0, b1, s / 4f), lo, hi, out _) < o.Radius + r) { o.Break(from, force); n++; break; }
        }
        return n;
    }
    /// Everything within a ball.
    public static int Burst(Vector3 at, float r, float force = 2, System.Predicate<Breakable> only = null) => Sweep(at, at, at, at, r, at - Vector3.up * .2f, force, only);
    /// Whatever stands on the ground where a ring runs over it.
    public static void Ring(Vector3 at, float r0, float r1)
    {
        for (int i = All.Count - 1; i >= 0; i--) { var o = All[i]; if (o.Broken || !o.isActiveAndEnabled || Mathf.Abs(o.Foot.y - at.y) > .6f) continue; var d = o.Foot - at; d.y = 0; float m = d.magnitude; if (m + o.Radius >= r0 && m - o.Radius <= r1) o.Break(at, 3.2f); }
    }
}
