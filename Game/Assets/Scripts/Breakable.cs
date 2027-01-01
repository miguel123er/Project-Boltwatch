using System;
using System.Collections.Generic;
using UnityEngine; using Random = UnityEngine.Random;

/// Every small thing that can break: its whole shape and the pieces it was cut into beforehand (Tools/art/props.py). One pool of loose pieces for the whole city.
public class Props : MonoBehaviour
{
    [Serializable] public class Bit { public Mesh mesh; public Material[] mats; public Vector3 at; }
    [Serializable] public class Kind { public string name, stuff; public float radius, tall; public Bit whole; public Bit[] bits; }
    public Kind[] kinds; static Props me;
    public static Kind Of(string n) { if (me) foreach (var k in me.kinds) if (k.name == n) return k; return null; }

    /// A piece on its way, or lying where it came to rest.
    class Loose { public GameObject g; public MeshFilter f; public MeshRenderer r; public Vector3 v, spin, flat; public float size, life; public bool on, rang; public string stuff; public Action<Vector3> lands; public Transform to; public Action home; public float wait; }
    readonly Loose[] pool = new Loose[320]; int next; readonly List<Loose> going = new List<Loose>(); readonly Renderer[] stains = new Renderer[28]; int stain; MaterialPropertyBlock tint; Mesh quad; Material wet;

    void Awake()
    {
        me = this; Breakable.All.Clear(); tint = new MaterialPropertyBlock();
        for (int i = 0; i < pool.Length; i++) { var g = new GameObject("piece"); g.transform.SetParent(transform, false); var p = pool[i] = new Loose { g = g, f = g.AddComponent<MeshFilter>(), r = g.AddComponent<MeshRenderer>() }; p.r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; g.SetActive(false); }
    }
    Loose Take() { for (int i = 0; i < pool.Length; i++) { next = (next + 1) % pool.Length; if (!pool[next].on) break; } var p = pool[next]; if (p.on) going.Remove(p); p.on = true; p.rang = false; p.lands = null; p.to = null; p.home = null; p.life = p.wait = 0; p.g.SetActive(true); going.Add(p); return p; }

    /// Throws one piece. stuff decides how it bounces and sounds.
    static Loose Throw(Bit b, string stuff, Vector3 at, Quaternion turn, float scale, Vector3 v, float spin)
    {
        if (!me) return null; var p = me.Take(); p.f.sharedMesh = b.mesh; p.r.sharedMaterials = b.mats; p.g.transform.SetPositionAndRotation(at, turn); p.g.transform.localScale = Vector3.one * scale; p.stuff = stuff; p.v = v; p.spin = Random.onUnitSphere * spin;
        var e = b.mesh.bounds.extents * scale; p.size = Mathf.Max(.012f, Mathf.Min(e.x, e.y, e.z)); p.flat = e.x <= e.y && e.x <= e.z ? Vector3.right : e.y <= e.z ? Vector3.up : Vector3.forward; return p;
    }
    /// The pieces of one thing fly apart, away from whatever hit it.
    public static void Scatter(Kind k, Transform t, Vector3 from, float force)
    {
        var mid = t.position + Vector3.up * k.tall * .5f * t.localScale.y; var away = mid - from; away.y = 0; away = away.sqrMagnitude > .01f ? away.normalized : Random.onUnitSphere;
        float f = force * (k.stuff == "wood" ? .8f : k.stuff == "fruit" ? .75f : 1);
        foreach (var b in k.bits) { var at = t.TransformPoint(b.at); var v = away * Random.Range(.5f, 1.25f) * f + (at - mid).normalized * Random.Range(.5f, 1.6f) * (k.stuff == "glass" ? 1.3f : .9f) + Vector3.up * Random.Range(.5f, 2.1f); Throw(b, k.stuff, at, t.rotation, t.localScale.x, v, k.stuff == "wood" ? 5 : 14); }
    }
    /// A tin is knocked flying in one dented piece.
    public static void Knock(Kind k, Transform t, Vector3 from, float force) { var d = t.position - from; d.y = 0; d = d.sqrMagnitude > .01f ? d.normalized : Vector3.forward; Throw(k.bits[0], k.stuff, t.position + Vector3.up * .05f, t.rotation, t.localScale.x, d * force * 1.7f + Vector3.up * Random.Range(1.6f, 2.8f) + Random.insideUnitSphere * .6f, 16); }
    /// Falls as it is when what it stood on is gone, and breaks where it lands.
    public static void Drop(Kind k, Transform t, Action<Vector3> lands) { var p = Throw(k.whole, k.stuff, t.position, t.rotation, t.localScale.x, Random.insideUnitSphere * .5f, 3); if (p != null) { p.size = .02f; p.lands = lands; } }
    /// Bolts that spring out of a robot and then run to whoever broke it.
    public static void Bolts(Vector3 at, int n, Transform to, Action<int> home)
    {
        var k = Of("bolt"); if (k == null || !me || n <= 0) { home?.Invoke(n); return; } int shown = Mathf.Clamp(Mathf.RoundToInt(Mathf.Sqrt(n) * 1.9f), 3, 34), left = n;
        for (int i = 0; i < shown; i++) { int worth = i == shown - 1 ? left : n / shown; left -= worth; var v = Random.insideUnitSphere * 2.2f; v.y = Random.Range(2.4f, 4.6f); var p = Throw(k.whole, "bolt", at + Random.insideUnitSphere * .2f, Random.rotation, Random.Range(.8f, 1.15f), v, 14); p.to = to; p.wait = .55f + i * .035f; int w = worth; if (to) p.home = () => home?.Invoke(w); }
    }

    /// Juice, or oil: a flat splash on the ground below.
    public static void Stain(Vector3 at, Color c, float size)
    {
        if (!me || !Physics.Raycast(at + Vector3.up * .3f, Vector3.down, out var hit, 3, 1 << 6)) return; if (!me.wet)
        {
            const int n = 32; var t = new Texture2D(n, n, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { var v = new Vector2(x - 15.5f, y - 15.5f); float a = Mathf.Atan2(v.y, v.x), r = v.magnitude / 16, e = .52f + .16f * Mathf.Sin(a * 3 + 1) + .14f * Mathf.Sin(a * 7 + 2.4f) + .10f * Mathf.Sin(a * 13); bool drop = Mathf.PerlinNoise(x * .55f + 7, y * .55f + 3) > .74f && r < .95f; t.SetPixel(x, y, new Color(1, 1, 1, r < e ? .8f : drop ? .6f : 0)); } t.Apply();
            me.wet = new Material(FX.Soft); me.wet.SetTexture("_MainTex", t); me.quad = new Mesh { vertices = new[] { new Vector3(-.5f, 0, -.5f), new Vector3(.5f, 0, -.5f), new Vector3(.5f, 0, .5f), new Vector3(-.5f, 0, .5f) }, uv = new[] { Vector2.zero, Vector2.right, Vector2.one, Vector2.up }, normals = new[] { Vector3.up, Vector3.up, Vector3.up, Vector3.up }, colors = new[] { Color.white, Color.white, Color.white, Color.white }, triangles = new[] { 0, 2, 1, 0, 3, 2 } };
        }
        me.stain = (me.stain + 1) % me.stains.Length; var q = me.stains[me.stain]; if (!q) { var g = new GameObject("stain"); g.transform.SetParent(me.transform, false); g.AddComponent<MeshFilter>().sharedMesh = me.quad; q = me.stains[me.stain] = g.AddComponent<MeshRenderer>(); q.sharedMaterial = me.wet; q.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; }
        q.transform.SetPositionAndRotation(hit.point + hit.normal * (.012f + .0006f * me.stain), Quaternion.FromToRotation(Vector3.up, hit.normal) * Quaternion.Euler(0, Random.value * 360, 0)); q.transform.localScale = Vector3.one * size; me.tint.SetColor("_Color", c); q.SetPropertyBlock(me.tint);
    }

    static (float bounce, float drag, string sound, float vol, float pitch) Way(string stuff) => stuff == "glass" ? (.32f, .55f, "tick_glass", .28f, 1) : stuff == "clay" ? (.25f, .5f, "tick_clay", .30f, 1) : stuff == "tin" ? (.42f, .7f, "tick_tin", .55f, 1) : stuff == "wood" ? (.28f, .6f, "tick_wood", .38f, 1) : stuff == "bolt" ? (.45f, .7f, "tick_bolt", .22f, 1) : (.16f, .4f, "", 0, 1);

    void Update()
    {
        float dt = Mathf.Min(Time.deltaTime, .04f); if (dt <= 0) return;
        for (int i = going.Count - 1; i >= 0; i--)
        {
            var p = going[i]; var t = p.g.transform; p.life += dt;
            if (p.to && p.life > p.wait)
            {
                // Found money: faster and faster towards the hero's belt
                var goal = p.to.position + Vector3.up * .95f; var d = goal - t.position; float k = 5 + 26 * (p.life - p.wait); if (d.magnitude < .25f + k * dt || p.life > p.wait + 1.6f) { var h = p.home; Rest(p, i, true); h?.Invoke(); continue; }
                t.position += d.normalized * k * dt; t.Rotate(p.spin * 60 * dt); continue;
            }
            p.v.y -= 11.5f * dt; var step = p.v * dt; float m = step.magnitude;
            if (m > 1e-5f && Physics.SphereCast(t.position, p.size * .6f, step / m, out var hit, m + p.size * .4f, 1 << 6, QueryTriggerInteraction.Ignore))
            {
                if (p.lands != null) { var l = p.lands; Rest(p, i, true); l(hit.point); continue; }
                var way = Way(p.stuff); float hard = Mathf.Abs(Vector3.Dot(p.v, hit.normal)); if (hard > 1.1f && way.sound != "" && (!p.rang || p.stuff == "tin") && Random.value < (p.stuff == "glass" ? .45f : .8f)) Sound.At(way.sound, hit.point, way.vol * Mathf.Clamp01(hard / 4), Random.Range(.85f, 1.25f)); p.rang = true;
                var n = hit.normal; var along = Vector3.ProjectOnPlane(p.v, n) * way.drag; p.v = along + n * hard * way.bounce; p.spin *= .6f; t.position = hit.point + n * (p.size * .9f + .004f);
                if (n.y > .6f && p.v.magnitude < .55f && !p.to) { var side = t.TransformDirection(p.flat); if (Vector3.Dot(side, n) < 0) side = -side; t.rotation = Quaternion.FromToRotation(side, n) * t.rotation; t.position = hit.point + n * (p.size + .003f); Rest(p, i, false); } continue;
            }
            t.position += step; t.Rotate(p.spin * 60 * dt); if (p.life > 7) Rest(p, i, true);
        }
    }
    void Rest(Loose p, int i, bool gone) { going.RemoveAt(i); p.on = false; p.to = null; p.home = null; p.lands = null; if (gone) p.g.SetActive(false); }
}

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
    static Color Juice(string n) => n == "melon" ? new Color(.62f, .18f, .13f) : n == "papaya" ? new Color(.70f, .32f, .14f) : n == "coconut" || n == "banana" ? new Color(.74f, .70f, .55f) : new Color(.76f, .50f, .18f);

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
