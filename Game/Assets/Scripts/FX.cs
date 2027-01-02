using UnityEngine;

/// Small pooled particle effects, all square pixels in the city's muted colours.
public class FX : MonoBehaviour
{
    public static readonly Color Dust = new Color(.66f, .64f, .55f), Foam = new Color(.66f, .80f, .78f);
    public Material soft, pixel; static FX me; Transform floor; ParticleSystem puff, spark, chip, steam, arc;
    public static Material Soft => me.soft; public Material behind; public static Material Behind => me.behind;

    void Awake()
    {
        me = this; puff = Make("puff", soft, .9f, -.02f, 2.2f, true, 3); spark = Make("spark", pixel, .22f, 1.2f, .5f, false, 0); chip = Make("chip", pixel, .8f, 2.2f, 1, false, 0); chip.GetComponent<ParticleSystemRenderer>().maxParticleSize = .014f; puff.GetComponent<ParticleSystemRenderer>().maxParticleSize = .16f; steam = Make("steam", soft, 1.3f, -.12f, 2.6f, true, 2); arc = Make("arc", pixel, .7f, 1.1f, 0, false, .6f);
        var h = arc.colorOverLifetime; h.enabled = true; var heat = new Gradient(); heat.SetKeys(new[] { new GradientColorKey(new Color(1, .97f, .86f), 0), new GradientColorKey(new Color(1, .68f, .26f), .25f), new GradientColorKey(new Color(.62f, .16f, .05f), 1) }, new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(1, 1) }); h.color = heat;
        var hit = arc.collision; hit.enabled = true; hit.type = ParticleSystemCollisionType.Planes; floor = new GameObject("spark floor").transform; floor.SetParent(transform, false); floor.position = Vector3.up * .02f; hit.SetPlane(0, floor); hit.bounce = .35f; hit.dampen = .4f;
        var a = arc.GetComponent<ParticleSystemRenderer>(); a.renderMode = ParticleSystemRenderMode.Stretch; a.velocityScale = .022f; a.lengthScale = 1;
        var r = spark.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Stretch; r.velocityScale = .035f; r.lengthScale = 1;
    }

    ParticleSystem Make(string n, Material m, float life, float gravity, float grow, bool fade, float drag)
    {
        var g = new GameObject(n); g.transform.SetParent(transform, false); var p = g.AddComponent<ParticleSystem>(); p.Stop(); var main = p.main; main.loop = false; main.playOnAwake = false; main.startLifetime = life; main.gravityModifier = gravity; main.simulationSpace = ParticleSystemSimulationSpace.World; main.maxParticles = 600; main.startSpeed = 0;
        var e = p.emission; e.enabled = false; var s = p.shape; s.enabled = false; var size = p.sizeOverLifetime; size.enabled = true; size.size = new ParticleSystem.MinMaxCurve(1, AnimationCurve.EaseInOut(0, 1, 1, fade ? grow : 0));
        if (fade) { var c = p.colorOverLifetime; c.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(.55f, 0), new GradientAlphaKey(.35f, .3f), new GradientAlphaKey(0, 1) }); c.color = gr; }
        if (drag > 0) { var l = p.limitVelocityOverLifetime; l.enabled = true; l.drag = drag; l.limit = 100; }
        var r = g.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = m; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; p.Play(); return p;
    }

    ParticleSystem leaf, mist;
    void Open()
    {
        // a small ragged leaf with a stalk and a dark rib, not a bare square
        string[] cut = { "......##", "...####.", "..####+.", ".###+##.", ".##+###.", "##+###..", ".+###...", "+......." }; var lt = new Texture2D(8, 8, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++) { char k = cut[7 - y][x]; float v = k == '+' ? .55f : .82f + .18f * ((x * 7 + y * 5) % 3) / 2; lt.SetPixel(x, y, new Color(v, v, v, k == '.' ? 0 : 1)); } lt.Apply(); var lm = new Material(soft); lm.SetTexture("_MainTex", lt); lm.SetColor("_Color", Color.white);
        leaf = Make("leaf", lm, 5, .03f, 1, false, 0); leaf.GetComponent<ParticleSystemRenderer>().maxParticleSize = .012f; mist = Make("mist", null, 11, 0, 1.5f, true, 0); mist.GetComponent<ParticleSystemRenderer>().maxParticleSize = 3;
        const int n = 64; var t = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp }; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float v = Mathf.Clamp01(1 - new Vector2(x - 31.5f, y - 31.5f).magnitude / 31); t.SetPixel(x, y, new Color(1, 1, 1, v * v * (3 - 2 * v) * (.55f + .45f * Mathf.PerlinNoise(x * .09f, y * .13f)))); } t.Apply();
        var m = new Material(soft); m.SetTexture("_MainTex", t); m.SetColor("_Color", Color.white); mist.GetComponent<ParticleSystemRenderer>().sharedMaterial = m; var c = mist.colorOverLifetime; var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .3f), new GradientAlphaKey(1, .65f), new GradientAlphaKey(0, 1) }); c.color = g;
    }
    /// Something dry that the wind has got hold of.
    public static void Leaf(Vector3 at, Vector3 v) { if (!me) return; if (!me.leaf) me.Open(); var c = Color.Lerp(new Color(.34f, .25f, .13f), new Color(.22f, .28f, .13f), Random.value) * Random.Range(.5f, 1); c.a = 1; me.leaf.Emit(new ParticleSystem.EmitParams { position = at, velocity = v, startColor = c, startSize = Random.Range(.07f, .13f), startLifetime = Random.Range(2.5f, 5), rotation = Random.Range(0, 360f), angularVelocity = Random.Range(-160f, 160f) }, 1); }
    public static void Mist(Vector3 at, Vector3 v) { if (!me) return; if (!me.mist) me.Open(); var c = RenderSettings.fogColor * 1.25f; c.a = Random.Range(.16f, .30f); Emit(me.mist, at, v, c, Random.Range(4, 8), Random.Range(8, 12)); }
    Material band;
    /// Soft at its edges and even along its length, for a ring on the ground.
    public static Material Band { get { if (me.band) return me.band; var t = new Texture2D(1, 16, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; for (int y = 0; y < 16; y++) t.SetPixel(0, y, new Color(1, 1, 1, Mathf.Pow(Mathf.Sin((y + .5f) / 16 * Mathf.PI), 1.5f))); t.Apply(); me.band = new Material(me.soft); me.band.SetTexture("_MainTex", t); return me.band; } }
    /// Dust thrown up by a wave running over the ground.
    public static void Ripple(Vector3 at, Vector3 v) { if (me) Emit(me.puff, at, v, Dust * Random.Range(.8f, 1.05f), Random.Range(.16f, .34f), Random.Range(.25f, .55f)); }
    ParticleSystem star;
    /// A tiny four-pointed star, for paper that wants to be found.
    public static void Twinkle(Vector3 at, float size)
    {
        if (!me) return; if (!me.star)
        {
            me.star = me.Make("star", me.pixel, 1, -.01f, 1, false, 0); const int n = 9; var t = new Texture2D(n, n, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { int a = Mathf.Abs(x - 4), b = Mathf.Abs(y - 4); t.SetPixel(x, y, new Color(1, 1, 1, a == 0 && b == 0 ? 1 : a == 0 || b == 0 ? 1 - (a + b) * .22f : a == 1 && b == 1 ? .35f : 0)); } t.Apply();
            var m = new Material(me.soft); m.SetTexture("_MainTex", t); m.SetFloat("_Dst", 1); me.star.GetComponent<ParticleSystemRenderer>().sharedMaterial = m; var s = me.star.sizeOverLifetime; s.size = new ParticleSystem.MinMaxCurve(1, new AnimationCurve(new Keyframe(0, 0), new Keyframe(.25f, 1), new Keyframe(.5f, .55f), new Keyframe(.7f, .9f), new Keyframe(1, 0)));
        }
        Emit(me.star, at, Vector3.up * Random.Range(.04f, .14f) + Random.insideUnitSphere * .03f, new Color(1, .86f, .58f, .8f), size, Random.Range(.7f, 1.4f));
    }
    /// Where falling sparks land: the floor the hero stands on.
    public static void Floor(float y) { if (me) me.floor.position = Vector3.up * (y + .02f); }
    static void Emit(ParticleSystem p, Vector3 at, Vector3 v, Color c, float size, float life) { var e = new ParticleSystem.EmitParams { position = at, velocity = v, startColor = c, startSize = size, startLifetime = life, rotation = 0 }; p.Emit(e, 1); }

    public static void Puff(Vector3 at, Color c, int n, float speed) { if (!me) return; for (int i = 0; i < n; i++) { var d = Random.insideUnitCircle; Emit(me.puff, at + new Vector3(d.x, 0, d.y) * .2f, new Vector3(d.x * speed, Random.value * speed * .35f, d.y * speed), c * Random.Range(.85f, 1.05f), Random.Range(.14f, .34f), Random.Range(.5f, 1.1f)); } }
    public static void Sparks(Vector3 at, int n) { if (!me) return; for (int i = 0; i < n; i++) Emit(me.spark, at, Random.onUnitSphere * Random.Range(2, 6.5f) + Vector3.up, new Color(.90f, .98f, .95f), Random.Range(.018f, .04f), Random.Range(.10f, .24f)); }
    ParticleSystem flare; Light pop; float popped;
    /// Where metal meets metal: streaks that fly on along the blow, a few hot flakes that fall, and a star that is gone at once.
    public static void Bite(Vector3 at, Vector3 way, float much)
    {
        if (!me) return; if (!me.flare)
        {
            me.flare = me.Make("flare", me.pixel, 1, 0, 1, false, 0); const int n = 15, c = 7; var t = new Texture2D(n, n, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { int a = Mathf.Abs(x - c), b = Mathf.Abs(y - c), lo = Mathf.Min(a, b), hi = Mathf.Max(a, b); float v = lo == 0 ? 1 - hi * .10f : a == b && a < 4 ? .8f - a * .18f : lo == 1 && hi < 4 ? .75f - hi * .12f : 0; t.SetPixel(x, y, new Color(1, 1, 1, Mathf.Max(0, v))); } t.Apply();
            var m = new Material(me.soft); m.SetTexture("_MainTex", t); m.SetFloat("_Dst", 1); me.flare.GetComponent<ParticleSystemRenderer>().sharedMaterial = m; var l = me.pop = new GameObject("pop").AddComponent<Light>(); l.transform.SetParent(me.transform, false); l.type = LightType.Point; l.color = new Color(1, .84f, .60f); l.shadows = LightShadows.None; l.enabled = false;
        }
        int many = Mathf.RoundToInt(Mathf.Lerp(5, 18, much)); for (int i = 0; i < many; i++) Emit(me.spark, at, (way + Random.insideUnitSphere * .6f + Vector3.up * .15f).normalized * Random.Range(4, 8 + 6 * much), new Color(1, .96f, .84f), Random.Range(.018f, .042f), Random.Range(.10f, .26f));
        many = Mathf.RoundToInt(Mathf.Lerp(2, 9, much)); for (int i = 0; i < many; i++) Emit(me.arc, at, (way + Random.insideUnitSphere * .8f).normalized * Random.Range(1.5f, 3 + 3 * much) + Vector3.up * .9f, Color.white, Random.Range(.010f, .020f), Random.Range(.35f, .9f));
        me.flare.Emit(new ParticleSystem.EmitParams { position = at, startColor = new Color(1, .95f, .80f, .9f), startSize = Mathf.Lerp(.34f, .95f, much), startLifetime = Mathf.Lerp(.07f, .12f, much), rotation = Random.Range(-30f, 30f) }, 1);
        me.pop.transform.position = at - way * .15f + Vector3.up * .1f; me.pop.range = 2.5f + 2.5f * much; me.popped = Mathf.Max(me.popped, 1.0f + 2.6f * much); me.pop.enabled = true;
    }
    void Update() { if (!pop || !pop.enabled) return; popped -= popped * 16 * Time.deltaTime + .2f * Time.deltaTime; pop.intensity = Mathf.Max(0, popped); if (popped < .05f) { popped = 0; pop.enabled = false; } }
    /// Electrical sparks: white-hot, cooling to orange as they fall.
    public static void Arc(Vector3 at, int n) { if (!me) return; var cam = Camera.main; float near = cam ? Mathf.Clamp01((Vector3.Distance(cam.transform.position, at) - .6f) / 4) : 1; for (int i = 0; i < n; i++) Emit(me.arc, at, Random.onUnitSphere * Random.Range(.6f, 3.4f) + Vector3.up * .8f, Color.white * 1.0f, Random.Range(.010f, .020f) * Mathf.Lerp(.35f, 1, near), Random.Range(.35f, 1.0f)); }
    public static void Glint(Vector3 at) { if (!me) return; for (int i = 0; i < 10; i++) Emit(me.spark, at, Random.onUnitSphere * Random.Range(1.5f, 3.5f), new Color(.75f, 1, .92f), .03f, .28f); }
    /// Little square crumbs of whatever has just broken.
    public static void Bits(Vector3 at, Color c, int n, float speed, float size) { if (!me) return; for (int i = 0; i < n; i++) { var d = Random.insideUnitSphere; Emit(me.chip, at + d * .06f, new Vector3(d.x * speed, .8f + Random.value * speed, d.z * speed), c * Random.Range(.55f, 1.0f), size * Random.Range(.6f, 1.3f), Random.Range(.5f, .95f)); } }
    public static void Chips(Vector3 at, int n) { if (!me) return; for (int i = 0; i < n; i++) { var d = Random.insideUnitSphere; Emit(me.chip, at + Vector3.up * .05f, new Vector3(d.x * 3, 1.6f + Random.value * 3, d.z * 3), new Color(.60f, .58f, .49f) * Random.Range(.7f, 1.1f), Random.Range(.03f, .09f), Random.Range(.4f, .8f)); } }
    public static void Steam(Mason m)
    {
        if (!me) return; Sound.At("steam", m.Pos, .6f);
        for (int s = -1; s <= 1; s += 2) for (int i = 0; i < 12; i++) { var b = m.Bone("chest"); Emit(me.steam, b.position + b.up * 1.38f - m.transform.forward * .5f + m.transform.right * .26f * s, b.up * Random.Range(1.5f, 4.5f) + Random.insideUnitSphere * .5f, new Color(.82f, .86f, .84f), Random.Range(.12f, .26f), Random.Range(.6f, 1.4f)); }
    }
    public static void Burst(Vector3 at) { Sparks(at, 26); Chips(at, 8); if (me) for (int i = 0; i < 16; i++) Emit(me.steam, at, Random.onUnitSphere * Random.Range(1, 4), new Color(.82f, .86f, .84f), .22f, 1); }
}
