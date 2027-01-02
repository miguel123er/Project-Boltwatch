using System;
using System.Collections.Generic;
using UnityEngine;

/// Part 27: one look at the weapons bosses leave: lying where the boss fell, in hand on both heroes, through every swing, over armor, and in one fight with a polisher whose bolt is pulled.
public partial class Bot
{
    IEnumerator<Pad> Forge(int first = 1)
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; foreach (var x in g.robots) x.gameObject.SetActive(false); g.mason.Down(); new[] { 2, 1, 2, 1 }.CopyTo(Traits.Fitted, 0); h.Rest(); foreach (var x in Wait(9)) yield return x; Vector3 m;
        Is(Arms.Held == 0 && Arms.Count == 1, "a new game starts with the wrench alone"); yield return Press(b => b.p.arm = true); Is(Arms.Held == 0, "with one weapon the button does nothing");
        for (int w = first; w < Arms.All.Length; w++)
        {
            var a = Arms.All[w]; Piece.Clear(); var lies = new Vector3(2.6f, .3f, -.9f); Piece.Put(a.set, Gear.Weapon, lies, lies, false); var q = Piece.All[Piece.All.Count - 1]; var stand = q.Top + new Vector3(-.3f, -.45f, -1.2f); Stand(stand, q.Top); foreach (var x in Wait(1)) yield return x; Shoot(a.key + "_prompt"); m = q.Top; From(a.key + "_lying", m + new Vector3(-1.2f, .9f, -1.1f), m + Vector3.down * .35f);
            yield return Press(b => { b.p.use = true; b.p.useHeld = true; }); for (float t = 0; t < .8f; t += Time.deltaTime) yield return Press(b => b.p.useHeld = true); Is(Arms.Held == w && Arms.Has(w), "holding the button takes the " + a.name + " in hand"); foreach (var x in Wait(.6f)) yield return x; Shoot(a.key + "_taken");
            foreach (bool woman in new[] { true, false })
            {
                string who = a.key + (woman ? "_woman" : "_man"); h.Be(woman); Put(Gear.Breaker); h.Dress(); h.Rest(); var at = new Vector3(3, 3.3f, 60); Stand(at, at + Vector3.forward * 4); foreach (var x in Wait(.9f)) yield return x; m = h.Pos + Vector3.up * 1.05f; From(who + "_front", m + new Vector3(.9f, .35f, 2.7f), m); From(who + "_back", m + new Vector3(-.8f, .35f, -2.7f), m); Shoot(who + "_play"); if (woman) continue;
                foreach (var (move, act, n) in new (string, Action<PadBox>, int)[] { ("light", b => b.p.light = true, 22), ("heavy", b => { b.p.heavy = true; b.p.heavyHeld = true; }, 16), ("roll", b => { b.p.roll = true; b.p.move = Vector2.up; }, 6), ("run", b => b.p.move = Vector2.up, 6), ("sprint", b => { b.p.move = Vector2.up; b.p.sprint = true; }, 6), ("block", b => b.p.block = true, 4) })
                {
                    h.Rest(); Stand(new Vector3(3, 3.3f, 58), new Vector3(3, 3.3f, 70)); foreach (var x in Wait(.5f)) yield return x; yield return Press(act); bool keep = move == "run" || move == "sprint" || move == "block"; for (int k = 0; k < n; k++) { for (float t = 0; t < .1f; t += Time.deltaTime) yield return Press(b => { if (keep || move == "light" && k % 3 == 0) act(b); if (move == "heavy" && k < 7) b.p.heavyHeld = true; }); m = h.Pos + Vector3.up; if (k % 2 == 1) From($"{a.key}_{move}_{k:00}_{h.cur?.name}", m + h.transform.right * 2.9f + h.transform.forward * 1.3f + Vector3.up * .35f, m); } foreach (var x in Wait(1.4f)) yield return x;
                }
                // Over the widest armor
                for (int s = 1; s < Gear.Sets; s++) { for (int p = 0; p < Gear.Places; p++) Gear.Take_(s, p); Put(s); h.Dress(); Stand(at, at + Vector3.forward * 4); foreach (var x in Wait(.7f)) yield return x; m = h.Pos + Vector3.up * 1.05f; From($"{a.key}_{Gear.Keys[s]}", m + new Vector3(1.1f, .35f, 2.6f), m); }
            }
            if (a.timed)
            {
                // Each swing asked for right at the cue, then hammering on the button
                h.Rest(); Stand(new Vector3(3, 3.3f, 58), new Vector3(3, 3.3f, 70)); foreach (var x in Wait(.5f)) yield return x; int best = 0; string was = ""; yield return Press(b => b.p.light = true); for (float t = 0; t < 3.2f; t += Time.deltaTime) { h.stamina = 100; var c = h.cur; bool now = c != null && c.name.StartsWith("light") && c.name != was && h.t >= c.cancel; if (now) was = c.name; if (h.Tempo > best) { best = h.Tempo; Shoot(a.key + "_in_time_" + best); } yield return Press(b => b.p.light = now); }
                Is(best == Arms.Row, "swings asked for at the cue count as in time", "" + best); foreach (var x in Wait(1.5f)) yield return x; best = 0; for (float t = 0; t < 3; t += Time.deltaTime) { h.stamina = 100; best = Mathf.Max(best, h.Tempo); int f = Time.frameCount; yield return Press(b => b.p.light = f % 8 == 0); } Is(best == 0, "hammering on the button doesn't", "" + best); foreach (var x in Wait(1.5f)) yield return x;
            }
            // One fight: swings, the quake, and the wrench for the bolt
            Put(Gear.Breaker); h.Dress(); Polisher foe = null; foreach (var r in g.robots) if (r is Polisher o && !foe && !o.Ending) foe = o; foe.gameObject.SetActive(true); foe.Return(); foreach (float d in new[] { 4f, 3, 2.4f, 2 }) if (Put(foe.Pos, d)) break; int before = h.hitsTaken; foreach (var x in Wait(.5f)) yield return x; float rest = 0; int shot = 0; bool pulled = false, wrench = false; float began = Time.time;
            for (float t = 0; t < 25 && !foe.Ending; t += Time.deltaTime) { h.health = h.maxHealth; h.foe = foe; var d = foe.Pos - h.Pos; d.y = 0; g.rig.yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; rest -= Time.deltaTime; bool pull = h.CanUnbolt, go = !pull && !foe.Loose && d.magnitude < 2.1f && rest < 0 && !h.Busy; if (go) { rest = 1.2f; } if (Time.frameCount % 30 == 0 && shot < 12) Shoot($"{a.key}_fight_{shot++:00}_{h.cur?.name}"); pulled |= h.Unbolting; yield return Press(x => { x.p.use = pull; x.p.light = go; if (d.magnitude > (foe.Loose ? 1.2f : 1.8f)) x.p.move = Vector2.up; }); }
            for (float t = 0; t < 1.6f; t += Time.deltaTime) { if (h.Unbolting) { pulled = true; if (!wrench) { foreach (var r in h.anim.GetComponentsInChildren<SkinnedMeshRenderer>()) if (r.name == Arms.All[0].key && r.enabled) wrench = true; Shoot(a.key + "_pull"); } } yield return Press(x => { }); } log.AppendLine($"{a.name}: polisher gone {foe.Ending} after {Time.time - began:0.0} s, hero hit {h.hitsTaken - before} times"); Is(foe.Ending, "the " + a.name + " beats a polisher"); if (pulled) Is(wrench, "the wrench pulls the bolt");
            foreach (var x in Wait(1.5f)) yield return x; yield return Press(b => b.p.arm = true); foreach (var x in Wait(.3f)) yield return x; Is(Arms.Held != w, "the button changes the weapon"); Shoot(a.key + "_changed");
        }
    }
}
