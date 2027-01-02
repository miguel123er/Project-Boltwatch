using UnityEngine;

/// Something the hero can use: a note, a bolted hatch, the bolt of a gate that opens from one side only (latch), a city bolt, a radio, a punch clock or the brake of the parade float.
public class Spot : MonoBehaviour
{
    public string kind, title; [TextArea] public string text; public GameObject thing; public float reach = 1.7f; [HideInInspector] public AudioSource voice; [HideInInspector] public bool done, read;
    float blink, glow; Renderer paper, halo; MaterialPropertyBlock a, b; static Material soft; static readonly Color Warm = new Color(1, .80f, .46f);
    void Update()
    {
        if (kind == "note") { if (thing) Shine(Time.deltaTime); return; }
        // A city bolt catches the light now and then, so a careful eye finds it. So does the one on the float
        if (kind != "bolt" && kind != "float" || done || !thing || (blink -= Time.deltaTime) > 0) return; blink = Random.Range(1.6f, 2.6f); FX.Glint(thing.GetComponent<Renderer>().bounds.center + (kind == "float" ? transform.forward * -.1f : Vector3.up * .12f));
    }

    /// Small stars rise from a note nobody has read yet, and the paper itself only just glows. It warms up while the player looks its way from not too far off, unless a wall is between them. Once read it only just does.
    void Shine(float dt)
    {
        if (!paper) { paper = thing.GetComponent<Renderer>(); a = new MaterialPropertyBlock(); b = new MaterialPropertyBlock(); halo = Halo(paper.bounds.center); }
        var at = paper.bounds.center; var to = at - Rig.Eye; float d = to.magnitude, want = 0;
        if (d < 13) { want = Mathf.InverseLerp(38, 14, Vector3.Angle(Rig.Ahead, to)) * Mathf.InverseLerp(13, 8.5f, d); if (want > 0 && Physics.Linecast(Rig.Eye, at - to / d * .25f + Vector3.up * .06f, 1 << 6)) want = 0; }
        glow = Mathf.Lerp(glow, want * (read ? .35f : 1), 1 - Mathf.Exp(-5 * dt)); bool on = glow > .01f; halo.enabled = on && thing.activeInHierarchy; float k = glow * (.85f + .15f * Mathf.Sin(Time.time * 2.4f));
        if (!read && on && (blink -= dt) < 0) { blink = Random.Range(.07f, .19f); var e = paper.bounds.extents; FX.Twinkle(at + new Vector3(Random.Range(-1f, 1) * (e.x + .05f), Random.Range(.3f, 1) * (e.y + .06f), Random.Range(-1f, 1) * (e.z + .05f)), Random.Range(.05f, .095f) + .006f * d); } a.SetColor("_Emission", Warm * (.20f * k)); paper.SetPropertyBlock(a); if (!on) return; b.SetColor("_Color", new Color(Warm.r, Warm.g, Warm.b, .15f * k)); halo.SetPropertyBlock(b); halo.transform.SetPositionAndRotation(at - to / d * .12f, Quaternion.LookRotation(to));
    }
    /// A soft round light in a few flat steps, like everything else painted here.
    Renderer Halo(Vector3 at)
    {
        if (!soft)
        {
            const int n = 32; var t = new Texture2D(n, n, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float r = new Vector2(x - 15.5f, y - 15.5f).magnitude / 16, v = Mathf.Clamp01(1 - r); v *= v; v = Mathf.Floor(v * 9 + ((x + y) % 2) * .5f) / 9; t.SetPixel(x, y, new Color(1, 1, 1, v)); } t.Apply();
            soft = new Material(FX.Soft); soft.SetTexture("_MainTex", t); soft.SetFloat("_Dst", 1);
        }
        var g = GameObject.CreatePrimitive(PrimitiveType.Quad); Destroy(g.GetComponent<Collider>()); g.name = "halo"; g.transform.SetParent(transform, true); g.transform.position = at; g.transform.localScale = Vector3.one * 1.1f; var q = g.GetComponent<Renderer>(); q.sharedMaterial = soft; q.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; q.receiveShadows = false; return q;
    }

    public bool Near(Vector3 p, Vector3 look, out float d)
    {
        var v = transform.position - p;
        // The place to stand lies a step in front of a clock, but it can be used all the way up to the clock itself, whichever way the camera looks from there
        if (kind == "clock") { var f = transform.forward; float along = Mathf.Clamp(Vector3.Dot(p - transform.position, f), 0, 1.15f); var q = transform.position + f * along - p; q.y = 0; d = q.magnitude; if (d > reach || Mathf.Abs(v.y) > 2) return false; var to = transform.position + f * 1.5f - p; to.y = 0; bool close = d < .9f; d += Vector3.Angle(look, to) / 180; return close || Vector3.Angle(look, to) < 110; }
        // Anywhere along the back of the float
        if (kind == "stuck") v += transform.right * Mathf.Clamp(Vector3.Dot(-v, transform.right), -3, 3);
        float up = v.y; v.y = 0; d = v.magnitude; if (done || d > reach || Mathf.Abs(up) > 2) return false; bool by = d < .9f; d += Vector3.Angle(look, v) / 180; return by || Vector3.Angle(look, v) < 100;
    }
}
