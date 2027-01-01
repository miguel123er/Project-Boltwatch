using System.Collections.Generic;
using UnityEngine; using Random = UnityEngine.Random;

/// Everything that makes the jolt look like the wrench has let go of a whole coil: jagged arcs that jump about, a ring running over the ground, a flash, and sparks that go on crawling over whoever was hit.
public class Arcs : MonoBehaviour
{
    class Line { public LineRenderer r; public Vector3 a, b; public System.Func<Vector3> from, to; public float life, full, wide, jag, next, lift; public Color c; }
    static Arcs me; readonly List<Line> live = new List<Line>(); readonly Stack<LineRenderer> spare = new Stack<LineRenderer>(); Material hot; Light flash; float power, span; readonly Vector3[] pts = new Vector3[14];
    class Wave { public LineRenderer r; public Vector3 at; public float t, time, reach, wide; public Color c; } readonly List<Wave> waves = new List<Wave>();
    static readonly Color White = new Color(.90f, 1, .98f), Teal = new Color(.45f, .92f, .86f);

    static Arcs Me
    {
        get
        {
            if (me) return me; me = new GameObject("arcs").AddComponent<Arcs>(); me.hot = new Material(FX.Band); me.hot.SetFloat("_Dst", 1); me.hot.SetColor("_Color", new Color(1.9f, 2.2f, 2.15f, 1));
            me.flash = new GameObject("flash").AddComponent<Light>(); me.flash.transform.SetParent(me.transform, false); me.flash.type = LightType.Point; me.flash.color = new Color(.62f, .96f, .92f); me.flash.shadows = LightShadows.None; me.flash.enabled = false; return me;
        }
    }
    LineRenderer New()
    {
        if (spare.Count > 0) { var s = spare.Pop(); s.enabled = true; s.loop = false; return s; }
        var r = new GameObject("arc").AddComponent<LineRenderer>(); r.transform.SetParent(transform, false); r.useWorldSpace = true; r.sharedMaterial = hot; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; r.numCornerVertices = 0; r.textureMode = LineTextureMode.Stretch; return r;
    }

    /// One jagged arc between two places. Places given as functions are followed.
    public static void Jump(System.Func<Vector3> from, System.Func<Vector3> to, float life, float wide, float jag, float lift = 0) { var l = new Line { r = Me.New(), from = from, to = to, life = life, full = life, wide = wide, jag = jag, lift = lift, c = Random.value < .6f ? White : Teal }; me.live.Add(l); me.Draw(l); }
    public static void Jump(Vector3 a, Vector3 b, float life, float wide, float jag, float lift = 0) => Jump(() => a, () => b, life, wide, jag, lift);

    void Draw(Line l)
    {
        l.a = l.from(); l.b = l.to(); var d = l.b - l.a; float m = d.magnitude; int n = Mathf.Clamp(Mathf.CeilToInt(m / .16f) + 1, 4, pts.Length); var side = Vector3.Cross(d, Vector3.up); side = side.sqrMagnitude < 1e-5f ? Vector3.right : side.normalized; var up = Vector3.Cross(side, d).normalized; float off = 0, off2 = 0;
        for (int i = 0; i < n; i++) { float k = i / (n - 1f), fade = Mathf.Min(1, Mathf.Min(k, 1 - k) * 4); off = off * .45f + Random.Range(-1f, 1) * l.jag; off2 = off2 * .45f + Random.Range(-1f, 1) * l.jag; pts[i] = l.a + d * k + (side * off + up * off2) * fade + Vector3.up * l.lift * Mathf.Sin(k * Mathf.PI); }
        l.r.positionCount = n; l.r.SetPositions(pts); l.next = .035f;
    }

    /// A bright ring that runs out over the ground and dies at its edge.
    public static void Ring(Vector3 at, float reach, float time, float wide, Color c) { var r = Me.New(); r.transform.rotation = Quaternion.Euler(90, 0, 0); r.alignment = LineAlignment.TransformZ; r.loop = true; r.positionCount = 48; me.waves.Add(new Wave { r = r, at = at + Vector3.up * .06f, reach = reach, time = time, wide = wide, c = c }); }
    /// Lights up everything around for a moment.
    public static void Flash(Vector3 at, float strength, float range, float time) { var f = Me.flash; f.transform.position = at; f.range = range; me.power = strength; me.span = time; f.intensity = strength; f.enabled = true; }
    /// Goes on crawling over a robot for a while.
    public static void Cling(Foe f, float time) { var g = new GameObject("cling").AddComponent<Clinging>(); g.transform.SetParent(Me.transform, false); g.on = f; g.left = time; }

    void LateUpdate()
    {
        float dt = Time.deltaTime; if (dt <= 0) return;
        if (flash.enabled) { flash.intensity = Mathf.Max(0, flash.intensity - power * dt / Mathf.Max(.02f, span)); if (flash.intensity <= 0) flash.enabled = false; }
        for (int i = live.Count - 1; i >= 0; i--) { var l = live[i]; l.life -= dt; if (l.life <= 0) { l.r.enabled = false; spare.Push(l.r); live.RemoveAt(i); continue; } if ((l.next -= dt) <= 0) Draw(l); float k = l.life / l.full; l.r.widthMultiplier = l.wide * (.35f + .65f * k) * Random.Range(.7f, 1.2f); var c = l.c; c.a = Mathf.Min(1, k * 2.2f); l.r.startColor = l.r.endColor = c; }
        for (int i = waves.Count - 1; i >= 0; i--)
        {
            var w = waves[i]; w.t += dt / w.time; if (w.t >= 1) { w.r.enabled = false; w.r.alignment = LineAlignment.View; spare.Push(w.r); waves.RemoveAt(i); continue; }
            float e = 1 - (1 - w.t) * (1 - w.t), r = .3f + (w.reach - .3f) * e; w.r.widthMultiplier = w.wide * (1 - .7f * w.t); var c = w.c; c.a *= 1 - w.t * w.t; w.r.startColor = w.r.endColor = c; for (int j = 0; j < 48; j++) { float a = j * Mathf.PI * 2 / 48; w.r.SetPosition(j, w.at + new Vector3(Mathf.Cos(a) * r, 0, Mathf.Sin(a) * r)); }
        }
    }

    class Clinging : MonoBehaviour
    {
        public Foe on; public float left; float next; Transform[] bones;
        void Update()
        {
            left -= Time.deltaTime; if (left <= 0 || !on || !on.isActiveAndEnabled) { Destroy(gameObject); return; } if ((next -= Time.deltaTime) > 0) return; next = Random.Range(.03f, .09f);
            bones ??= System.Array.FindAll(on.anim.GetComponentsInChildren<Transform>(), b => b.name == "chest" || b.name == "head" || b.name == "pelvis" || b.name.StartsWith("upperarm") || b.name.StartsWith("forearm") || b.name.StartsWith("thigh")); if (bones.Length < 2) return;
            var p = bones[Random.Range(0, bones.Length)]; var q = bones[Random.Range(0, bones.Length)]; var o = Random.onUnitSphere * .22f; var u = Random.onUnitSphere * .22f; float big = on is Mason ? 1.8f : 1; Jump(() => p.position + o * big, () => q.position + u * big, .09f, .035f, .07f * big); if (Random.value < .3f) FX.Arc(p.position + o, 2);
        }
    }

    /// While the coil builds up: arcs crawl along the wrench and up from the ground, and its light grows.
    public static void Build(Hero h, float k)
    {
        var tip = h.Along("weapon", .82f); var f = Me.flash; f.transform.position = tip; f.range = 2.5f + 4 * k; me.power = .6f + 3.2f * k * k; me.span = .12f; f.intensity = me.power * Random.Range(.7f, 1.1f); f.enabled = true; if (Random.value > .25f + .6f * k) return;
        float s = Random.Range(0, .5f); Jump(() => h.Along("weapon", .15f + s * .6f), () => h.Along("weapon", .9f), .07f, .022f + .03f * k, .05f + .06f * k); if (Random.value < .45f) { var d = Random.insideUnitCircle.normalized * Random.Range(.4f, 1.0f); var g = h.Pos + new Vector3(d.x, .03f, d.y); Jump(() => g, () => h.Along("weapon", .8f), .08f, .020f + .02f * k, .10f); FX.Ripple(g, Vector3.up * .7f); } if (Random.value < .3f) FX.Arc(tip, 2);
    }

    /// The wrench comes down.
    public static void Blast(Hero h, Vector3 at, float reach, List<Foe> hit)
    {
        Ring(at, reach, .26f, .34f, White); Ring(at, reach * 1.06f, .46f, .60f, new Color(Teal.r, Teal.g, Teal.b, .45f)); Flash(at + Vector3.up * .9f, 9, reach * 3, .34f); Props.Stain(at, new Color(.035f, .035f, .030f, .75f), reach * .95f);
        for (int i = 0; i < 11; i++) { var d = Quaternion.Euler(0, i * 32.7f + Random.Range(-9f, 9), 0) * Vector3.forward * reach * Random.Range(.55f, .98f); var end = at + d + Vector3.up * .05f; Jump(at + Vector3.up * .08f, end, Random.Range(.16f, .34f), .060f, .11f, .10f); FX.Arc(end, 3); if (i % 3 == 0) Jump(at + Vector3.up * .1f, at + d * .35f + Vector3.up * Random.Range(1.0f, 1.9f), .20f, .05f, .12f); }
        foreach (var f in hit) { var chest = f.Bone("chest"); for (int i = 0; i < 3; i++) { var o = Random.insideUnitSphere * .25f; Jump(() => at + Vector3.up * .1f, () => chest.position + Vector3.up * .2f + o, .34f - i * .06f, .085f - i * .018f, .15f, .35f); } Cling(f, .85f); }
        FX.Puff(at, FX.Dust, 24, 4.2f); FX.Arc(at + Vector3.up * .1f, 34); FX.Chips(at, 9);
    }
}
