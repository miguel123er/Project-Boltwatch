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
