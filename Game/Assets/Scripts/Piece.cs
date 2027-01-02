using System.Collections.Generic;
using UnityEngine;

/// A piece of armor that has come off a robot. It flies out of its chest, lands beside it and waits there with a soft glow.
public class Piece : MonoBehaviour
{
    public int set, place; public static readonly List<Piece> All = new List<Piece>(); Vector3 from, to; float age, turn, twinkle; Light glow; bool down; Transform body; const float Flight = .75f;
    public static bool Lies(int set, int place) { foreach (var p in All) if (p && p.set == set && p.place == place) return true; return false; }
    public static void Clear() { foreach (var p in All) if (p) Destroy(p.gameObject); All.Clear(); }
    /// From the robot's chest to a free spot beside it. Without a flight it simply lies there.
    public static Piece Put(int set, int place, Vector3 from, Vector3 to, bool flies)
    {
        var g = new GameObject(Gear.Title(set, place)); var p = g.AddComponent<Piece>(); p.set = set; p.place = place; p.from = from;
        if (flies) { var way = to - from; way.y = 0; float far = way.magnitude; var chest = from; if (far > .01f && Physics.SphereCast(chest, .25f, way / far, out var wall, far + .3f, 1 << 6)) to = chest + way / far * Mathf.Max(0, wall.distance - .15f); }
        if (Physics.Raycast(new Vector3(to.x, Mathf.Max(to.y, flies ? from.y : to.y + 1), to.z), Vector3.down, out var hit, 4, 1 << 6)) to = hit.point; p.to = to; p.down = !flies; p.turn = Random.value * 360; p.Build(); All.Add(p); return p;
    }
    void Build()
    {
        var b = Wardrobe.Of(set, place); body = new GameObject("body").transform; body.SetParent(transform, false); body.gameObject.AddComponent<MeshFilter>().sharedMesh = b.mesh; body.gameObject.AddComponent<MeshRenderer>().sharedMaterials = b.mats; transform.position = down ? to : from; body.localRotation = Quaternion.Euler(0, turn, 0);
        glow = new GameObject("glow").AddComponent<Light>(); glow.transform.SetParent(transform, false); glow.transform.localPosition = Vector3.up * .9f; glow.type = LightType.Point; glow.color = new Color(1, .82f, .52f); glow.range = 3.4f; glow.intensity = 0; glow.shadows = LightShadows.None;
    }
    void OnDestroy() => All.Remove(this);
    void Update()
    {
        float dt = Time.deltaTime; age += dt;
        if (!down)
        {
            float k = Mathf.Clamp01(age / Flight); transform.position = Vector3.Lerp(from, to, k) + Vector3.up * (4 * .55f * k * (1 - k)); body.localRotation = Quaternion.Euler(0, turn + 300 * (1 - k), 0) * Quaternion.Euler(50 * Mathf.Sin(k * Mathf.PI), 0, 0);
            if (k < 1) return; down = true; age = 0; Sound.At("plate", to, .7f, 1.15f); Sound.At("clank", to, .5f, .8f); FX.Sparks(to + Vector3.up * .1f, 8); FX.Puff(to, FX.Dust, 8, .9f);
        }
        glow.intensity = Mathf.Min(1, age * 2) * (.9f + .2f * Mathf.Sin(Time.time * 2.2f)); if ((twinkle -= dt) > 0) return; twinkle = Random.Range(.12f, .28f); var d = Random.insideUnitCircle * .4f; FX.Twinkle(to + new Vector3(d.x, Random.Range(.1f, .9f), d.y), Random.Range(.05f, .10f));
    }
    public bool Near(Vector3 p, out float d) { var v = p - to; float up = Mathf.Abs(v.y); v.y = 0; d = v.magnitude; return down && up < 1.6f && d < 1.7f; }
    public Vector3 Top => to + Vector3.up * .5f;
}
