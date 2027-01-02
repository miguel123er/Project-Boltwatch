using System;
using System.Collections.Generic;
using UnityEngine;

/// Part 30: pictures of what a swing and a blow look like, and every robot from close by.
public partial class Bot
{
    static void Move(Actor a, Vector3 at, float yaw) { var c = a.GetComponent<CharacterController>(); c.enabled = false; if (Physics.Raycast(at + Vector3.up * 1.5f, Vector3.down, out var hit, 5, 1 << 6)) at.y = hit.point.y + .03f; a.transform.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0)); c.enabled = true; }

    IEnumerator<Pad> Blows()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; foreach (var x in g.robots) x.gameObject.SetActive(false);
        // The Mason in its hall
        var big = g.mason; Stand(new Vector3(0, .2f, -9), big.Pos); foreach (var x in Wait(.8f)) yield return x; Vector3 f = big.transform.forward, s = big.transform.right, m = big.Pos + Vector3.up * 1.7f; From("mason_front", m + f * 4.6f + s * 1.2f + Vector3.up * .3f, m); From("mason_back", m - f * 4.4f - s * 1.4f + Vector3.up * .5f, m); From("mason_side", m + s * 4.6f + f * .6f, m); m += Vector3.up * .7f; From("mason_near", m + f * 2.3f - s * .9f, m); From("mason_flank", m + s * 2.2f + f * .9f - Vector3.up * .3f, m - Vector3.up * .5f);
        big.Down(); foreach (var x in Wait(.5f)) yield return x; var at = new Vector3(3, 3.3f, 60); Stand(at + new Vector3(0, 0, -14), at); foreach (var x in Wait(8)) yield return x;
        var met = new HashSet<Type>();
        foreach (var r in g.robots)
        {
            if (r is Marshal || r is Stevedore || !met.Add(r.GetType())) continue; string n = r.GetType().Name.ToLower(); r.gameObject.SetActive(true); r.Return(); Stand(at + new Vector3(0, 0, -14), at); Move(r, at, 200); yield return new Pad(); yield return new Pad();
            f = r.transform.forward; s = r.transform.right; float tall = r is Scuff ? .5f : 1.15f, far = r is Scuff ? .65f : 1; m = r.Pos + Vector3.up * tall; From(n + "_front", m + (f * 2.5f + s * .8f + Vector3.up * .25f) * far, m); From(n + "_back", m + (-f * 2.4f - s * .9f + Vector3.up * .35f) * far, m); From(n + "_side", m + (s * 2.5f + f * .4f) * far, m); m += Vector3.up * .3f * far; From(n + "_near", m + (f * 1.3f - s * .5f) * far, m);
            // Blows: three light ones, a heavy one, twice. A picture whenever one bites, and a few after it
            int shot = 0, after = 0; bool was = false; h.Rest(); Move(r, at, 180); Stand(at + new Vector3(0, 0, -1.9f), at); float began = Time.time;
            while (Time.time - began < 11 && shot < 26)
            {
                h.health = h.maxHealth; h.stamina = 100; r.health = r.maxHealth; r.strain = 0; h.foe = r; var d = r.Pos - h.Pos; d.y = 0; g.rig.yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; float t = (Time.time - began) % 5.5f; bool bites = h.freeze > 0; if (bites && !was) after = 4; was = bites;
                if (after > 0) { after--; var mid = (h.Pos + r.Pos) / 2 + Vector3.up * 1.05f; From($"{n}_blow_{shot++:00}_{h.Kind}", mid + Quaternion.Euler(0, 78, 0) * d.normalized * 2.9f + Vector3.up * .35f, mid); if (after == 2) Shoot($"{n}_play_{shot:00}"); }
                yield return Press(b => { if (d.magnitude > 1.9f) b.p.move = Vector2.up; if (t < 3) b.p.light = Time.frameCount % 12 == 0; else { b.p.heavy = t < 3.1f; b.p.heavyHeld = t < 4; } });
            }
            r.gameObject.SetActive(false); foreach (var x in Wait(.6f)) yield return x;
        }
        // Swings in the air, picture by picture, with every weapon
        for (int w = 0; w < Arms.All.Length; w++)
        {
            if (w > 0) Save.Now.arms |= 1 << w; Arms.Hold(w); foreach (bool heavy in new[] { false, true })
            {
                h.Rest(); Stand(at, at + Vector3.forward * 5); foreach (var x in Wait(.6f)) yield return x; int shot = 0; for (float t = 0; t < 3.4f; t += Time.deltaTime) { h.stamina = 100; bool hot = h.cur != null && h.Swinging; if (hot && shot < 14) { m = h.Pos + Vector3.up; From($"swing_{Arms.All[w].key}_{shot++:00}_{h.Kind}", m + h.transform.right * 2.6f + h.transform.forward * 1.6f + Vector3.up * .5f, m + h.transform.forward * .3f); } float now = t; yield return Press(b => { if (heavy) { b.p.heavy = now < .1f; b.p.heavyHeld = now < .9f; } else b.p.light = Time.frameCount % 10 == 0 && now < 2.2f; }); }
            }
        }
        Is(met.Count >= 4, "every kind of robot was there", "" + met.Count);
    }
}
