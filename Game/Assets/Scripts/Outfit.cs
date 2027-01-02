using System;
using System.Collections.Generic;
using UnityEngine;

/// What the hero has on. Shows the plain outfit and the worn pieces over it, and moves the few helper bones only armor hangs on, the same way as Tools/art/armour.py.
[DefaultExecutionOrder(100)]
public class Outfit : MonoBehaviour
{
    [Serializable] public class Part { public string name; public bool woman; public int set = -1, place; public SkinnedMeshRenderer skin; [NonSerialized] public SkinnedMeshRenderer behind; [NonSerialized] public Mesh full, bare; }
    public Part[] parts; public Transform chest, pelvis; public Transform[] arms, thighs, caps, fronts, backs;      // left, right
    /// How each of them stands when the hero stands as modelled: chest, pelvis, then the pairs in the order above.
    public Quaternion[] rest;

    // What a piece takes away from the plain outfit, and what it puts there
    static (string off, string on) Swap(int set, int place)
    {
        switch (place) { case 0: return set == Gear.Mason ? ("hair", "") : ("hair", "hair_flat"); case 1: return set == Gear.Breaker ? ("braces tails", "tails_out") : ("braces tails pouches", ""); case 3: return set == Gear.Breaker ? ("trousers", "tucked") : ("trousers boots", "tucked"); default: return ("", ""); }
    }
    static bool Other(string n) => n == "tails_out" || n == "tucked" || n == "hair_flat";

    /// Drawn late and marked like the rest of the hero, each with a copy for the quiet outline behind a robot.
    public void Init()
    {
        var mine = new Dictionary<Material, Material>();
        foreach (var p in parts)
        {
            var r = p.skin; var ms = r.sharedMaterials; Bare(p, ms); for (int i = 0; i < ms.Length; i++) { if (ms[i].name.StartsWith("armour_pane")) continue; if (!mine.TryGetValue(ms[i], out var m)) { m = new Material(ms[i]) { renderQueue = 2460 }; m.SetFloat("_Mark", 7); mine[ms[i]] = m; } ms[i] = m; } r.sharedMaterials = ms;
            var c = new GameObject("behind").AddComponent<SkinnedMeshRenderer>(); c.transform.SetParent(r.transform, false); c.sharedMesh = r.sharedMesh; c.bones = r.bones; c.rootBone = r.rootBone; c.updateWhenOffscreen = true; c.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; var all = new Material[ms.Length]; for (int i = 0; i < all.Length; i++) all[i] = FX.Behind; c.sharedMaterials = all; c.enabled = false; p.behind = c;
        }
    }

    /// The scarf around the neck is part of the plain body. A copy of the body without it is shown as soon as any armor is on.
    static void Bare(Part p, Material[] ms)
    {
        p.full = p.skin.sharedMesh; if (p.set >= 0 || p.name != "body") return;
        for (int i = 0; i < ms.Length && i < p.full.subMeshCount; i++) if (ms[i].name.StartsWith("hero_scarf")) { if (!p.bare) { p.bare = Instantiate(p.full); p.bare.name = p.full.name + " without scarf"; } p.bare.SetTriangles(new int[0], i, false); }
    }

    public void Show(bool woman, int[] worn)
    {
        bool armored = Array.Exists(worn, w => w >= 0); var off = new HashSet<string>(); var on = new HashSet<string>(); for (int i = 0; i < Gear.Places; i++) if (worn[i] >= 0) { var s = Swap(worn[i], i); foreach (var x in s.off.Split(' ')) off.Add(x); foreach (var x in s.on.Split(' ')) on.Add(x); }
        foreach (var p in parts) { bool v = !(armored && p.name.StartsWith("tails")) && p.woman == woman && (p.set >= 0 ? worn[p.place] == p.set : !off.Contains(p.name) && (!Other(p.name) || on.Contains(p.name))); p.skin.enabled = v; if (p.bare) p.skin.sharedMesh = armored ? p.bare : p.full; if (p.behind) { p.behind.enabled = v; p.behind.sharedMesh = p.skin.sharedMesh; } }
    }

    void LateUpdate()
    {
        var c0 = Quaternion.Inverse(rest[0]); var g = pelvis.rotation * Quaternion.Inverse(rest[1]); var back = Quaternion.Inverse(g);
        for (int s = 0; s < 2; s++)
        {
            float k = s == 0 ? -1 : 1;
            // A shoulder piece goes half the way with the upper arm
            var turned = Quaternion.Inverse(chest.rotation) * arms[s].rotation * Quaternion.Inverse(c0 * rest[2 + s]); caps[s].SetPositionAndRotation(arms[s].position, chest.rotation * Quaternion.Slerp(Quaternion.identity, turned, .5f) * (c0 * rest[6 + s]));
            // A skirt's front goes forward with the leg, its back backward, and both aside with it
            Vector3 d = back * thighs[s].up, d0 = rest[4 + s] * Vector3.up; float a = Mathf.Atan2(d.z, -d.y) - Mathf.Atan2(d0.z, -d0.y); a = Mathf.Repeat(a + Mathf.PI, 2 * Mathf.PI) - Mathf.PI; if (a < -2.2f) a += 2 * Mathf.PI;
            float side = Mathf.Clamp(Mathf.Asin(Mathf.Clamp(d.x * k, -1, 1)) - Mathf.Asin(d0.x * k), 0, .8f) * .8f; var aside = g * Quaternion.AngleAxis(k * side * Mathf.Rad2Deg, Vector3.forward);
            Quaternion Lift(float v, Quaternion r) => aside * Quaternion.AngleAxis(-v * .92f * Mathf.Rad2Deg, Vector3.right) * r;
            fronts[s].SetPositionAndRotation(thighs[s].position, Lift(Mathf.Max(0, a), rest[8 + s])); backs[s].SetPositionAndRotation(thighs[s].position, Lift(Mathf.Min(0, a) + Mathf.Max(0, a - 1) * .8f, rest[10 + s]));
        }
    }
}
