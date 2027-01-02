using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

/// The test bot's check of everything around the fights: falling and coming back, saving, Continue, New game, bolts, the jolt, the clock and winning.
/// Game.exe -batchmode -autotest check -part 1 -out folder, then parts 2, 3 and 4 with the same folder. Part 5 only takes pictures. The save goes into that folder, never to the player's own.
public partial class Bot
{
    public static bool Checks => on && style == "check"; static int part = 1, scene; IEnumerator<Pad> script; bool fighting; float limit; static int bad;
    string SaveText => File.Exists(Path.Combine(outDir, "save.json")) ? File.ReadAllText(Path.Combine(outDir, "save.json")) : "";

    /// True while the ordinary fight code should press the buttons.
    bool Check(float dt, out Pad p)
    {
        QualitySettings.vSyncCount = 0; p = new Pad(); if (script == null) { script = part == 1 ? First() : part == 2 ? Continue() : part == 3 ? Alone() : part == 4 ? Anew() : part == 6 ? Broken() : part == 7 ? Unwritten() : part == 8 ? Under() : part == 9 ? Walls() : part == 10 ? Trap() : part == 11 ? Jolts() : part == 12 ? Drums() : part == 13 ? Notes(g.hero) : part == 14 ? Frames() : part == 15 ? Posts() : part == 16 ? Words() : part == 17 ? Pulls() : part == 18 ? Wishes() : part == 19 ? Things() : part == 20 ? Purse() : part == 21 ? Sweep() : part == 22 ? Pages() : part == 23 ? Heroes() : part == 24 ? Asked() : part == 25 ? Dressing() : part == 26 ? Parade() : part == 27 ? Forge() : part == 28 ? Lefts() : part == 29 ? Shortcut() : part == 30 ? Blows() : part == 31 ? Forge(3) : part == 32 ? Beyond() : Photos(); scene++; }
        if ((limit += Time.deltaTime) > (part == 10 || part == 21 ? 1500 : 400)) { Is(false, $"part {part} scene {scene} came to an end", $"state {g.state}, hero at {g.hero.Pos}"); Close(); return false; }
        fighting = false; if (!script.MoveNext()) { Close(); return false; } p = script.Current; return fighting && g.state == Game.State.Play;
    }
    void Close() { if (done) return; done = true; log.AppendLine($"part {part}: {bad} failed"); File.WriteAllText(Path.Combine(outDir, $"check_{part}.txt"), log.ToString()); Application.Quit(0); }
    void Is(bool ok, string what, string but = "") { if (!ok) bad++; log.AppendLine($"{(ok ? "ok  " : "FAIL")} {what}{(but == "" ? "" : ": " + but)}"); }
    static IEnumerable<Pad> Wait(float s) { for (float t = 0; t < s; t += Time.deltaTime) yield return new Pad(); }
    static Pad Press(Action<PadBox> a) { var b = new PadBox(); a(b); return b.p; } class PadBox { public Pad p; }

    /// Puts the hero on a free bit of floor near something, looking at it.
    bool Put(Vector3 at, float dist)
    {
        for (int i = 0; i < 24; i++)
        {
            var d = Quaternion.Euler(0, i * 15 + 180, 0) * Vector3.forward; var p = at + d * dist; if (!Physics.Raycast(new Vector3(p.x, at.y + 1.2f, p.z), Vector3.down, out var hit, 3, 1 << 6) || Mathf.Abs(hit.point.y - at.y) > 1.3f && at.y < -2) continue;
            p.y = hit.point.y + .04f; if (at.y < -2 && p.y > -5.1f || Physics.CheckCapsule(p + Vector3.up * .45f, p + Vector3.up * 1.4f, .36f, 1 << 6) || Within(p)) continue; g.hero.Place(p, Mathf.Atan2(-d.x, -d.z) * Mathf.Rad2Deg); g.rig.yaw = Mathf.Atan2(-d.x, -d.z) * Mathf.Rad2Deg; g.rig.pitch = 10; g.rig.Snap(); return true;
        }
        return false;
    }
    /// Colliders are hollow: a place from which the back of one is seen overhead lies inside something.
    static bool Within(Vector3 p) { bool was = Physics.queriesHitBackfaces; Physics.queriesHitBackfaces = true; bool inside = Physics.Raycast(p + Vector3.up * .1f, Vector3.up, out var hit, 1.9f, 1 << 6); Physics.queriesHitBackfaces = was; return inside; }
    /// Walks down the menu to a row and presses it, the way a player does.
    IEnumerable<Pad> Pick(string label)
    {
        for (int i = 0; i < 14 && g.menu.Picked != label; i++) { yield return Press(b => b.p.nav = Vector2.down); yield return new Pad(); } bool found = g.menu.Picked == label; if (!found) Is(false, $"\"{label}\" is in the menu", $"{g.menu.Title}, {g.menu.Picked}"); yield return Press(b => b.p.ok = true); yield return new Pad(); if (g.menu.Title == "Who goes up?") { for (int i = 0; i < 20; i++) yield return new Pad(); if (chosen++ == 0) Shoot("who_woman"); yield return Press(b => b.p.nav = Vector2.down); for (int i = 0; i < 20; i++) yield return new Pad(); if (chosen == 1) Shoot("who_man"); if (chosen % 2 == 1) { yield return Press(b => b.p.nav = Vector2.up); yield return new Pad(); } yield return Press(b => b.p.ok = true); yield return new Pad(); }
    }
    static int chosen;
    /// Through every page of the settings, with a picture of each, and every value moved and put back.
    IEnumerable<Pad> Tour()
    {
        Shoot("menu_title"); foreach (var x in Pick("Settings")) yield return x; Is(g.menu.Title == "Settings", "Settings opens", g.menu.Title);
        foreach (var page in new[] { "Sound", "Picture", "Camera and controls" })
        {
            foreach (var x in Pick(page)) yield return x; Is(g.menu.Title == page, page + " opens", g.menu.Title); Shoot("menu_" + page.Replace(" ", "_")); string first = g.menu.Picked; int moved = 0, rows = 0;
            do { string v = g.menu.Value; if (v != "") { rows++; yield return Press(b => b.p.nav = Vector2.left); yield return new Pad(); string w = g.menu.Value; yield return Press(b => b.p.nav = Vector2.right); yield return new Pad(); if (w != v && g.menu.Value == v || g.menu.Picked == "Size" && w == v) moved++; else log.AppendLine($"  {g.menu.Picked}: {v}, {w}, {g.menu.Value}"); } yield return Press(b => b.p.nav = Vector2.down); yield return new Pad(); } while (g.menu.Picked != first && rows < 12);
            Is(rows > 0 && moved == rows, page + ": every value changes and goes back", $"{moved} of {rows}"); yield return Press(b => b.p.back = true); yield return new Pad();
        }
        yield return Press(b => b.p.back = true); yield return new Pad(); Is(g.menu.Title == "Boltwatch", "back at the title", g.menu.Title); foreach (var x in Pick("Credits")) yield return x; Shoot("menu_credits"); yield return Press(b => b.p.back = true); yield return new Pad(); yield return Press(b => b.p.back = true); yield return new Pad(); Is(g.menu.Title == "Boltwatch" && g.state == Game.State.Title, "Back does nothing on the title itself", g.menu.Title);
    }
    Spot Spot1(string kind, string title = null) { foreach (var s in g.spots) if (s.kind == kind && (title == null || s.title == title)) return s; return null; }
    int Asleep { get { int n = 0; foreach (var x in g.robots) if (!x.awake && !x.Ending && x.health >= x.maxHealth && x.isActiveAndEnabled) n++; return n; } }
    void Calm() { foreach (var x in g.robots) x.Return(); }

    /// Part 18: what Miguel found in 0.7. Both clocks from every place in front of them and every way the camera can look, robots while the card is in the clock, and the pause menu.
    IEnumerator<Pad> Wishes()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; Calm();
        foreach (var title in new[] { "Canteen", "Tram stop" })
        {
            var c = Spot1("clock", title); int asked = 0, no = 0; string where = ""; var q = c.transform;
            for (float along = -.4f; along < 1.1f; along += .15f) for (float side = -.6f; side < .7f; side += .3f)
            {
                var p = q.position + q.forward * along + q.right * side + Vector3.up * .05f; if (Physics.CheckCapsule(p + Vector3.up * .5f, p + Vector3.up * 1.4f, .34f, 1 << 6)) continue; h.Place(p, q.eulerAngles.y);
                for (int yaw = 0; yaw < 360; yaw += 45) { g.rig.yaw = yaw; g.rig.Snap(); yield return new Pad(); yield return new Pad(); float off = Mathf.Abs(Mathf.DeltaAngle(yaw, q.eulerAngles.y)); if (off > 91 && along < .2f) continue; asked++; if (g.Near != c) { no++; if (where.Length < 200) where += $" {along:0.0} {side:0.0} {yaw}"; } }
            }
            Is(asked > 40 && no == 0, $"the clock \"{title}\" is offered from everywhere in front of it", $"{no} of {asked} not{where}");
        }
        foreach (var x in Clock()) yield return x; var r = g.robots[3]; var at = r.Pos; r.Wake(); float had = h.health; foreach (var x in Wait(6)) yield return x; Is(Vector3.Distance(at, r.Pos) < .01f && h.health == had, "no robot moves while the card is in the clock", $"moved {Vector3.Distance(at, r.Pos):0.00} m"); yield return Press(b => b.p.use = true); foreach (var x in Wait(.5f)) yield return x;
        Calm(); var into = Spot1("clock").transform.position; h.Place(into + Vector3.up * .04f, 180); foreach (var x in Wait(5)) yield return x; Is(!r.awake, "nobody notices the hero in the canteen"); foreach (var x in Wait(.2f)) yield return x;
        yield return Press(b => b.p.pause = true); yield return new Pad(); Is(g.state == Game.State.Paused, "the game pauses", $"{g.state}"); for (int i = 0; i < 20; i++) yield return new Pad(); yield return Press(b => { b.p.pause = true; b.p.back = true; }); yield return new Pad(); yield return new Pad(); Is(g.state == Game.State.Play && !g.menu.Shown, "Escape goes back to the game", $"{g.state}");
        foreach (var x in Wait(.5f)) yield return x; yield return Press(b => b.p.pause = true); for (int i = 0; i < 20; i++) yield return new Pad(); Is(g.menu.Picked == "Continue", "Continue is the first choice", g.menu.Picked); yield return Press(b => { b.p.ok = true; b.p.light = true; b.p.any = true; }); yield return new Pad(); yield return new Pad(); Is(g.state == Game.State.Play && !h.Busy, "no swing after Continue", $"{g.state}, {(h.cur != null ? h.cur.name : "nothing")}");
    }

    /// Part 19: everything that breaks, and everything solid the wrench meets.
    IEnumerator<Pad> Things()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; foreach (var x in g.robots) x.gameObject.SetActive(false); foreach (var r in g.world.rooms) if (r.root) r.root.SetActive(true); yield return new Pad(); yield return new Pad();
        var left = new Dictionary<string, int>(); int hang = 0, inside = 0; string which = ""; foreach (var b in Breakable.All)
        {
            left.TryGetValue(b.kind, out int k); left[b.kind] = k + 1; var f = b.Foot; bool on = false; foreach (var q in Physics.RaycastAll(f + Vector3.up * .12f, Vector3.down, .26f, 1 << 6)) if (q.collider != b.body) on = true;
            if (!on) foreach (var o in Breakable.All) if (o != b && Vector3.Distance(new Vector3(o.Foot.x, f.y, o.Foot.z), f) < o.Radius + .12f && f.y > o.Foot.y - .02f && f.y < o.Foot.y + o.Tall + .1f) { on = true; break; } if (!on) { hang++; which += $" {b.kind} {f:0.0}"; }
            if (b.body && b.transform.up.y > .9f) foreach (var c in Physics.OverlapBox(b.body.bounds.center, b.body.bounds.extents * .72f, Quaternion.identity, 1 << 6)) if (c != b.body && !c.GetComponent<Breakable>()) { inside++; which += $" {b.kind} in {c.name} {f:0.0}"; break; }
        }
        string all = ""; foreach (var k in left) all += $" {k.Key} {k.Value}"; log.AppendLine($"  {Breakable.All.Count} things:{all}"); if (inside + hang > 0) log.AppendLine("  " + which); Is(hang == 0, "everything breakable stands on something", $"{hang} don't:{(which.Length > 900 ? which.Substring(0, 900) : which)}"); Is(inside == 0, "nothing big stands inside a wall", $"{inside}"); Is(left.Count >= 22, "every kind stands somewhere", left.Count + " kinds");
        // One of every kind, hit the way a player would
        foreach (var kind in new List<string>(left.Keys))
        {
            bool broke = false, stood = false; float took = 0; int tries = 0; foreach (var b in new List<Breakable>(Breakable.All)) if (b.kind == kind && !b.Broken && tries < 5)
            {
                float floor = b.Foot.y < -2 ? -5.4f : b.Foot.y > 4.45f && b.transform.position.z < 40 ? 4.5f : 3.3f; if (b.Foot.y - floor > 1.25f) continue; bool put = false; foreach (float d in new[] { 1.1f, .8f, 1.4f }) if (!put) put = Put(new Vector3(b.Foot.x, floor, b.Foot.z), d); if (!put) continue; tries++; stood = true; h.Rest(); foreach (var x in Wait(.3f)) yield return x; float t0 = Time.time; bool pic = false; if (tries == 1) Shoot("before_" + kind); float low = 9, high = -9;
                while (Time.time - t0 < 2.6f) { bool was = b.Broken; yield return Press(q => q.p.light = (int)((Time.time - t0) * 60) % 20 == 0); if (h.cur != null && h.cur.Hot(h.t)) { float y = h.Along("weapon", .8f).y - h.Pos.y; low = Mathf.Min(low, y); high = Mathf.Max(high, y); } if (b.Broken && !was) { took = Time.time - t0; broke = true; } if (broke && !pic && Time.time - t0 > took + .10f) { pic = true; Shoot("break_" + kind); } if (broke && Time.time - t0 > took + .5f) break; }
                if (broke) break; log.AppendLine($"  {kind} at {b.Foot:0.00}, {b.Foot.y - h.Pos.y:0.00} up, {Vector3.Distance(new Vector3(b.Foot.x, h.Pos.y, b.Foot.z), h.Pos):0.00} away: head of the wrench between {low:0.00} and {high:0.00}, stopped {h.knocks} times by {h.knocked}");
            }
            if (!broke) foreach (var b in Breakable.All) if (b.kind == kind && b.Broken) { broke = true; log.AppendLine($"     {kind}: broken before its turn, by a swing at its neighbour"); break; }
            Is(broke, $"{kind} breaks when hit", stood ? $"after {took:0.00} s, try {tries}" : "no place to stand");
        }
        Shoot("break_after"); foreach (var x in Wait(1)) yield return x;
        // The wrench against things that don't break
        foreach (var (what, at, name) in new[] { ("stall", new Vector3(-15.2f, 3.3f, 46.2f), "wood"), ("stall 2", new Vector3(13.4f, 3.3f, 78.4f), "wood"), ("parade float", new Vector3(13.6f, 3.3f, 46), ""), ("canteen counter", new Vector3(-3.48f, -5.4f, -31.9f), "wood"), ("shelf", new Vector3(7.3f, -5.4f, -47.02f), ""), ("gatekeeper's booth", new Vector3(-16.85f, 3.3f, 52.75f), "wood") })
        {
            bool put = false; for (float d = 1.3f; d < 3.6f && !put; d += .15f) put = Put(at, d); foreach (var b in Breakable.All) if (!b.Broken && (b.Foot - h.Pos).sqrMagnitude < 9) b.gameObject.SetActive(false); h.Rest(); h.knocks = 0; h.knocked = ""; foreach (var x in Wait(.4f)) yield return x; float t0 = Time.time; bool pic = false; while (Time.time - t0 < 2.2f) { yield return Press(q => q.p.light = (int)((Time.time - t0) * 60) % 50 == 0); if (h.knocks > 0 && !pic) { pic = true; yield return new Pad(); yield return new Pad(); Shoot("knock_" + what.Replace(" ", "_").Replace("'", "")); } }
            Is(put && h.knocks > 0 && h.knocked.Contains(name), $"the wrench is stopped by the {what}", $"{h.knocks} times, by {h.knocked}");
        }
        // Nobody walks through a railing: the bandstand from inside and outside, the terrace, the stalls
        var c0 = new Vector3(0, 4.25f, 76.4f); int thru = 0; string holes = ""; for (int i = 0; i < 8; i++) foreach (bool outward in new[] { true, false })
        {
            if (i == 3) continue; var d = Quaternion.Euler(0, 45 + 45 * i, 0) * Vector3.forward; h.Rest(); h.Place(outward ? c0 + d * 2.2f + Vector3.up * .05f : new Vector3(c0.x, 3.35f, c0.z) + d * 4.7f, Quaternion.LookRotation(outward ? d : -d).eulerAngles.y); g.rig.yaw = h.transform.eulerAngles.y; g.rig.Snap(); for (int k = 0; k < 90; k++) yield return Press(q => q.p.move = Vector2.up);
            var v = h.Pos - c0; v.y = 0; if (outward ? v.magnitude > 3.55f : v.magnitude < 3.2f) { thru++; holes += $" side {i} {(outward ? "out" : "in")}"; }
        }
        Is(thru == 0, "the bandstand's railing holds from both sides", holes); h.Place(new Vector3(0, 4.3f, 76.4f), 200); g.rig.yaw = 200; g.rig.Snap(); foreach (var x in Wait(.5f)) yield return x; Shoot("railing");
        thru = 0; holes = ""; foreach (var (at, yaw, axis, edge) in new[] { (new Vector3(-8, 4.55f, 38.4f), 0f, 2, 39.7f), (new Vector3(8, 4.55f, 38.4f), 0f, 2, 39.7f), (new Vector3(11.4f, 4.55f, 34.0f), 90f, 0, 13.2f), (new Vector3(11.4f, 4.55f, 39.1f), 90f, 0, 13.2f), (new Vector3(20, 3.35f, 47), 270f, 0, 17.9f), (new Vector3(-16.4f, 3.35f, 58.5f), 270f, 0, 18.1f) })
        {
            h.Rest(); h.Place(at, yaw); g.rig.yaw = yaw; g.rig.Snap(); for (int k = 0; k < 120; k++) yield return Press(q => q.p.move = Vector2.up); float where = axis == 2 ? h.Pos.z : h.Pos.x; if (yaw == 270 ? (at.x < 0 ? where < -edge : where < edge) : where > edge) { thru++; holes += $" {at:0.0} to {h.Pos:0.0}"; }
        }
        Is(thru == 0, "railings of the terrace, the arcade and the harbor gate hold", holes);
        // A courier's shot hits the robot in between
        var post = (Courier)null; var other = (Small)null; foreach (var x in g.robots) { if (!post && x is Courier q) post = q; if (!other && x is Polisher) other = x; } var yard = new Vector3(0, 3.35f, 59); post.gameObject.SetActive(true); other.gameObject.SetActive(true); post.Return(); other.Return(); h.Rest(); h.Place(yard + Vector3.back * 5, 0); g.rig.yaw = 0; g.rig.Snap(); yield return new Pad(); post.Shift(yard + Vector3.forward * 5, 180); other.Shift(yard, 0); yield return new Pad(); float hp = other.health, mine = h.health;
        Canister.Shoot(post.canister, post, h, post.Pos + Vector3.up * 1.4f + Vector3.back * .6f, Vector3.back * Canister.Speed, 20); bool shown = false; for (float t = 0; t < 1.5f; t += Time.deltaTime) { yield return new Pad(); if (!shown && other.health < hp) { shown = true; Shoot("friendly_fire"); } } Is(other.health < hp && h.health == mine && other.awake, "a courier's shot hits the robot in its path, not the hero behind it", $"robot {hp} to {other.health}, hero {mine} to {h.health}");
    }

    /// Part 20: what robots leave behind, what is lost in a fall, and what two falls cost.
    IEnumerator<Pad> Purse()
    {
        var h = g.hero; if (scene == 1)
        {
            foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; Calm(); Is(Save.Now.bolts == 0, "nothing in the purse at the start"); int i = 0, p = -1, q = -1; foreach (var x in g.robots) { if (x is Polisher && x.Pos.y < 0) { if (p < 0) p = i; else if (q < 0) q = i; } i++; }
            Put(g.robots[p].Pos, 2); g.robots[p].Struck(999, 0, h.Pos, false, "plate"); foreach (var x in Wait(.9f)) yield return x; Shoot("bolts_fly"); foreach (var x in Wait(3)) yield return x; Is(Save.Now.bolts == Loot.Polisher && SaveText.Contains($"\"bolts\": {Loot.Polisher}"), "a broken polisher pays at once and it is saved", $"{Save.Now.bolts}"); Shoot("purse");
            int want = Save.Now.bolts + Loot.Worth(g.robots[q], true); Put(g.robots[q].Pos, 2); g.robots[q].Unbolt(); foreach (var x in Wait(6)) yield return x; Is(Save.Now.bolts == want, "pulling the bolt pays more", $"{Save.Now.bolts}, expected {want}"); h.health = 1; Calm(); Put(g.robots[p].Pos, 1.7f); while (g.state == Game.State.Play) yield return new Pad(); foreach (var x in Wait(2.4f)) yield return x; Shoot("fell_bolts"); Is(Save.Now.bolts == 0 && Save.Now.pile == want, "falling drops every bolt", $"{Save.Now.bolts} left, {Save.Now.pile} on the floor"); yield return Press(b => b.p.any = true); while (true) yield return new Pad();
        }
        if (scene == 2)
        {
            foreach (var x in Wait(.6f)) yield return x; int lay = Save.Now.pile; Calm(); Save.Now.bolts = 30; h.health = 1; Small foe = null; foreach (var x in g.robots) if (x is Polisher && x.Pos.y < 0) foe = x; Put(foe.Pos, 1.7f); while (g.state == Game.State.Play) yield return new Pad(); foreach (var x in Wait(2.7f)) yield return x; Is(Save.Now.pile == 30 + lay / 2 && Save.Now.bolts == 0, "a second fall leaves half of the old heap", $"{lay} lay there, 30 carried, {Save.Now.pile} now"); yield return Press(b => b.p.any = true); while (true) yield return new Pad();
        }
        foreach (var x in Wait(.6f)) yield return x; foreach (var x in g.robots) x.gameObject.SetActive(false); int n = Save.Now.pile; var at = new Vector3(Save.Now.px, Save.Now.py, Save.Now.pz); Put(at, 2); foreach (var x in Wait(1)) yield return x; Shoot("heap"); h.Place(at + Vector3.up * .05f, 0); foreach (var x in Wait(3)) yield return x; Is(Save.Now.bolts == n && Save.Now.pile == 0, "walking over the heap brings it back", $"{n} lay there, {Save.Now.bolts} now"); Save.Now.bolts = 45; foreach (var x in Clock()) yield return x; Shoot("clock_45"); yield return Press(b => b.p.more = true); yield return Press(b => b.p.more = true); foreach (var x in Wait(.2f)) yield return x; Is(Traits.Total == 1 && Save.Now.bolts == 5, "a level can't be bought without the bolts for it", $"{Traits.Total} levels, {Save.Now.bolts} bolts"); yield return Press(b => b.p.use = true); foreach (var x in Wait(.5f)) yield return x; foreach (var x in Clock()) yield return x; yield return Press(b => b.p.less = true); foreach (var x in Wait(.2f)) yield return x; Is(Traits.Total == 1 && Save.Now.bolts == 5, "a level from an earlier visit stays", $"{Traits.Total} levels, {Save.Now.bolts} bolts");
    }

    /// Takes a city bolt the way a player does.
    IEnumerable<Pad> Take(Spot s)
    {
        int had = Save.Now.bolts; Calm(); bool put = false; foreach (float d in new[] { .5f, .9f, 1.2f, 1.5f }) if (!put) put = Put(s.transform.position, d); foreach (var x in Wait(.3f)) yield return x; Shoot("bolt_" + s.title); bool seen = s.thing.activeInHierarchy, near = g.Near == s; yield return Press(b => b.p.use = true); foreach (var x in Wait(.3f)) yield return x;
        Is(put && seen && near && s.done && Save.Now.bolts == had + Loot.Find && !s.thing.activeSelf && SaveText.Contains(s.title), $"{s.title} can be seen, reached, taken and is saved", $"stood {put}, visible {seen}, offered {near}, bolts {had} to {Save.Now.bolts}");
    }
    IEnumerable<Pad> Clock(string title = "Canteen")
    {
        var c = Spot1("clock", title); foreach (var x in Wait(.2f)) yield return x; foreach (float d in new[] { 1.0f, .7f, 1.3f }) if (Put(c.transform.position, d)) break; foreach (var x in Wait(.3f)) yield return x; for (int i = 0; i < 40 && g.Near != c; i++) yield return new Pad(); yield return Press(b => b.p.use = true); foreach (var x in Wait(.5f)) yield return x;
        Is(g.state == Game.State.Clock, "the punch clock opens", $"state {g.state}, near {(g.Near ? g.Near.kind : "nothing")}");
    }

    IEnumerator<Pad> First()
    {
        var h = g.hero; var m = g.mason; if (scene == 1)
        {
            foreach (var x in Wait(1)) yield return x; Is(g.state == Game.State.Title && g.menu.Has("Begin") && !g.menu.Has("Continue") && SaveText == "", "title without a save offers Begin", g.menu.Picked); foreach (var x in Tour()) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1.5f)) yield return x;
            Is(g.state == Game.State.Play && SaveText != "" && h.Pos.z < -50 && h.health == 100, "Begin starts in the home", $"{g.state} at {h.Pos}"); int voices = Spot1("radio").GetComponents<AudioSource>().Length; Is(voices == 1, "one radio plays", voices + " sources");
            // Fall to a polisher by standing still
            Put(g.robots[0].Pos, 1.8f); while (g.state == Game.State.Play) yield return new Pad(); Is(g.state == Game.State.Lost && Save.Now.falls == 1, "a polisher can kill the hero, one fall counted", $"{g.state}, falls {Save.Now.falls}"); foreach (var x in Wait(2.2f)) yield return x; Shoot("fell_lab"); foreach (var x in Wait(.5f)) yield return x; yield return Press(b => b.p.any = true); while (true) yield return new Pad();
        }
        if (scene == 2)
        {
            foreach (var x in Wait(.5f)) yield return x; Is(g.state == Game.State.Play && !h.Dead && h.health == 100 && h.flasks == 3 && h.Pos.x < -11 && Asleep == g.robots.Length && Save.Now.falls == 1, "back in the home after the fall", $"{g.state}, health {h.health}, at {h.Pos}, {Asleep} polishers at work, falls {Save.Now.falls}");
            var hatch = Spot1("hatch"); h.Place(hatch.transform.position - hatch.transform.forward * .3f + Vector3.up * .04f, hatch.transform.eulerAngles.y); g.rig.yaw = hatch.transform.eulerAngles.y; foreach (var x in Wait(.3f)) yield return x; Is(g.Near == hatch, "the hatch is offered"); yield return Press(b => b.p.use = true); foreach (var x in Wait(5)) yield return x; Is(hatch.done && !h.Busy && SaveText.Contains(hatch.title), "the hatch opens and the hero is free again", $"done {hatch.done}, busy {h.Busy}");
            foreach (var s in g.spots) if (s.kind == "bolt" && s.transform.position.y < 0) foreach (var x in Take(s)) yield return x;
            foreach (var s in g.spots) if (s.kind == "note" && s.transform.position.y < 0) { Calm(); foreach (float d in new[] { .8f, 1.2f, 1.6f }) if (Put(new Vector3(s.transform.position.x, -5.4f, s.transform.position.z), d)) { for (int i = 0; i < 15; i++) yield return new Pad(); if (g.Near == s) break; } Is(g.Near == s, $"note \"{s.title}\" can be reached", $"from {h.Pos}"); yield return Press(b => b.p.use = true); foreach (var x in Wait(.3f)) yield return x; Shoot("read_" + s.title.Replace(" ", "_")); yield return Press(b => b.p.use = true); }
            // One broken, one pulled, one hurt: only the hurt one is mended by clocking in, the others stay down
            Calm(); g.robots[0].Struck(999, 0, h.Pos, false, "plate"); g.robots[1].Unbolt(); g.robots[2].Struck(20, 0, h.Pos, false, "plate"); foreach (var x in Wait(3)) yield return x; h.health = 40; h.flasks = 0; g.robots[3].Return(); int before = Asleep; int had = Save.Now.bolts; foreach (var x in Clock()) yield return x;
            Is(Asleep == g.robots.Length - 2 && g.robots[0].Gone && g.robots[1].Gone && g.robots[2].health == g.robots[2].maxHealth, "broken robots stay down after clocking in", $"{before} before, {Asleep} after"); Is(h.health == 100 && h.flasks == 3 && Save.Now.place == 1, "clocking in heals, refills and saves the place", $"health {h.health}, tonics {h.flasks}, place {Save.Now.place}");
            for (int i = 0; i < Traits.Count; i++)
            {
                yield return Press(b => b.p.more = true); foreach (var x in Wait(.1f)) yield return x; Shoot("card_" + Traits.Names[i]); bool inn = Save.Now.fitted[i] == 1 && Save.Now.bolts == had - Traits.Cost(0) && Traits.Total == 1 && h.maxHealth == 104 && h.health == 104; string got = $"fitted {string.Join(" ", Save.Now.fitted)}, free {Save.Now.bolts}, health {h.health}, stamina {h.stamina}, damage x{Traits.Damage}, sprint {Traits.Sprint}";
                yield return Press(b => b.p.less = true); foreach (var x in Wait(.1f)) yield return x; Is(inn && Save.Now.fitted[i] == 0 && Save.Now.bolts == had && h.maxHealth == 100 && h.health == 100, $"a level in {Traits.Names[i]} can be bought and given back", got); yield return Press(b => b.p.less = true); Is(Save.Now.bolts == had, "nothing to give back at level 0"); if (i < 3) yield return Press(b => b.p.down = true);
            }
            yield return Press(b => b.p.more = true); yield return Press(b => b.p.use = true); foreach (var x in Wait(.5f)) yield return x; Is(g.state == Game.State.Play && Traits.Fitted[3] == 1, "the card closes with one level in Intellect", $"{g.state}");
            // The jolt
            var q = g.robots[2]; Put(q.Pos, 1.9f); h.coil = 0; h.locked = true; foreach (var x in Wait(.1f)) yield return x; float was = q.health; yield return Press(b => b.p.jolt = true); foreach (var x in Wait(.2f)) yield return x; Is(q.health == was, "no jolt with an empty coil"); for (int i = 0; i < 90 && h.coil <= 0; i++) yield return Press(b => b.p.light = i % 30 == 0); Is(h.coil > 0, "landed hits charge the coil", $"coil {h.coil}");
            Calm(); foreach (var x in Wait(1)) yield return x; Put(q.Pos, 1.9f); h.coil = 100; h.Rest(); was = q.health; yield return Press(b => b.p.jolt = true); for (int i = 0; i < 12; i++) yield return new Pad(); Shoot("jolt"); foreach (var x in Wait(.6f)) yield return x; Is(h.coil < 30 && q.health < was && q.awake, "the jolt hits a polisher and empties the coil", $"coil {h.coil}, polisher {was} to {q.health}"); foreach (var x in Wait(1.5f)) yield return x; Is(!h.Busy || h.cur != null && h.cur.name != "parry", "the hero is free after the jolt", h.cur != null ? h.cur.name : "");
            // Fall to the Mason by standing in front of it
            h.Rest(); h.Place(new Vector3(0, .05f, -7), 0); g.rig.yaw = 0; g.rig.Snap(); while (g.state == Game.State.Play) yield return Press(b => b.p.move = m.awake ? Vector2.zero : Vector2.up); Is(g.state == Game.State.Lost && Save.Now.falls == 2, "the Mason can kill the hero in the story", $"{g.state}, falls {Save.Now.falls}"); foreach (var x in Wait(2.5f)) yield return x; yield return Press(b => b.p.any = true); while (true) yield return new Pad();
        }
        if (scene == 3)
        {
            var c = Spot1("clock"); foreach (var x in Wait(.5f)) yield return x; Is(g.state == Game.State.Play && Vector3.Distance(h.Pos, c.transform.position) < 2 && h.health == 104 && !m.awake && Asleep == g.robots.Length && Save.Now.bolts == 0 && Save.Now.pile > 0 && Traits.Fitted[3] == 1, "back at the clock after the Mason, the level kept and the bolts left behind", $"{g.state} at {h.Pos}, health {h.health}, {Asleep} polishers, free {Save.Now.bolts}, left behind {Save.Now.pile}, fitted {string.Join(" ", Traits.Fitted)}"); Shoot("back_at_clock"); bool hidden = true; foreach (var s in g.spots) if ((s.kind == "bolt" || s.kind == "hatch") && s.transform.position.y < 0 && s.thing.activeSelf) hidden = false; Is(hidden, "taken bolts and the open hatch stay that way");
            int left = Save.Now.pile; h.Place(new Vector3(Save.Now.px + 2.4f, .05f, Save.Now.pz), 270); g.rig.yaw = 270; g.rig.Snap(); foreach (var x in Wait(.8f)) yield return x; Shoot("lost_bolts"); h.Place(new Vector3(Save.Now.px, .05f, Save.Now.pz), 270); foreach (var x in Wait(2.5f)) { h.health = h.maxHealth; yield return x; } Is(Save.Now.bolts == left && Save.Now.pile == 0, "the lost bolts can be picked up again", $"{left} lay there, {Save.Now.bolts} now");
            // Win for real, but without being allowed to fall
            h.Place(new Vector3(0, .05f, -7), 0); g.rig.yaw = 0; g.rig.Snap(); while (g.state == Game.State.Play) { h.health = h.maxHealth; h.flasks = 3; fighting = true; yield return new Pad(); } Is(g.state == Game.State.Won && Save.Now.bolts == left + Loot.Mason && SaveText.Contains("Mason"), "the Mason leaves its bolts and that is saved", $"{g.state}, free {Save.Now.bolts}"); foreach (var x in Wait(4)) yield return x; Shoot("won_story"); foreach (var x in Wait(7)) yield return x; Is(g.state == Game.State.Play && m.Gone && g.gate.position.y > 2.5f, "after the card the story goes on and the gate is open", $"{g.state}, gate at {g.gate.position.y:0.0}"); h.health = 1; g.Again(false); while (true) yield return new Pad();
        }
        foreach (var x in Wait(1)) yield return x; Is(g.state == Game.State.Play && m.Gone && g.gate.position.y > 2.5f && Save.Now.bolts >= Loot.Mason && Traits.Fitted[3] == 1 && h.health == 104 && Vector3.Distance(h.Pos, Spot1("clock", "Canteen").transform.position) < 2, "starting again: at the canteen clock, the Mason stays down, everything kept", $"{g.state} at {h.Pos}, gone {m.Gone}, free {Save.Now.bolts}"); foreach (var x in Clock()) yield return x; int rich = Save.Now.bolts; yield return Press(b => b.p.more = true); foreach (var x in Wait(.2f)) yield return x; Is(Save.Now.fitted[0] == 1 && Save.Now.bolts == rich - Traits.Cost(1), "the second level costs more", $"fitted {string.Join(" ", Save.Now.fitted)}"); yield return Press(b => b.p.use = true); foreach (var x in Wait(.5f)) yield return x;
        // Past the fallen Mason and out through the gate
        h.Rest(); h.Place(new Vector3(0, .05f, -9), 0); g.rig.yaw = 0; g.rig.Snap(); foreach (var x in Wait(1)) yield return x; Shoot("mason_down"); h.Place(new Vector3(2.5f, .05f, 2), 0); foreach (var x in Wait(2)) yield return x; Is(!m.awake && g.state == Game.State.Play && !g.Near, "the fallen Mason stays quiet with the hero beside it", $"awake {m.awake}"); Shoot("mason_beside"); h.Place(new Vector3(0, .05f, 10), 0); for (int i = 0; i < 90; i++) yield return Press(b => b.p.move = Vector2.up); Is(h.Pos.z > 13, "the hero walks out through the gate", $"at {h.Pos}"); Shoot("gate_out");
        foreach (var s in g.spots) if (s.kind == "note" && s.transform.position.y > 0) { foreach (float d in new[] { .8f, 1.2f, 1.6f }) if (Put(new Vector3(s.transform.position.x, s.transform.position.y < 4.2f ? 3.3f : 4.5f, s.transform.position.z), d)) { for (int i = 0; i < 15; i++) yield return new Pad(); if (g.Near == s) break; } Is(g.Near == s, $"note \"{s.title}\" can be reached", $"from {h.Pos}"); yield return Press(b => b.p.use = true); foreach (var x in Wait(.3f)) yield return x; Shoot("read_" + s.title.Replace(" ", "_")); yield return Press(b => b.p.use = true); }
        foreach (var s in g.spots) if (s.title == "CityBolt_square") foreach (var x in Take(s)) yield return x;
        foreach (var x in Clock("Tram stop")) yield return x; Is(Save.Now.place == 2, "the tram stop is saved as the place", $"place {Save.Now.place}"); yield return Press(b => b.p.use = true); foreach (var x in Wait(.5f)) yield return x; Shoot("tram_clock"); log.AppendLine("save: " + SaveText.Replace("\n", " "));
    }

    IEnumerator<Pad> Continue()
    {
        string before = SaveText; foreach (var x in Wait(1)) yield return x; Is(g.state == Game.State.Title && g.menu.Has("Continue") && g.menu.Has("New game"), "title with a save offers Continue and New game", g.menu.Picked); Shoot("title_continue"); foreach (var x in Pick("Continue")) yield return x; foreach (var x in Wait(.5f)) yield return x; var c = Spot1("clock", "Tram stop"); Shoot("continue_tram");
        Is(g.state == Game.State.Play && Vector3.Distance(g.hero.Pos, c.transform.position) < 2 && Traits.Fitted[0] == 1 && Traits.Fitted[3] == 1 && Save.Now.bolts > 200 && g.hero.health == 108 && g.mason.Gone && SaveText == before, "Continue after quitting: clock, bolts and stats as left", $"{g.state} at {g.hero.Pos}, fitted {string.Join(" ", Traits.Fitted)}, free {Save.Now.bolts}, health {g.hero.health}"); int voices = Spot1("radio").GetComponents<AudioSource>().Length; Is(voices == 1, "one radio plays", voices + " sources");
    }
    IEnumerator<Pad> Alone()
    {
        if (scene == 2)
        {
            foreach (var x in Wait(1)) yield return x; Is(g.state == Game.State.Title && g.menu.Has("Continue"), "Title screen from the pause menu", $"{g.state}"); foreach (var x in Pick("Continue")) yield return x; foreach (var x in Wait(.5f)) yield return x; Is(g.state == Game.State.Play && g.lab.activeInHierarchy && Vector3.Distance(g.hero.Pos, Spot1("clock", "Tram stop").transform.position) < 2 && Traits.Total == 2, "from there the story goes on with its bolts", $"{g.state} at {g.hero.Pos}, bolts {Traits.Total}"); yield break;
        }
        string before = SaveText; foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Straight to the Mason")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; Is(g.state == Game.State.Play && Traits.Total == 0 && h.maxHealth == 100 && h.health == 100 && !Traits.Jolt && h.Pos.z > -10 && !g.lab.activeInHierarchy && !g.mason.Gone && g.mason.health == g.mason.maxHealth && g.gate.position.y < .5f, "Straight to the Mason: no bolts, no lab, the Mason at work", $"{g.state} at {h.Pos}, bolts {Traits.Total}, health {h.health}"); Shoot("alone");
        while (g.state == Game.State.Play) { h.health = h.maxHealth; h.flasks = 3; fighting = true; yield return new Pad(); } foreach (var x in Wait(1)) yield return x; Is(g.state == Game.State.Won && SaveText == before, "winning alone leaves the story's save untouched", $"{g.state}"); foreach (var x in Wait(16)) yield return x; yield return Press(b => b.p.pause = true); yield return new Pad(); Is(g.state == Game.State.Paused && g.menu.Title == "Paused" && Time.timeScale == 0, "the pause menu opens", $"{g.state}, {g.menu.Title}"); Shoot("menu_pause"); for (int i = 0; i < 12; i++) yield return new Pad(); foreach (var x in Pick("Controls")) yield return x; Is(g.menu.Title == "Controls", "the controls page opens", g.menu.Title); Shoot("menu_controls"); yield return Press(b => b.p.back = true); yield return new Pad(); foreach (var x in Pick("Title screen")) yield return x; while (true) yield return new Pad();
    }
    IEnumerator<Pad> Anew()
    {
        foreach (var x in Wait(1)) yield return x; string was = SaveText; foreach (var x in Pick("New game")) yield return x; Is(g.menu.Title == "New game" && g.menu.Picked == "Keep my game" && SaveText == was, "New game asks first", g.menu.Title); Shoot("menu_new_game"); foreach (var x in Pick("Start over")) yield return x; Is(File.Exists(Path.Combine(outDir, "save.json.before")), "the old save is kept beside the new one"); foreach (var x in Wait(2)) yield return x; bool there = true; foreach (var s in g.spots) if ((s.kind == "bolt" || s.kind == "hatch") && (!s.thing.activeSelf || s.done)) there = false;
        Is(g.state == Game.State.Play && g.hero.Pos.x < -11 && Save.Now.place == 0 && Save.Now.bolts == 0 && Traits.Total == 0 && g.hero.maxHealth == 100, "New game starts from nothing", $"{g.state} at {g.hero.Pos}, bolts {Save.Now.bolts}, fitted {string.Join(" ", Traits.Fitted)}, health {g.hero.maxHealth}"); Is(there, "New game puts the hatch and the bolts back"); Is(!g.mason.Gone && g.mason.health == g.mason.maxHealth && g.gate.position.y < .5f, "New game: the Mason is back at work and the gate is shut");
    }

    /// Started with an unreadable save in the folder.
    IEnumerator<Pad> Broken()
    {
        foreach (var x in Wait(1)) yield return x; int kept = Directory.GetFiles(outDir, "save.json.unread-*").Length; Is(g.state == Game.State.Title && g.menu.Has("Begin") && kept == 1, "a save that can't be read is put aside, the title offers Begin", $"{kept} kept"); foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; Is(g.state == Game.State.Play && SaveText.Contains("version"), "and a new one is written");
        // The clock says why it won't open while a robot is after the hero
        Calm(); var c = Spot1("clock"); Small near = null; foreach (var x in g.robots) if (!near || Vector3.Distance(x.Pos, c.transform.position) < Vector3.Distance(near.Pos, c.transform.position)) near = x; foreach (float d in new[] { 1.0f, .7f, 1.3f }) if (Put(c.transform.position, d)) break; near.Wake(); bool busy = false; for (float t = 0; t < 15 && !busy; t += Time.deltaTime) { g.hero.health = g.hero.maxHealth; yield return new Pad(); busy = Shown("Not while a robot"); } foreach (var x in Wait(.2f)) yield return x; Shoot("clock_busy"); Is(busy, "the clock says why it stays shut", $"robot {Vector3.Distance(near.Pos, g.hero.Pos):0.0} m away, near {(g.Near ? g.Near.kind : "nothing")}");
    }

    /// Part 9: stands the hero with the back, then the side, against walls, then lets him push into them, and turns the camera a full circle at three heights. No wall may come between his head and the camera.
    IEnumerator<Pad> Walls()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; foreach (var x in g.robots) x.gameObject.SetActive(false); float wide = g.hero.GetComponent<CharacterController>().radius;
        foreach (var (name, from, dir) in new[] { ("shop_58", new Vector3(21, 3.35f, 58.3f), Vector3.right), ("shop_56", new Vector3(21, 3.35f, 56.5f), Vector3.right), ("gallery", new Vector3(0, -5.35f, -43), Vector3.right), ("gallery_w", new Vector3(0, -5.35f, -47), Vector3.left), ("corridor", new Vector3(-7.5f, -5.35f, -53.95f), Vector3.forward), ("home", new Vector3(-14.4f, -5.35f, -54.5f), Vector3.back), ("home_w", new Vector3(-14.4f, -5.35f, -54.5f), Vector3.left) })
        {
            if (!Physics.Raycast(from + Vector3.up, dir, out var wall, 12, 1 << 6)) { Is(false, $"a wall at {name}"); continue; } var n = wall.normal; n.y = 0; n.Normalize(); var at = wall.point + n * (wide + .01f); at.y = from.y;
            foreach (var how in new[] { "back", "side", "push" })
            {
                int looks = 0, shut = 0, clip = 0; float leap = 0, leapYaw = 0, leapPitch = 0, leapFrom = 0, leapTo = 0, near = 99, nearYaw = 0, nearPitch = 0; string first = ""; int leaps = 0; float face = Mathf.Atan2(n.x, n.z) * Mathf.Rad2Deg + (how == "side" ? 90 : 0);
                foreach (float pitch in new[] { 10f, -20, 40 })
                {
                    g.hero.Place(at, face); g.rig.yaw = face; g.rig.pitch = pitch; g.rig.Snap(); for (int i = 0; i < 40; i++) yield return Lean(how, n, 0); var eye = Rig.Eye; float away = Vector3.Distance(eye, Head);
                    for (int i = 0; i < 120; i++)
                    {
                        yield return Lean(how, n, 3); g.rig.pitch = pitch; looks++; var e = Rig.Eye; float d = Vector3.Distance(e, Head), j = Vector3.Distance(e, eye); if (j > .5f) leaps++; if (j > leap) { leap = j; leapYaw = g.rig.yaw; leapPitch = pitch; leapFrom = away; leapTo = d; } if (d < near) { near = d; nearYaw = g.rig.yaw; nearPitch = pitch; }
                        if (Physics.CheckSphere(e, g.rig.cam.nearClipPlane, 1 << 6)) clip++; var wide1 = g.rig.transform.right * .45f; if (Physics.Linecast(Head, e, out var hit, 1 << 6) && Physics.Linecast(Head + wide1, e + wide1, 1 << 6) && Physics.Linecast(Head - wide1, e - wide1, 1 << 6)) { shut++; if (first == "") { first = $"{hit.collider.name} at yaw {g.rig.yaw % 360:0}, pitch {pitch}, camera {e}"; Shoot($"wall_{name}_{how}_behind"); } } eye = e; away = d;
                    }
                }
                Is(shut == 0, $"{name} {how}: no wall between head and camera", $"{shut} of {looks} looks, hero at {g.hero.Pos}{(first == "" ? "" : ", first " + first)}"); Is(leap <= .5f, $"{name} {how}: no jump", $"largest {leap:0.00} m in a frame at yaw {leapYaw % 360:0}, pitch {leapPitch}, from {leapFrom:0.00} to {leapTo:0.00} m away, {leaps} over 0.5 m"); log.AppendLine($"     nearest {near:0.00} m from the head, at yaw {nearYaw % 360:0}, pitch {nearPitch}; {clip} looks with a wall inside the near plane's reach");
                g.hero.Place(at, face); g.rig.yaw = nearYaw; g.rig.pitch = nearPitch; for (int i = 0; i < 40; i++) yield return Lean(how, n, 0); Shoot($"wall_{name}_{how}_near");
            }
        }
    }
    /// Walks along the wall into every rubble pile the route passes, from both sides: the hero must slide past it. Yaw is the way to the wall.
    IEnumerator<Pad> Trap()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; foreach (var x in g.robots) x.gameObject.SetActive(false); float wide = g.hero.GetComponent<CharacterController>().radius;
        foreach (var (name, pile, yaw) in new[] { ("arcade_50", new Vector3(22.1f, 3.3f, 50.2f), 90f), ("arcade_59", new Vector3(22.1f, 3.3f, 59), 90f), ("terrace_w", new Vector3(-8.2f, 4.5f, 35.2f), 180f), ("terrace_e", new Vector3(9.8f, 4.5f, 35), 180f), ("corner_e", new Vector3(21.4f, 3.3f, 35.6f), 90f), ("corner_s", new Vector3(21.4f, 3.3f, 35.6f), 180f), ("tram", new Vector3(29.2f, 3.3f, 76.9f), 180f) })
        {
            var to = Quaternion.Euler(0, yaw, 0) * Vector3.forward;
            foreach (int side in new[] { 1, -1 }) foreach (string lane in new[] { "wall", "middle", "slant" })
            {
                var go = Vector3.Cross(Vector3.up, to) * side; Vector3 at = default; bool room = false; string what = $"{name} heading {Mathf.Atan2(go.x, go.z) * Mathf.Rad2Deg:0}, {lane}";
                for (float back = 3.4f; back > 1 && !room; back -= .2f) { var p = pile - go * back + Vector3.up * 1.4f; if (!Physics.Raycast(p, to, out var w, 4, 1 << 6)) continue; at = p + to * Mathf.Max(0, lane == "wall" ? w.distance - wide - .06f : lane == "slant" ? 0 : (w.distance - wide) * .5f); if (!Physics.Raycast(at, Vector3.down, out var f, 2.5f, 1 << 6)) continue; at.y = f.point.y + .05f; room = !Physics.CheckCapsule(at + Vector3.up * (wide + .1f), at + Vector3.up * 1.4f, wide, 1 << 6) && Physics.SphereCast(at + Vector3.up * .6f, .25f, go, out var first, 4, 1 << 6) && first.collider.bounds.Contains(new Vector3(pile.x, first.collider.bounds.center.y, pile.z)); }
                if (!room) { log.AppendLine($"     {what}: no room to start, something else stands there"); continue; }
                var dir = lane == "slant" ? (go + to * .5f).normalized : go; float head = Mathf.Atan2(dir.x, dir.z) * Mathf.Rad2Deg; g.hero.Place(at, head); g.rig.yaw = head; g.rig.pitch = 10; g.rig.Snap(); yield return new Pad(); var from = g.hero.Pos; float still = 0, longest = 0; var last = from; float past = -9;
                for (float t = 0; t < 3.2f && past < 2; t += Time.deltaTime) { yield return new Pad { move = Vector2.up }; var q = g.hero.Pos; if ((q - last).magnitude < .2f * Time.deltaTime) still += Time.deltaTime; else still = 0; longest = Mathf.Max(longest, still); last = q; past = Mathf.Max(past, Vector3.Dot(q - pile, go)); }
                string by = ""; if (past < 1.2f) foreach (var c in Physics.OverlapCapsule(last + Vector3.up * .6f, last + Vector3.up * 1.4f, wide + .12f, 1 << 6)) by += $" {c.name} at {c.bounds.center} size {c.bounds.size};";
                string how = $"from {from} to {last}, {past:0.00} m past the middle, stood still {longest:0.00} s{(by == "" ? "" : ", against" + by)}"; if (past >= 1.2f) { Is(true, $"{what}: slides past", how); continue; } Shoot("trap_" + what.Replace(" ", "_").Replace(",", ""));
                // Stopped: that is only a trap if the hero can't walk away from there
                int ways = 0; var stop = g.hero.Pos; for (int a = 0; a < 360; a += 15) { g.hero.Place(stop + Vector3.up * .03f, a); g.rig.yaw = a; g.rig.Snap(); yield return new Pad(); for (float t = 0; t < 1; t += Time.deltaTime) yield return new Pad { move = Vector2.up }; var gone = g.hero.Pos - stop; gone.y = 0; if (gone.magnitude > 1) ways++; }
                Is(ways >= 6 && (lane == "slant" || name.StartsWith("corner")), $"{what}: stopped, {ways} of 24 directions lead away", how);
            }
        }
    }
    /// The jolt again and again: how many hits and robots it takes until the coil is full, and whether it fires every time.
    IEnumerator<Pad> Jolts()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; var q = g.robots[0]; for (int i = 0; i < g.robots.Length; i++) if (i != 0) g.robots[i].gameObject.SetActive(false);
        new[] { 2, 0, 1, 2 }.CopyTo(Traits.Fitted, 0); h.Rest(); h.coil = 100; h.locked = true;
        for (int round = 1; round <= 4; round++)
        {
            q.Return(); foreach (var x in Wait(.3f)) yield return x; Put(q.Pos, 1.9f); foreach (var x in Wait(.2f)) yield return x; float was = q.health, full = h.coil; yield return Press(b => b.p.jolt = true); for (int k = 0; k < 9; k++) { foreach (var x in Wait(.09f)) yield return x; if (round == 2) { Shoot($"jolt_{k}"); From($"jolt_side_{k}", h.Pos + h.transform.right * 2.9f + Vector3.up * 1.5f, h.Pos + Vector3.up * 1.15f); } } Is(full >= 100 && q.health < was, $"jolt {round} fires", $"coil {full} before, {h.coil} after, polisher {was} to {q.health}"); foreach (var x in Wait(1)) yield return x;
            h.coil = 0; q.Return(); int hits = 0, robots = 0; float last = 0, clock = 0; while (h.coil < 100 && clock < 90)
            {
                clock += Time.deltaTime; h.health = h.maxHealth; h.stamina = Traits.Stamina; if (h.coil > last + 3) hits++; if (round == 1 && last < 50 && h.coil >= 50) Shoot("ring_half"); last = h.coil; if (q.Ending) { robots++; foreach (var x in Wait(.5f)) yield return x; q.Return(); foreach (var x in Wait(.2f)) yield return x; Put(q.Pos, 1.9f); continue; }
                var to = q.Pos - h.Pos; to.y = 0; var l = Quaternion.Inverse(Quaternion.Euler(0, g.rig.yaw, 0)) * to.normalized; int now = (int)(clock * 60); yield return Press(b => { b.p.light = now % 20 == 0; if (to.magnitude > 1.8f) b.p.move = new Vector2(l.x, l.z); });
            }
            if (round == 1) { foreach (var x in Wait(.7f)) yield return x; Shoot("ring_full"); h.coil = 30; yield return Press(b => b.p.jolt = true); foreach (var x in Wait(.1f)) yield return x; Shoot("ring_early"); Is(h.coil >= 30 && h.Dud > 0, "too early: nothing spent, the ring shakes", $"coil {h.coil}"); h.coil = 0; foreach (var x in Wait(4)) yield return x; Is(h.coil > 5, "the coil fills by itself", $"{h.coil:0.0} after 4 s"); h.coil = 100; }
            Is(h.coil >= 100, $"the coil fills again after jolt {round}", $"{hits} landed light hits and counters, {robots} polishers beaten on the way, {clock:0} s, coil {h.coil}");
        }
    }
    void From(string n, Vector3 from, Vector3 to) { var c = g.rig.cam.transform; var a = c.position; var q = c.rotation; c.position = from; c.LookAt(to); Bare(n); c.SetPositionAndRotation(a, q); }
    /// The hero on the floor at a place, looking at another one.
    void Stand(Vector3 at, Vector3 to, float pitch = 8) { var d = to - at; float yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; if (Physics.Raycast(at + Vector3.up * 1.5f, Vector3.down, out var hit, 5, 1 << 6)) at.y = hit.point.y + .04f; g.hero.Place(at, yaw); g.rig.yaw = yaw; g.rig.pitch = pitch; g.rig.Snap(); }
    /// Pictures of the drummer's moves from the player's view, the side and above, then of the square's three groups.
    IEnumerator<Pad> Drums()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; Drummer q = null; foreach (var x in g.robots) { if (!q && x is Drummer y) q = y; } foreach (var x in Wait(14)) yield return x;
        // The groups as the player meets them, still at their rounds
        Save.Now.Add("first drummer"); Save.Now.Add("first courier");
        foreach (var v in new (string n, Vector3 at, Vector3 to)[] { ("square_entrance", new Vector3(13.2f, 3.3f, 72.6f), new Vector3(1, 3.3f, 62)), ("square_crate", new Vector3(-11.6f, 3.3f, 62.6f), new Vector3(-15.3f, 3.3f, 61.7f)), ("square_bandstand", new Vector3(8.5f, 3.3f, 79), new Vector3(.9f, 4.3f, 75)), ("square_drummer", new Vector3(8, 3.3f, 61), new Vector3(-1.5f, 3.3f, 57.5f)), ("square_harbor_gate", new Vector3(-6.2f, 3.3f, 63.4f), new Vector3(-14, 3.3f, 60.6f)), ("square_way_back", new Vector3(-2, 3.3f, 53), new Vector3(-3, 3.3f, 45)) })
        {
            foreach (var x in g.robots) x.Return(); Stand(v.at, v.to); foreach (var x in Wait(.7f)) yield return x; Shoot(v.n); string near = ""; foreach (var x in g.robots) if (x.Pos.z > 41 && Vector3.Distance(x.Pos, h.Pos) < 22) near += $" {x.Called} {Vector3.Distance(x.Pos, h.Pos):0} m{(x.awake ? " awake" : "")},"; log.AppendLine($"     {v.n}:{near}"); if (v.n == "square_entrance") From("square_from_above", new Vector3(13, 11, 77), new Vector3(-2, 3.3f, 60));
        }
        // The crate and bolt without anybody in front of them
        foreach (var x in g.robots) { x.Return(); x.gameObject.SetActive(false); } Spot cb = null; foreach (var s in g.spots) if (s.kind == "bolt" && s.transform.position.x < -10) cb = s; if (cb) { var c0 = cb.transform.position; Stand(c0 + new Vector3(4.5f, 0, -3), c0); foreach (var x in Wait(.6f)) yield return x; for (int i = 0; i < 3; i++) { From($"crate_{i}", c0 + Quaternion.Euler(0, 65 + i * 35, 0) * Vector3.forward * 2.8f + Vector3.up * 1.5f, c0 + Vector3.up * .45f); foreach (var x in Wait(.35f)) yield return x; } }
        foreach (var x in g.robots) { x.gameObject.SetActive(x == q); x.Return(); x.gameObject.SetActive(x == q); } var home = q.Pos; var seen = new HashSet<string>();
        Stand(home + new Vector3(0, 0, -14), home); foreach (var x in Wait(.5f)) yield return x; From("work_front", q.Pos + q.transform.forward * 2.9f + Vector3.up * 1.4f, q.Pos + Vector3.up * .95f); From("work_side", q.Pos + q.transform.right * 2.9f + Vector3.up * 1.4f, q.Pos + Vector3.up * .95f); From("work_back", q.Pos - q.transform.forward * 2.9f + Vector3.up * 1.4f, q.Pos + Vector3.up * .95f);
        void Near(float d) { Stand(q.Pos + q.transform.forward * d, q.Pos, 12); } Near(4.4f); q.Wake(false); yield return Press(b => b.p.lockOn = !h.locked); float clock = 0;
        bool All() { foreach (var k in new[] { "raised", "boom", "wave1", "wave2", "swing", "back" }) if (!seen.Contains(k)) return false; return true; }
        while (clock < 90 && !All())
        {
            clock += Time.deltaTime; h.health = h.maxHealth; h.stamina = Traits.Stamina; if (q.Dead) break; var c = q.cur; if (!q.Attacking && Vector3.Distance(h.Pos, q.Pos) is var far && (far < 1.5f || far > 5.5f)) Near(clock % 20 < 10 ? 4.2f : 2);
            string k = null; if (q.Attacking && c != null) k = c.name == "boom" ? q.t > 1.3f && q.t < 1.5f ? "raised" : q.t > c.impact && q.t < c.impact + .08f ? "boom" : q.t > c.impact + .25f && q.t < c.impact + .33f ? "wave1" : q.t > c.impact + .5f && q.t < c.impact + .58f ? "wave2" : null : q.t > c.active[0] + .05f && q.t < c.active[1] ? c.name : null;
            if (k != null && seen.Add(k)) { var d = h.Pos - q.Pos; d.y = 0; d.Normalize(); var side = Vector3.Cross(Vector3.up, d); bool wide = k.StartsWith("wave") || k == "boom"; Shoot(k + "_player"); From(k + "_side", q.Pos + side * (wide ? 8 : 3.4f) + d * (wide ? 2 : .8f) + Vector3.up * (wide ? 3.2f : 1.5f), q.Pos + d * (wide ? 2 : .6f) + Vector3.up * (wide ? .4f : 1)); if (wide) From(k + "_above", q.Pos + Vector3.up * 13 + d * .5f - d * 3, q.Pos); }
            yield return new Pad();
        }
        foreach (var k in new[] { "raised", "boom", "wave1", "wave2", "swing", "back" }) Is(seen.Contains(k), $"the drummer shows {k}"); foreach (var x in Wait(1.5f)) yield return x;
        // Buckled, its bolt pulled, and broken
        h.Rest(); q.Return(); Near(1.9f); q.Wake(false); foreach (var x in Wait(1.2f)) yield return x; Near(1.9f); q.Struck(1, 900, q.Pos + Vector3.up, true, "test"); foreach (var x in Wait(1.3f)) { h.health = h.maxHealth; yield return x; } Is(q.Loose, "the drummer buckles"); From("buckled", q.Pos + q.transform.forward * 2 + q.transform.right * 2.4f + Vector3.up * 1.3f, q.Pos + Vector3.up * .7f);
        Near(1.7f); yield return new Pad(); Is(h.CanUnbolt, "its bolt can be pulled"); yield return Press(b => b.p.use = true);
        for (int i = 0; i < 10; i++)
        {
            foreach (var x in Wait(.25f)) yield return x; var f = q.transform.forward; var r = q.transform.right; var chest = q.Bone("chest"); var hub = chest.position + chest.up * .30f + Vector3.ProjectOnPlane(f, chest.up).normalized * (Hub + .12f); var head = h.Along("weapon", .80f) - hub;
            log.AppendLine($"     pull {h.t:0.00} s: hero {Vector3.Distance(h.Pos, q.Pos):0.00} m away; wrench head from the bolt: {Vector3.Dot(head, f) * 100:0} cm in front, {Vector3.Dot(head, r) * 100:0} cm to its right, {head.y * 100:0} cm above"); From($"pulled_{i}", q.Pos + r * 3.2f + f * .8f + Vector3.up * 1.4f, q.Pos + f * .5f + Vector3.up * .8f); if (i < 5) { From($"hub_{i}_side", hub + r * 1.5f + f * .25f + Vector3.up * .15f, hub + f * .2f); From($"hub_{i}_above", hub + Vector3.up * 1.6f + f * .5f + r * .02f, hub + f * .2f); }
        } foreach (var x in Wait(1)) yield return x; From("pulled_lies", q.Pos + q.transform.right * 2.6f + q.transform.forward * 1.6f + Vector3.up * 1.9f, q.Pos + Vector3.up * .3f); Is(q.Pulled && q.Gone, "pulled, and it stays down");
        h.Rest(); q.Return(); Near(1.9f); q.Wake(false); foreach (var x in Wait(1)) yield return x; q.Struck(9999, 0, q.Pos + Vector3.up, true, "test"); foreach (var x in Wait(.7f)) yield return x; From("falls", q.Pos + q.transform.right * 3 + Vector3.up * 1.4f, q.Pos + Vector3.up * .7f); foreach (var x in Wait(2)) yield return x; From("fallen", q.Pos + q.transform.right * 2.6f + q.transform.forward * 1.6f + Vector3.up * 1.9f, q.Pos + Vector3.up * .3f); Is(q.Gone, "broken, and it stays down");
    }
    /// How near the wrench gets to the bolt of each kind of robot while it is pulled.
    IEnumerator<Pad> Pulls()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(14)) yield return x; var h = g.hero; var kinds = new HashSet<string>();
        for (int k = g.robots.Length - 1; k >= 0; k--)
        {
            var q = g.robots[k]; if (q is Scuff || q.Pos.z < 45 || q.Pos.y > 3.6f || !kinds.Add(q.Called)) continue; foreach (var x in g.robots) x.gameObject.SetActive(x == q); var (up, front) = q is Drummer ? (.30f, .52f) : (.345f, .39f);
            q.Return(); h.Rest(); Stand(q.Pos + q.transform.forward * 1.9f, q.Pos, 12); q.Wake(false); foreach (var x in Wait(1.2f)) { h.health = h.maxHealth; yield return x; } Stand(q.Pos + q.transform.forward * 1.9f, q.Pos, 12); q.Struck(1, 900, q.Pos + Vector3.up, true, "test"); foreach (var x in Wait(1.3f)) yield return x; Stand(q.Pos + q.transform.forward * 1.7f, q.Pos, 12); yield return new Pad(); Is(h.CanUnbolt, $"the {q.Called}'s bolt can be pulled"); yield return Press(b => b.p.use = true);
            for (int i = 0; i < 4; i++) { foreach (var x in Wait(.25f)) yield return x; var f = q.transform.forward; var r = q.transform.right; var chest = q.Bone("chest"); var hub = chest.position + chest.up * up + Vector3.ProjectOnPlane(f, chest.up).normalized * front; var head = h.Along("weapon", .80f) - hub; log.AppendLine($"     {q.Called} {h.t:0.00} s: wrench head from the bolt: {Vector3.Dot(head, f) * 100:0} cm in front, {Vector3.Dot(head, r) * 100:0} cm towards the robot's {(Vector3.Dot(head, r) < 0 ? "left" : "right")}, {head.y * 100:0} cm above"); From($"{q.Called}_{i}_side", hub + r * 1.5f + f * .25f + Vector3.up * .15f, hub + f * .2f); From($"{q.Called}_{i}_above", hub + Vector3.up * 1.6f + f * .5f + r * .02f, hub + f * .2f); }
            foreach (var x in Wait(3)) yield return x; Is(q.Pulled && q.Gone, $"the {q.Called} stays down");
        }
    }
    const float Hub = .40f;
    /// The ring with its key beside the longest subtitle, for both kinds of controls, and a hint in the middle of a fight.
    IEnumerator<Pad> Words()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; var h = g.hero; new[] { 2, 0, 1, 2 }.CopyTo(Traits.Fitted, 0); float clock = 0; while (clock < 20 && !Shown("Twenty-four")) { clock += Time.deltaTime; yield return new Pad(); } h.coil = 100; foreach (var x in Wait(.8f)) yield return x; Is(Shown("Twenty-four") && Shown("Jolt"), "subtitle and key label together"); Shoot("ring_keys");
        for (int i = 0; i < 20; i++) yield return new Pad { usingPad = true }; Is(Shown("LT"), "the label names the controller's trigger"); Shoot("ring_controller"); foreach (var x in Wait(12)) yield return x;
        Drummer q = null; foreach (var x in g.robots) if (!q && x is Drummer y) q = y; foreach (var x in g.robots) if (x.Pos.z < 50 || x.Pos.z > 64) x.gameObject.SetActive(false); Stand(q.Pos + q.transform.forward * 4.2f, q.Pos, 12); q.Wake(); yield return Press(b => b.p.lockOn = true); var seen = new HashSet<string>(); clock = 0;
        while (clock < 20 && seen.Count < 2) { clock += Time.deltaTime; h.health = h.maxHealth; if (clock > .6f && seen.Add("start")) { Is(Shown("Three taps"), "the hint shows"); Shoot("hint_start"); } if (q.Attacking && q.cur.name == "boom" && q.t > q.cur.impact + .3f && seen.Add("wave")) { Shoot("hint_wave"); log.AppendLine($"     hint still there at the first wave: {Shown("Three taps")}, {clock:0.0} s after it woke"); } yield return new Pad(); }
    }
    /// Every note from 2, 5 and 10 m where the place allows it, unread, and once read.
    IEnumerator<Pad> Notes(Hero h)
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(8)) yield return x; foreach (var x in g.robots) x.gameObject.SetActive(false);
        foreach (var s in g.spots)
        {
            if (s.kind != "note" || !s.thing) continue; foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(true); h.Place(s.transform.position + Vector3.up * .05f, 0); foreach (var x in Wait(.2f)) yield return x; var at = s.thing.GetComponent<Renderer>().bounds.center; log.AppendLine($"     {s.title} at {at:0.0}, its spot at {s.transform.position:0.0}");
            foreach (var (read, d) in new[] { (false, 2f), (false, 5f), (false, 9f), (true, 2f) })
            {
                s.read = read; bool found = false; int noFloor = 0, tight = 0, hidden = 0; foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(true); Physics.SyncTransforms(); for (int i = 0; i < 48 && !found; i++) { var p = at + Quaternion.Euler(0, i * 7.5f, 0) * Vector3.forward * d; if (!Physics.Raycast(p + Vector3.up * .4f, Vector3.down, out var hit, 3, 1 << 6)) { noFloor++; continue; } p.y = hit.point.y + .04f; if (Physics.CheckCapsule(p + Vector3.up * .45f, p + Vector3.up * 1.4f, .36f, 1 << 6)) { tight++; continue; } if (Physics.Linecast(p + Vector3.up * 1.6f, at + (p - at).normalized * .3f + Vector3.up * .2f, 1 << 6)) { hidden++; continue; } Stand(p, at, 10); var e = g.rig.cam.transform.position; if (Physics.Linecast(e, at + (e - at).normalized * .3f + Vector3.up * .1f, 1 << 6)) continue; found = true; }
                string n = $"note_{s.title.Replace(" ", "_")}_{(read ? "read" : "new")}_{d:00}"; if (!found) { log.AppendLine($"     {n}: no free view (no floor {noFloor}, tight {tight}, hidden {hidden})"); continue; } g.rig.yaw += d < 3 ? 16 : d < 7 ? 9 : 5; g.rig.Snap(); foreach (var x in Wait(2)) yield return x; Shoot(n); if (!read) { foreach (var x in Wait(.25f)) yield return x; Shoot(n + "_b"); foreach (var x in Wait(.25f)) yield return x; Shoot(n + "_c"); } log.AppendLine($"     {n}: eye {Vector3.Distance(g.rig.cam.transform.position, at):0.0} m away");
            }
            s.read = false;
            // From about 10 m: up to three different clear views
            int views = 0; float lastDir = -99; for (int i = 0; i < 72 && views < 3; i++) foreach (float d in new[] { 8f, 7, 6 })
            {
                if (i * 5 - lastDir < 25) break; var p = at + Quaternion.Euler(0, i * 5, 0) * Vector3.forward * d; if (!Physics.Raycast(new Vector3(p.x, at.y + 1, p.z), Vector3.down, out var hit, 5, 1 << 6)) continue; p.y = hit.point.y + .04f; if (Physics.CheckCapsule(p + Vector3.up * .45f, p + Vector3.up * 1.4f, .36f, 1 << 6)) continue; Stand(p, at, 8); g.rig.yaw += 13; g.rig.Snap(); yield return new Pad(); var e = g.rig.cam.transform.position; float away = Vector3.Distance(e, at); if (away < 8.5f || away > 11.5f || Physics.Linecast(e, at + (e - at).normalized * .3f + Vector3.up * .1f, 1 << 6)) continue;
                foreach (var x in Wait(1.5f)) yield return x; views++; lastDir = i * 5; string n = $"far_{s.title.Replace(" ", "_")}_{views}"; Shoot(n); foreach (var x in Wait(.25f)) yield return x; Shoot(n + "_b"); foreach (var x in Wait(.25f)) yield return x; Shoot(n + "_c"); log.AppendLine($"     {n}: eye {away:0.0} m away"); break;
            }
        }
    }
    /// Everybody in the square hunts a hero who can't be hurt, then loses them: nobody falls through, and all are back at their posts.
    IEnumerator<Pad> Posts()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; var at = new List<Vector3>(); foreach (var x in g.robots) { x.Return(); at.Add(x.Pos); } var low = new float[at.Count]; var far = new float[at.Count]; var up = new bool[at.Count]; for (int i = 0; i < low.Length; i++) low[i] = 99;
        foreach (var to in new[] { new Vector3(4, 3.3f, 71), new Vector3(-6, 3.3f, 58), new Vector3(-2, 3.3f, 50), new Vector3(20, 3.3f, 56), new Vector3(8, 4.5f, 36.6f) })
        {
            Stand(to, new Vector3(0, 3.3f, 60)); float clock = 0; while (clock < 15) { clock += Time.deltaTime; h.health = h.maxHealth; for (int i = 0; i < at.Count; i++) { var x = g.robots[i]; low[i] = Mathf.Min(low[i], x.Pos.y - at[i].y); up[i] |= x.awake; var d = x.Pos - at[i]; d.y = 0; far[i] = Mathf.Max(far[i], d.magnitude); } yield return new Pad(); }
        }
        h.Rest(); Stand(new Vector3(0, .03f, 9.5f), new Vector3(0, 0, 20)); float away = 0; while (away < 40) { away += Time.deltaTime; h.health = h.maxHealth; yield return new Pad(); }
        for (int i = 0; i < at.Count; i++) { var x = g.robots[i]; if (at[i].z < 34) continue; var d = x.Pos - at[i]; d.y = 0; Is(up[i] && low[i] > -1.3f && d.magnitude < 2 && !x.awake, $"{x.Called} {i} at {at[i]:0.0}", $"{(up[i] ? "woke" : "never woke")}, went up to {far[i]:0.0} m away, lowest {low[i]:0.00} m from its floor, at the end {d.magnitude:0.0} m from its post{(x.awake ? ", still awake" : "")}"); }
    }
    /// Cost of a frame in the square, with everybody at their rounds and with everybody awake.
    IEnumerator<Pad> Frames()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; var c = g.rig.cam.transform;
        foreach (bool up in new[] { false, true })
        {
            foreach (var x in g.robots) x.Return(); Stand(up ? new Vector3(0, 3.3f, 63) : new Vector3(12, 3.3f, 79), new Vector3(-2, 3.3f, 57)); if (up) foreach (var x in g.robots) if (x.Pos.z > 41) x.Wake(false); var w = new System.Diagnostics.Stopwatch(); int n = 0; while (n < 260) { if (n == 60) w.Start(); n++; h.health = h.maxHealth; yield return new Pad(); } w.Stop();
            int awake = 0; foreach (var x in g.robots) if (x.awake) awake++; log.AppendLine($"     {awake} awake: whole frames take {w.Elapsed.TotalMilliseconds / 200:0.00} ms on average");
            var a = c.position; var q = c.rotation; for (int i = 0; i < g.viewNames.Length; i++) { if (!g.viewNames[i].StartsWith("sq_")) continue; c.position = g.viewFrom[i]; c.LookAt(g.viewTo[i]); g.world.Jump(); g.world.Tick(g.viewFrom[i] - Vector3.up, 0); log.Append($"     {awake} awake, {g.world.now.name} ({g.viewNames[i]}): "); Speed(); }
            c.SetPositionAndRotation(a, q); g.world.Jump(); g.world.Tick(h.Pos, 0); log.Append($"     {awake} awake, player's view in the square: "); Speed();
        }
    }
    Vector3 Head => g.hero.Pos + Vector3.up * 1.55f;
    /// Stands still, or walks into the wall, while the camera turns.
    Pad Lean(string how, Vector3 n, float turn) { var p = new Pad { look = new Vector2(turn, 0) }; if (how == "push") { var l = Quaternion.Inverse(Quaternion.Euler(0, g.rig.yaw, 0)) * -n; p.move = new Vector2(l.x, l.z); } return p; }

    bool Shown(string t) { foreach (var x in g.hud.GetComponentsInChildren<UnityEngine.UI.Text>()) if (x.text.Contains(t) && x.isActiveAndEnabled && x.color.a > .2f) return true; return false; }
    /// Started with -save and a folder that can't be written.
    IEnumerator<Pad> Unwritten()
    {
        const string told = "could not save"; if (scene == 2) { foreach (var x in Wait(1)) yield return x; Is(g.state == Game.State.Play && Save.Now.place == 1 && Traits.Fitted[0] == 1 && SaveText == "", "after a fall the unsaved progress is still there", $"{g.state} at {g.hero.Pos}, fitted {string.Join(" ", Traits.Fitted)}"); yield break; }
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; Is(g.state == Game.State.Play && Save.Unsaved, "the game starts although nothing can be written", $"{g.state}, unsaved {Save.Unsaved}"); Save.Now.bolts = 40;
        foreach (float stay in new[] { 1f, 15 })
        {
            Calm(); foreach (var x in Clock()) yield return x; yield return Press(b => b.p.more = true); foreach (var x in Wait(stay)) yield return x; bool during = Shown(told); yield return Press(b => b.p.use = true); foreach (var x in Wait(.6f)) yield return x; bool at = Shown(told); Shoot($"unsaved_{stay:00}_at_clock"); for (int i = 0; i < 50; i++) yield return Press(b => b.p.move = Vector2.down); foreach (var x in Wait(.1f)) yield return x; Shoot($"unsaved_{stay:00}_away"); bool away = Shown(told);
            Is(g.state == Game.State.Play && at, $"message after {stay:0} s at the card", $"under the card {during}, standing at the clock {at}, a few steps away {away}"); foreach (var x in Wait(9)) yield return x; Is(!Shown(told), "the message goes away again");
        }
        g.hero.health = 1; g.robots[0].Return(); Put(g.robots[0].Pos, 1.8f); while (g.state == Game.State.Play) yield return new Pad(); foreach (var x in Wait(2.7f)) yield return x; yield return Press(b => b.p.any = true); while (true) yield return new Pad();
    }

    /// Pictures of the dark spots below everyone.
    IEnumerator<Pad> Under()
    {
        var h = g.hero; var c = g.rig.cam.transform; foreach (var x in Wait(1)) yield return x; yield return Press(b => b.p.roll = true); foreach (var x in Wait(1)) yield return x; Calm();
        void Look(string n, Vector3 from, Vector3 to) { var a = c.position; var q = c.rotation; c.position = from; c.LookAt(to); Bare(n); c.SetPositionAndRotation(a, q); }
        var p = g.robots[1]; var old = p.Pos; Put(p.Pos, 2.4f); foreach (var x in Wait(.3f)) yield return x; var mid = (h.Pos + p.Pos) / 2; Look("a_gallery", mid + new Vector3(-3.2f, 1.7f, -2.2f), mid + Vector3.up * .5f); Look("a_gallery_low", h.Pos + new Vector3(-1.3f, .6f, -1.3f), h.Pos + Vector3.up * .15f); p.Wake(); h.locked = true;
        for (int i = 0; i < 5; i++) { for (int k = 0; k < 24; k++) yield return Press(b => b.p.move = new Vector2(1, -.4f)); mid = (h.Pos + p.Pos) / 2; Look($"b_moving_{i}", mid + new Vector3(-3.2f, 1.9f, -2.4f), mid + Vector3.up * .5f); }
        var gone = p.Pos; p.Unbolt(); foreach (var x in Wait(4)) yield return x; Look("c_pulled", p.Pos + new Vector3(-2.4f, 1.8f, -2.2f), p.Pos); p.Return(); h.locked = false; Put(gone + new Vector3(0, 0, -2.5f), 1.6f); foreach (var x in Wait(.3f)) yield return x; Look("c_left_behind", gone + new Vector3(-2.4f, 2.2f, -2.2f), gone);
        // A wall close by
        var c0 = Spot1("clock").transform; h.Place(c0.position + Vector3.up * .03f, c0.eulerAngles.y); h.Rest(); foreach (var x in Wait(.3f)) yield return x; Look("d_wall", h.Pos + new Vector3(-2.1f, 1.5f, -1.9f), h.Pos + Vector3.up * .6f);
        foreach (float o in new[] { 0f, 25, 40, 55, -25, -40, -55 }) { h.Place(c0.position + Vector3.up * .03f, c0.eulerAngles.y); g.rig.yaw = c0.eulerAngles.y + o; g.rig.pitch = 12; g.rig.Snap(); foreach (var x in Wait(.5f)) yield return x; Shoot($"g_back_{o + 100:000}"); }
        // Up the stairs and into the hall
        Room st = null; foreach (var r in g.world.rooms) if (r.name == "Stairs") st = r; var bb = st.space; int n = 0; foreach (float f in new[] { .12f, .35f, .55f, .75f, .93f }) { float z = Mathf.Lerp(bb.min.z, bb.max.z, f); if (!Physics.Raycast(new Vector3(bb.center.x, bb.max.y - .3f, z), Vector3.down, out var hit, 12, 1 << 6)) continue; h.Rest(); h.Place(hit.point + Vector3.up * .04f, 0); g.rig.yaw = 0; g.rig.Snap(); foreach (var x in Wait(.4f)) yield return x; for (int k = 0; k < 20; k++) yield return Press(b => b.p.move = Vector2.up); Look($"e_stairs_{n++}", h.Pos + new Vector3(1.2f, 1.5f, -2.3f), h.Pos + Vector3.up * .35f); log.AppendLine($"stairs at {h.Pos}"); }
        h.Rest(); h.Place(new Vector3(0, .05f, -8.9f), 0); g.rig.yaw = 0; g.rig.Snap(); foreach (var x in Wait(.5f)) yield return x; Look("f_hall", h.Pos + new Vector3(1.6f, 1.5f, -2), h.Pos + Vector3.up * .4f);
    }

    /// Pictures for looking at, 1920x1080.
    IEnumerator<Pad> Photos()
    {
        var h = g.hero; foreach (var x in Wait(1)) yield return x; foreach (var x in Pick(g.menu.Has("Continue") ? "Continue" : "Begin")) yield return x; foreach (var x in Wait(3)) yield return x; Shoot("start_view");
        int n = 0; var p = g.robots[1]; foreach (var q in g.robots) q.gameObject.SetActive(q == p);
        foreach (var at in new[] { new Vector3(-.9f, -5.36f, -47.6f), new Vector3(.4f, -5.36f, -46.4f), new Vector3(-2.6f, -5.36f, -47.2f) })
        {
            p.Return(); var to = p.Pos - at; float yaw = Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg; h.Rest(); h.Place(at, yaw); g.rig.yaw = yaw; g.rig.pitch = 6; g.rig.Snap(); foreach (var x in Wait(.2f)) yield return x; p.Wake(); yield return Press(b => b.p.lockOn = !h.locked);
            for (int i = 0; i < 9; i++) { foreach (var x in Wait(.3f)) yield return x; foreach (float turn in new[] { -62f, 38, 62 }) Aside($"gallery_{n}_{i}_{turn + 100:000}", h.Pos, p.Pos, turn); } if (h.locked) yield return Press(b => b.p.lockOn = true); n++;
        }
        foreach (var q in g.robots) q.gameObject.SetActive(true);
        Calm(); var c = Spot1("clock").transform.position; n = 0; foreach (float yaw in new[] { 0f, 25, -20, 40, 150, 200 }) { h.Place(new Vector3(c.x - .9f, -5.36f, c.z - 1.1f), 25); g.rig.yaw = yaw; g.rig.pitch = 8; g.rig.Snap(); foreach (var x in Wait(1.2f)) yield return x; Bare($"canteen_{n++}"); }
        // A sprint down the gallery, seen from behind
        h.Place(new Vector3(0, -5.36f, -56.5f), 0); foreach (var q in g.robots) q.gameObject.SetActive(false); g.rig.yaw = 0; g.rig.pitch = 10; g.rig.Snap(); for (int i = 0; i < 150; i++) { if (i > 50 && i % 14 == 0) Bare($"sprint_{i:000}"); yield return Press(b => { b.p.move = Vector2.up; b.p.sprint = true; }); }
    }
    /// From the side, so the hero doesn't hide the robot.
    void Aside(string n, Vector3 a, Vector3 b, float turn) { var c = g.rig.cam.transform; var at = c.position; var q = c.rotation; var mid = (a + b) / 2; var d = b - a; d.y = 0; c.position = mid - Quaternion.Euler(0, turn, 0) * d.normalized * 3.9f + Vector3.up * 1.35f; c.LookAt(mid + Vector3.up * 1.25f); Bare(n); c.SetPositionAndRotation(at, q); }
    void Bare(string n) { var c = g.hud.GetComponent<Canvas>(); c.enabled = false; Shoot(n); c.enabled = true; }
}
