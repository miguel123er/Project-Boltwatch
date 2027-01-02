using System;
using System.Collections.Generic;
using UnityEngine;

/// Part 28: the left hand. Shield and gun lying, in hand on both heroes, over the walk, the wrench's swings and armor; the block, the shove, a shot at a courier, loading by hits, and weapons that need both hands. The sticks are in part 27 with the other weapons.
public partial class Bot
{
    IEnumerator<Pad> Lefts()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; foreach (var x in g.robots) x.gameObject.SetActive(false); g.mason.Down(); new[] { 2, 1, 2, 2 }.CopyTo(Traits.Fitted, 0); h.Rest(); foreach (var x in Wait(9)) yield return x; Vector3 m;
        Is(Offs.Held == 0 && !Offs.Any, "a new game starts with an empty left hand"); yield return Press(b => { b.p.armOff = true; b.p.off = true; }); Is(Offs.Held == 0 && !h.Busy, "with nothing for it the buttons do nothing");
        for (int w = 1; w < Offs.All.Length; w++)
        {
            var o = Offs.All[w]; Arms.Hold(0); Piece.Clear(); var lies = new Vector3(-2.6f, .3f, -.9f); var q = Piece.Put(o.set, Gear.Off, lies, lies, false); Stand(q.Top + new Vector3(.3f, -.45f, -1.2f), q.Top); foreach (var x in Wait(1)) yield return x; Shoot(o.key + "_prompt"); From(o.key + "_lying", q.Top + new Vector3(1.0f, .7f, -.9f), q.Top + Vector3.down * .4f);
            yield return Press(b => { b.p.use = true; b.p.useHeld = true; }); for (float t = 0; t < .8f; t += Time.deltaTime) yield return Press(b => b.p.useHeld = true); Is(Offs.Held == w && Offs.InHand, "holding the button takes the " + o.name + " in hand"); foreach (var x in Wait(.6f)) yield return x; Shoot(o.key + "_taken");
            foreach (bool woman in new[] { true, false })
            {
                string who = o.key + (woman ? "_woman" : "_man"); h.Be(woman); Put(Gear.Breaker); h.Dress(); var at = new Vector3(3, 3.3f, 60); Stand(at, at + Vector3.forward * 4); foreach (var x in Wait(.9f)) yield return x; m = h.Pos + Vector3.up * 1.05f; From(who + "_front", m + new Vector3(-.9f, .35f, 2.7f), m); From(who + "_back", m + new Vector3(-.8f, .35f, -2.7f), m); Shoot(who + "_play"); if (woman) continue;
                foreach (var (move, act, n) in new (string, Action<PadBox>, int)[] { ("use", b => b.p.off = true, 8), ("light", b => b.p.light = true, 20), ("heavy", b => { b.p.heavy = true; b.p.heavyHeld = true; }, 14), ("run", b => b.p.move = Vector2.up, 6), ("sprint", b => { b.p.move = Vector2.up; b.p.sprint = true; }, 6), ("block", b => b.p.block = true, 4), ("roll", b => { b.p.roll = true; b.p.move = Vector2.up; }, 6), ("drink", b => { h.health = 20; b.p.heal = true; }, 8) })
                {
                    h.Rest(); Stand(new Vector3(3, 3.3f, 58), new Vector3(3, 3.3f, 70)); foreach (var x in Wait(.5f)) yield return x; yield return Press(act); bool keep = move == "run" || move == "sprint" || move == "block"; for (int k = 0; k < n; k++) { for (float t = 0; t < .1f; t += Time.deltaTime) yield return Press(b => { if (keep || move == "light" && k % 3 == 0) act(b); if (move == "heavy" && k < 7) b.p.heavyHeld = true; }); m = h.Pos + Vector3.up; if (k % 2 == 1 || move == "use") From($"{o.key}_{move}_{k:00}_{h.cur?.name}", m - h.transform.right * 2.9f + h.transform.forward * 1.3f + Vector3.up * .35f, m); } foreach (var x in Wait(1.4f)) yield return x;
                }
                for (int s = 1; s < Gear.Sets; s++) { for (int p = 0; p < Gear.Places; p++) Gear.Take_(s, p); Put(s); h.Dress(); Stand(at, at + Vector3.forward * 4); foreach (var x in Wait(.7f)) yield return x; m = h.Pos + Vector3.up * 1.05f; From($"{o.key}_{Gear.Keys[s]}", m + new Vector3(-1.1f, .35f, 2.6f), m); } Put(Gear.Breaker); h.Dress();
            }
            // Something that stands still to use it on
            Small foe = null; foreach (var r in g.robots) if (!foe && !r.Ending && (w == Offs.Riveter ? r is Courier : r is Polisher)) foe = r; if (!foe) { Is(false, "a robot to try the " + o.name + " on"); continue; }
            foe.gameObject.SetActive(true); foe.Return(); foe.waits = true; var d = foe.transform.forward * (w == Offs.Riveter ? 7 : 1.5f); Stand(foe.Pos + d, foe.Pos); h.Rest(); h.foe = foe; foreach (var x in Wait(.4f)) yield return x; float had = foe.health, full = h.load; yield return Press(b => b.p.off = true); for (float t = 0; t < .9f; t += Time.deltaTime) { if (Time.frameCount % 8 == 0 && t < .6f) Shoot($"{o.key}_on_robot_{t:0.00}"); yield return new Pad(); }
            Is(foe.health < had, $"the {o.name} reaches a robot", $"{had:0.0} to {foe.health:0.0}"); if (w == Offs.Riveter) { Is(h.load < full, "a shot takes a rivet", h.load + ""); for (int i = 0; i < 7; i++) { yield return Press(b => b.p.off = true); foreach (var x in Wait(.8f)) yield return x; } Is(h.load < 1, "the gun runs empty", h.load + ""); } foe.gameObject.SetActive(false);
            Arms.Hold(1); Save.Now.arms |= 1 << 1; Arms.Hold(1); foreach (var x in Wait(.4f)) yield return x; Is(!Offs.InHand, "the rammer needs both hands"); Shoot(o.key + "_with_rammer"); Arms.Hold(0); foreach (var x in Wait(.4f)) yield return x; Is(Offs.InHand, "and back with the wrench"); yield return Press(b => b.p.armOff = true); foreach (var x in Wait(.3f)) yield return x; Is(Offs.Held != w, "the button changes what the left hand holds");
        }
    }
}
