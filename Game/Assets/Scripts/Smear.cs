using System.Collections.Generic;
using UnityEngine;

/// What the eye keeps of a fast swing: the whole way of the striking part as one curved sheet that breaks up into streaks of pixels. It stands still while a blow bites.
[DefaultExecutionOrder(60)]
public class Smear : MonoBehaviour
{
    struct Cut { public Vector3 a, b; public float age; public bool first; }
    const int Fine = 5; const float Jump = 9;
    public bool emitting; public float bold = 1; public Color tint;
    Actor who; string bone; float from, to, life; bool was; readonly List<Cut> cuts = new List<Cut>(); GameObject sheet; Mesh mesh; MeshRenderer shown; static Material ink;
    readonly List<Vector3> points = new List<Vector3>(); readonly List<Color> colors = new List<Color>(); readonly List<Vector2> uvs = new List<Vector2>(); readonly List<int> tris = new List<int>();

    /// Follows a part of a bone, given in metres along it.
    public static Smear On(Actor who, string bone, float from, float to, float life, Color tint)
    {
        var s = who.gameObject.AddComponent<Smear>(); s.who = who; s.bone = bone; s.life = life; s.tint = tint; s.Reach(from, to);
        s.sheet = new GameObject("smear"); s.mesh = new Mesh { name = "smear" }; s.mesh.MarkDynamic(); s.sheet.AddComponent<MeshFilter>().sharedMesh = s.mesh; var r = s.shown = s.sheet.AddComponent<MeshRenderer>(); r.sharedMaterial = Ink; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; r.enabled = false; return s;
    }
    public void Reach(float a, float b) { from = a; to = b; }
    public void Clear() { cuts.Clear(); was = false; if (shown) shown.enabled = false; }
    void OnDisable() => Clear();
    void OnDestroy() { if (sheet) Destroy(sheet); if (mesh) Destroy(mesh); }

    /// Across: nothing near the hand, a bright edge outside. Along: every row of pixels ends somewhere else, and frays before it does.
    static Material Ink
    {
        get
        {
            if (ink) return ink; const int W = 48, H = 20; var t = new Texture2D(W, H, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; var g = new System.Random(5);
            for (int y = 0; y < H; y++)
            {
                float v = (y + .5f) / H, rise = Mathf.Pow(v, 1.7f) * (y == H - 1 ? 1 : y == H - 2 ? .92f : .34f + .36f * (float)g.NextDouble()), ends = Mathf.Lerp(.35f, .95f, (float)g.NextDouble()) * (.5f + .5f * v);
                for (int x = 0; x < W; x++) { float u = (x + .5f) / W, left = Mathf.Clamp01((ends - u) / .25f); bool there = left >= 1 || g.NextDouble() < left; t.SetPixel(x, y, new Color(1, 1, 1, there ? rise : 0)); }
            }
            t.Apply(); ink = new Material(FX.Soft); ink.SetTexture("_MainTex", t); ink.SetColor("_Color", Color.white); return ink;
        }
    }

    static Vector3 Curve(Vector3 p, Vector3 a, Vector3 b, Vector3 n, float k) => .5f * (2 * a + (b - p) * k + (2 * p - 5 * a + 4 * b - n) * (k * k) + (3 * a - p - 3 * b + n) * (k * k * k));

    void LateUpdate()
    {
        float dt = who.freeze > 0 ? 0 : Time.deltaTime; for (int i = 0; i < cuts.Count; i++) { var c = cuts[i]; c.age += dt; cuts[i] = c; } int old = 0; while (old < cuts.Count && cuts[old].age >= life) old++; if (old > 0) cuts.RemoveRange(0, old);
        if (emitting && Time.deltaTime > 0)
        {
            Vector3 a = who.Along(bone, from), b = who.Along(bone, to); bool first = !was || cuts.Count == 0; if (!first && (b - cuts[cuts.Count - 1].b).sqrMagnitude > Jump) { cuts.Clear(); first = true; }
            if (first || (b - cuts[cuts.Count - 1].b).sqrMagnitude > 1e-5f) cuts.Add(new Cut { a = a, b = b, first = first });
        }
        was = emitting; points.Clear(); colors.Clear(); uvs.Clear(); tris.Clear();
        for (int i = 0; i + 1 < cuts.Count; i++)
        {
            Cut c = cuts[i], d = cuts[i + 1]; if (d.first) continue; Cut p = i > 0 && !c.first ? cuts[i - 1] : c, n = i + 2 < cuts.Count && !cuts[i + 2].first ? cuts[i + 2] : d;
            for (int j = 0; j <= Fine; j++)
            {
                float k = j / (float)Fine, age = Mathf.Clamp01(Mathf.Lerp(c.age, d.age, k) / life); Vector3 a = Curve(p.a, c.a, d.a, n.a, k), b = Curve(p.b, c.b, d.b, n.b, k); var col = tint; col.a = Mathf.Min(1, tint.a * bold * Mathf.Pow(1 - age, 1.3f));
                // The sheet narrows to its outer edge as it gets older
                int at = points.Count; points.Add(Vector3.Lerp(a, b, .7f * age)); points.Add(b); colors.Add(col); colors.Add(col); uvs.Add(new Vector2(age, 0)); uvs.Add(new Vector2(age, 1)); if (j < Fine) { tris.Add(at); tris.Add(at + 1); tris.Add(at + 2); tris.Add(at + 2); tris.Add(at + 1); tris.Add(at + 3); }
            }
        }
        shown.enabled = points.Count > 0; if (points.Count == 0) return; mesh.Clear(); mesh.SetVertices(points); mesh.SetColors(colors); mesh.SetUVs(0, uvs); mesh.SetTriangles(tris, 0); mesh.RecalculateBounds();
    }
}
