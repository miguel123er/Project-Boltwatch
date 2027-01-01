using System;
using UnityEngine;

/// One room: where it is, what belongs to it, which rooms can be seen from it and the light and haze inside.
[Serializable]
public class Room { public string name; public Bounds space; public GameObject root; public string[] sees; public Color sky, side, ground, haze; public float thick, day = 1.75f; public bool sunny, outside; }

/// Shows only the rooms that can be seen, and eases light and haze from one room to the next.
public class World : MonoBehaviour
{
    public Room[] rooms; public Light sun; public Room now; public Weather weather; Color a, b, c, h; float d, s; bool ready;

    public Room At(Vector3 p) { Room best = null; float near = 1e9f; foreach (var r in rooms) { float k = r.space.SqrDistance(p); if (k < near || k == near && r == now) { near = k; best = r; } } return best; }

    /// The Mason's gate is up, so the hall looks out over the stairs to the square beyond.
    public bool gateOpen; bool wide;
    public static bool Seen(Room r, Room q, bool open) => q == r || Array.IndexOf(r.sees, q.name) >= 0 || open && (r.name == "Hall" || r.name == "Stairs") && (q.outside || q.name == "Way");
    /// Stands in for the hall at the foot of the way up, seen from too far off to draw all of it.
    public GameObject dark;
    public void Tick(Vector3 hero, float dt)
    {
        var r = At(hero + Vector3.up); Small.Haven = r.name == "Canteen" || r.name == "Tram"; bool far = gateOpen && (r.name == "Hall" || r.name == "Stairs"); if (r != now || far != wide || !ready) { now = r; wide = far; foreach (var q in rooms) if (q.root) { bool on = Seen(r, q, far); if (q.root.activeSelf != on) q.root.SetActive(on); if (q.name == "Hall" && dark) dark.SetActive(!on); } sun.enabled = r.sunny; }
        float k = ready ? 1 - Mathf.Exp(-2.2f * dt) : 1; ready = true; a = Color.Lerp(a, r.sky, k); b = Color.Lerp(b, r.side, k); c = Color.Lerp(c, r.ground, k); h = Color.Lerp(h, r.haze, k); d = Mathf.Lerp(d, r.thick, k); s = Mathf.Lerp(s, r.day, k); if (!weather) weather = gameObject.AddComponent<Weather>(); weather.Tick(r, hero, dt); float w = 1 + weather.Flash; sun.intensity = s;
        Shader.SetGlobalColor("_AmbSky", a * w); Shader.SetGlobalColor("_AmbSide", b * w); Shader.SetGlobalColor("_AmbGround", c); RenderSettings.fogColor = h; RenderSettings.fogDensity = d; FX.Floor(r.name == "Hall" ? 0 : hero.y);
    }
    /// The light of the room around a point, without hiding the others.
    public void Peek(Vector3 p) { var r = At(p); Shader.SetGlobalColor("_AmbSky", r.sky); Shader.SetGlobalColor("_AmbSide", r.side); Shader.SetGlobalColor("_AmbGround", r.ground); RenderSettings.fogColor = r.haze; RenderSettings.fogDensity = r.thick; sun.enabled = r.sunny; sun.intensity = r.day; now = null; }
    static readonly Vector4[] under = new Vector4[8]; static readonly System.Collections.Generic.List<Small> near = new System.Collections.Generic.List<Small>();
    /// Soft dark spots on the floor: one below the body, one below each foot, one below every small robot.
    public static void Ground(Hero h, Small[] small)
    {
        int n = 0; void Add(Vector3 p, float y, float r) { if (n < under.Length) under[n++] = new Vector4(p.x, y, p.z, r); } float floor = h.Pos.y;
        Add(h.Bone("pelvis").position, floor, .80f); foreach (var f in new[] { "foot.L", "foot.R" }) { var b = h.Bone(f); var at = b.position + b.up * .08f; Add(at, floor, .34f * Mathf.Clamp01(1.25f - (at.y - floor) * 2.5f) + .01f); }
        near.Clear(); foreach (var p in small) if (p && p.isActiveAndEnabled && (p.Pos - h.Pos).sqrMagnitude < 18 * 18) near.Add(p); near.Sort((a, b) => (a.Pos - h.Pos).sqrMagnitude.CompareTo((b.Pos - h.Pos).sqrMagnitude));
        foreach (var p in near) Add(p.Bone("pelvis").position, p.Pos.y, p.Ending ? 1.05f : .95f); while (n < under.Length) under[n++] = new Vector4(0, -999, 0, .01f); Shader.SetGlobalVectorArray("_Under", under);
    }
    public bool Outside => now != null && now.outside;
    public void Jump() => ready = false;
}
