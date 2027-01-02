using System;
using System.Collections.Generic;
using UnityEngine;

/// Part 25: one look at the armor. Every set on both heroes, standing and in the middle of its moves, pieces on the ground, taking one, and the page at the punch clock.
public partial class Bot
{
    static void Put(int set) { for (int p = 0; p < Gear.Places; p++) Save.Now.worn[p] = Gear.Exists(set, p) ? set : Gear.None; }
    IEnumerator<Pad> Dressing()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; foreach (var x in g.robots) x.gameObject.SetActive(false); g.mason.Down(); new[] { 2, 0, 1, 2 }.CopyTo(Traits.Fitted, 0); h.Rest(); foreach (var x in Wait(9)) yield return x;
        Is(Gear.Count(Gear.Breaker) == 3, "a new game starts in the Breaker's set"); for (int s = 0; s < Gear.Sets; s++) for (int p = 0; p < Gear.Places; p++) if (Gear.Exists(s, p)) Gear.Take_(s, p); Vector3 m;
        foreach (bool woman in new[] { true, false }) for (int s = 0; s < Gear.Sets; s++)
        {
            string who = Gear.Keys[s] + (woman ? "_woman" : "_man"); h.Be(woman); Put(s); h.Dress(); h.Rest(); var at = new Vector3(3, 3.3f, 60); var d = Quaternion.Euler(0, 20, 0); Stand(at, at + d * Vector3.forward * 4); foreach (var x in Wait(.9f)) yield return x; m = h.Pos + Vector3.up * .95f;
            From(who + "_front", m + d * new Vector3(.9f, .35f, 2.5f), m); From(who + "_back", m + d * new Vector3(-.8f, .35f, -2.5f), m); Shoot(who + "_play"); if (woman) continue;
            foreach (var (move, act, n) in new (string, Action<PadBox>, int)[] { ("light", b => b.p.light = true, 5), ("heavy", b => b.p.heavy = true, 8), ("roll", b => { b.p.roll = true; b.p.move = Vector2.up; }, 6) })
            {
                h.Rest(); Stand(new Vector3(3, 3.3f, 60), new Vector3(3, 3.3f, 70)); foreach (var x in Wait(.5f)) yield return x; yield return Press(act); for (int k = 0; k < n; k++) { foreach (var x in Wait(.1f)) yield return x; m = h.Pos + Vector3.up; if (k % 2 == 1) From($"{who}_{move}_{k}", m + h.transform.right * 2.6f + h.transform.forward * 1.2f + Vector3.up * .35f, m); } foreach (var x in Wait(1.2f)) yield return x;
            }
        }
        // On the ground, and taking one along
        Save.Now.owned = Gear.First; Put(Gear.Breaker); h.Dress(); h.Rest(); var here = new Vector3(3, 3.3f, 60); Stand(here, here + Vector3.forward * 4); foreach (var x in Wait(.5f)) yield return x; int i = 0; for (int s = 1; s < Gear.Sets; s++) for (int p = 0; p < Gear.Places; p++, i++) Piece.Put(s, p, here + new Vector3(0, 1.2f, 4), here + new Vector3(-3.4f + 2.1f * (s - 1) + (p % 2) * .9f, .1f, 2.4f + p / 2 * 1.3f), true);
        foreach (var x in Wait(.35f)) yield return x; Shoot("pieces_flying"); foreach (var x in Wait(1.5f)) yield return x; Shoot("pieces"); m = here + new Vector3(0, .4f, 3); From("pieces_near", m + new Vector3(0, 1.6f, -3.4f), m);
        var one = Piece.All.Find(x => x.set == Gear.Courier && x.place == 1); Stand(one.Top + new Vector3(0, -.45f, -1), one.Top); foreach (var x in Wait(.4f)) yield return x; Shoot("prompt"); yield return Press(b => b.p.use = true); foreach (var x in Wait(.8f)) yield return x; Is(Gear.Has(Gear.Courier, 1) && Save.Now.worn[1] == Gear.Breaker, "a tap takes a piece along"); Shoot("taken");
        one = Piece.All.Find(x => x.set == Gear.Polisher && x.place == 0); Stand(one.Top + new Vector3(0, -.45f, -1), one.Top); foreach (var x in Wait(.4f)) yield return x; yield return Press(b => { b.p.use = true; b.p.useHeld = true; }); for (float t = 0; t < .8f; t += Time.deltaTime) yield return Press(b => b.p.useHeld = true); Is(Save.Now.worn[0] == Gear.Polisher, "holding the button puts it on"); foreach (var x in Wait(.5f)) yield return x; Shoot("put_on"); Piece.Clear();
        // Where the Mason's other two pieces wait
        foreach (var (place, at) in new[] { (0, new Vector3(0, 4.9f, 78.2f)), (3, new Vector3(-12.3f, 4, 44.2f)) }) { Piece.Put(Gear.Mason, place, at, at, false); var q = Piece.All[Piece.All.Count - 1]; var stand = q.Top + (place == 0 ? new Vector3(-1, -.4f, -1.4f) : new Vector3(1.8f, -.4f, -1)); Stand(stand, stand + (place == 0 ? Vector3.forward : Vector3.left) * 4); foreach (var x in Wait(1)) yield return x; Shoot("found_" + Gear.PlaceKeys[place]); log.AppendLine($"{Gear.Title(Gear.Mason, place)} lies at {q.Top}"); }
        // At the clocks
        for (int s = 0; s < Gear.Sets; s++) for (int p = 0; p < Gear.Places; p++) if (Gear.Exists(s, p) && (s != Gear.Drummer || p < 3)) Gear.Take_(s, p);
        foreach (var n in new[] { "Canteen", "Tram stop" })
        {
            Put(n == "Canteen" ? Gear.Courier : Gear.Drummer); if (n != "Canteen") Save.Now.worn[3] = Gear.Mason; h.Dress(); var c = Spot1("clock", n); var f = c.transform.forward; f.y = 0; f.Normalize(); h.Place(c.transform.position + Vector3.up * .03f, c.transform.eulerAngles.y); g.rig.yaw = c.transform.eulerAngles.y + 30; g.rig.Snap(); foreach (var x in Wait(.7f)) yield return x; yield return Press(b => b.p.use = true); foreach (var x in Wait(.8f)) yield return x; Is(g.state == Game.State.Clock, n + ": the clock opens"); Shoot("clock_" + n);
            yield return Press(b => b.p.swap = true); foreach (var x in Wait(1)) yield return x; Is(g.menu.Title == "Armor", n + ": the armor page opens", g.menu.Title); Shoot("armor_" + n + "_back"); foreach (var x in Wait(6)) yield return x; Shoot("armor_" + n + "_side"); int was = Save.Now.worn[0]; yield return Press(b => { b.p.more = true; b.p.nav = Vector2.right; }); foreach (var x in Wait(.5f)) yield return x; Is(Save.Now.worn[0] != was, n + ": a step to the right changes the helmet"); Shoot("armor_" + n + "_changed");
            yield return Press(b => { b.p.pause = true; b.p.back = true; }); foreach (var x in Wait(.5f)) yield return x; Is(g.state == Game.State.Clock && !g.menu.Shown, n + ": Escape goes back to the clock"); yield return Press(b => b.p.use = true); foreach (var x in Wait(.5f)) yield return x; Is(g.state == Game.State.Play, n + ": and then to the game");
        }
    }
}
