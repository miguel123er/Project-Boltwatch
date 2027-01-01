using UnityEngine;

/// Bolts are what the city runs on: every robot is held together by them, and whoever levels up at a punch clock pays with them.
public static class Loot
{
    public const int Polisher = 10, Courier = 12, Drummer = 25, Mason = 300, Find = 40; public const float Pull = 2.5f;
    public static int Worth(Small p, bool pulled) => Mathf.RoundToInt((p is Drummer ? Drummer : p is Courier ? Courier : Polisher) * (pulled ? Pull : 1));
}

/// The bolts the hero lost, lying where they fell. Walking over them is enough to have them back.
public class Pile : MonoBehaviour
{
    const float Near = 1.25f; Transform heap; Light glow; float twinkle, rise;
    /// Puts them there, or takes the heap away when there is nothing to have back.
    public static Pile Put(Pile old, Vector3 at, int n)
    {
        if (old) Destroy(old.gameObject); if (n <= 0) return null; var g = new GameObject("Lost bolts"); if (Physics.Raycast(at + Vector3.up * .8f, Vector3.down, out var hit, 3, 1 << 6)) at = hit.point; g.transform.position = at; var p = g.AddComponent<Pile>(); p.Build(n); return p;
    }
    void Build(int n)
    {
        heap = new GameObject("heap").transform; heap.SetParent(transform, false); var k = Props.Of("bolt"); var was = Random.state; Random.InitState(7); int shown = Mathf.Clamp(6 + n / 9, 8, 34);
        if (k != null) for (int i = 0; i < shown; i++)
        {
            var b = new GameObject("bolt"); b.transform.SetParent(heap, false); b.AddComponent<MeshFilter>().sharedMesh = k.whole.mesh; var r = b.AddComponent<MeshRenderer>(); r.sharedMaterials = k.whole.mats; float d = .34f * Mathf.Sqrt((i + .5f) / shown); var c = Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * d; b.transform.localPosition = c + Vector3.up * (.03f + .15f * Mathf.Max(0, 1 - d / .30f)); b.transform.localRotation = Quaternion.Euler(Random.Range(60, 120), Random.value * 360, 0); b.transform.localScale = Vector3.one * Random.Range(.95f, 1.25f);
        }
        Random.state = was; glow = new GameObject("glow").AddComponent<Light>(); glow.transform.SetParent(transform, false); glow.transform.localPosition = Vector3.up * .55f; glow.type = LightType.Point; glow.color = new Color(1, .78f, .42f); glow.range = 3.2f; glow.intensity = 0; glow.shadows = LightShadows.None;
    }
    void Update()
    {
        rise += Time.deltaTime; glow.intensity = Mathf.Min(1, rise) * (1.1f + .25f * Mathf.Sin(Time.time * 2.2f)); if ((twinkle -= Time.deltaTime) > 0) return; twinkle = Random.Range(.10f, .24f); var d = Random.insideUnitCircle * .34f; FX.Twinkle(transform.position + new Vector3(d.x, Random.Range(.08f, .5f), d.y), Random.Range(.06f, .12f));
    }
    public bool Reached(Vector3 p) { var v = p - transform.position; float up = Mathf.Abs(v.y); v.y = 0; return rise > .4f && up < 1.4f && v.magnitude < Near; }
}
