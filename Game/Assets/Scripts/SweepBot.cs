using System;
using System.Collections.Generic;
using UnityEngine;

/// Checks that go everywhere: every place the hero can walk to, every way the camera can look from there, every prompt and every page of the menus.
public partial class Bot
{
    class Spot2 { public Vector3 at; public readonly List<int> from = new List<int>(); public bool back; }
    readonly List<Spot2> ground = new List<Spot2>(); readonly Dictionary<Vector3Int, int> cells = new Dictionary<Vector3Int, int>();
    const float Cell = .5f; static Vector3Int Key(Vector3 p) => new Vector3Int(Mathf.RoundToInt(p.x / Cell), Mathf.RoundToInt(p.y / .7f), Mathf.RoundToInt(p.z / Cell));

    /// Spreads out from a few places the way the hero's capsule can walk: round obstacles, up steps, down drops.
    void Spread(List<Vector3> seeds, float r, float tall, float step, List<string> falls)
    {
        var todo = new Queue<int>(); int Add(Vector3 p) { var k = Key(p); for (int dy = -1; dy <= 1; dy++) if (cells.TryGetValue(k + new Vector3Int(0, dy, 0), out int j) && Mathf.Abs(ground[j].at.y - p.y) < .5f) return j; ground.Add(new Spot2 { at = p }); cells[k] = ground.Count - 1; todo.Enqueue(ground.Count - 1); return ground.Count - 1; }
        foreach (var s in seeds) if (Physics.Raycast(s + Vector3.up * .9f, Vector3.down, out var h0, 3, 1 << 6)) { var p = h0.point; p.x = Mathf.Round(p.x / Cell) * Cell; p.z = Mathf.Round(p.z / Cell) * Cell; ground[Add(p)].back = true; }
        while (todo.Count > 0 && ground.Count < 90000)
        {
            int i = todo.Dequeue(); var p = ground[i].at;
            for (int a = 0; a < 8; a++)
            {
                var d = new Vector3(a == 0 || a == 1 || a == 7 ? 1 : a == 2 || a == 6 ? 0 : -1, 0, a >= 1 && a <= 3 ? 1 : a == 0 || a == 4 ? 0 : -1) * Cell; float len = d.magnitude;
                if (Physics.CapsuleCast(p + Vector3.up * (r + step), p + Vector3.up * (tall - r), r - .02f, d / len, len, 1 << 6)) continue; var q = p + d;
                if (!Physics.Raycast(q + Vector3.up * (step + .3f), Vector3.down, out var hit, 9, 1 << 6)) { if (falls.Count < 12) falls.Add(q.ToString("0.0")); continue; }
                q.y = hit.point.y; if (q.y - p.y > step || Physics.CheckCapsule(q + Vector3.up * (r + step), q + Vector3.up * (tall - r), r - .04f, 1 << 6)) continue; ground[Add(q)].from.Add(i);
            }
        }
        // Backwards from where the hero starts: whoever isn't reached this way stands in a trap
        for (int i = 0; i < ground.Count; i++) if (ground[i].back) todo.Enqueue(i); while (todo.Count > 0) foreach (int j in ground[todo.Dequeue()].from) if (!ground[j].back) { ground[j].back = true; todo.Enqueue(j); }
    }

    /// Part 21: the whole map. Ways out of it, traps, prompts, holes, rooms that are missing from a view, and walls seen from behind.
    IEnumerator<Pad> Sweep()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; Calm(); foreach (var x in g.robots) x.gameObject.SetActive(false); var cc = h.GetComponent<CharacterController>();
        var gateAt = g.gate.position; g.gate.position += Vector3.up * 6.1f; var inAt = g.entrance.position; g.entrance.position += Vector3.up * 6.1f; foreach (var s in g.spots) if (s.kind == "hatch") s.thing.SetActive(false); foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(true); Physics.SyncTransforms();
        var seeds = new List<Vector3> { h.Pos, new Vector3(0, .1f, 9.5f), new Vector3(0, 3.5f, 52) }; var falls = new List<string>(); Spread(seeds, cc.radius, cc.height, cc.stepOffset, falls);
        System.IO.File.WriteAllLines(System.IO.Path.Combine(outDir, "ground.txt"), ground.ConvertAll(n => FormattableString.Invariant($"{n.at.x:0.0} {n.at.z:0.0} {n.at.y:0.00}")));
        log.AppendLine($"     {ground.Count} places to stand, half a metre apart"); Is(ground.Count < 90000, "the ground comes to an end"); Is(falls.Count == 0, "nowhere to fall out of the world", string.Join(" ", falls));
        int outside = 0, traps = 0; string outs = "", pits = ""; var seen = new List<Vector3>(); foreach (var n in ground) { float near = 1e9f; foreach (var q in g.world.rooms) near = Mathf.Min(near, q.space.SqrDistance(n.at + Vector3.up)); bool o = near > .6f; if (o) outside++; if (!n.back) traps++; if ((o || !n.back) && !seen.Exists(v => (v - n.at).sqrMagnitude < 9) && seen.Count < 40) { seen.Add(n.at); if (o) outs += " " + n.at.ToString("0.0"); else pits += " " + n.at.ToString("0.0"); } }
        Is(outside == 0, "the hero stays inside the rooms", $"{outside} places outside:{outs}"); Is(traps == 0, "no place without a way back", $"{traps} places:{pits}"); yield return new Pad();

        // ---- prompts: from the places nearest to each thing, looking every way
        g.gate.position = gateAt; g.entrance.position = inAt; foreach (var s in g.spots) if (s.kind == "hatch") s.thing.SetActive(true); Physics.SyncTransforms(); g.world.Jump();
        foreach (var s in g.spots)
        {
            if (s.kind == "wake" || !s.isActiveAndEnabled) continue; var by = new List<Vector3>(); float best = 99; int can = 0; foreach (var n in ground) { var v = s.transform.position - n.at; if (Mathf.Abs(v.y) > 2) continue; v.y = 0; best = Mathf.Min(best, v.magnitude); var look = s.kind == "clock" ? -s.transform.forward : v.sqrMagnitude < .01f ? Vector3.forward : v.normalized; if (!s.Near(n.at, look, out _)) continue; if (Physics.CheckCapsule(n.at + Vector3.up * .45f, n.at + Vector3.up * 1.4f, .33f, 1 << 6)) continue; can++; by.Add(n.at); }
            by.Sort((a, b) => (a - s.transform.position).sqrMagnitude.CompareTo((b - s.transform.position).sqrMagnitude)); int asked = 0, no = 0; string where = "";
            for (int i = 0; i < by.Count && i < 7; i++) for (int yaw = 0; yaw < 360; yaw += 45)
            {
                h.Place(by[i] + Vector3.up * .04f, yaw); g.rig.yaw = yaw; g.rig.Snap(); yield return new Pad(); yield return new Pad(); var look = Quaternion.Euler(0, yaw, 0) * Vector3.forward; if (!s.Near(h.Pos, look, out float d)) continue; asked++; var got = g.Near; if (got == s || got && got.Near(h.Pos, look, out float e) && e <= d) continue; no++; if (where.Length < 160) where += $" {h.Pos:0.0} {yaw}{(got ? " (" + got.kind + " " + got.title + ")" : "")}";
            }
            var flat = by.Count > 0 ? by[0] - s.transform.position : Vector3.zero; flat.y = 0; bool close = by.Count > 0 && flat.magnitude < .9f; int blind = 0; if (close) for (int yaw = 0; yaw < 360; yaw += 45) if (!s.Near(by[0], Quaternion.Euler(0, yaw, 0) * Vector3.forward, out _)) blind++;
            Is(can > 0 && no == 0 && blind == 0, $"{s.kind} \"{s.title}\" is offered", $"from {can} places, the nearest {best:0.00} m away; {no} of {asked} looks without it{where}{(blind > 0 ? $"; {blind} blind directions right next to it" : "")}");
        }

        // ---- looks: real camera, bright background, first with the rooms the game shows, then with all of them
        g.gate.position = gateAt + Vector3.up * 6.1f; g.entrance.position = inAt + Vector3.up * 6.1f; foreach (var s in g.spots) if (s.kind == "hatch") s.thing.SetActive(false); foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(true); Physics.SyncTransforms();
        var c = g.rig.cam; var flags = c.clearFlags; var bg = c.backgroundColor; var hud = g.hud.GetComponent<Canvas>(); var skins = new List<Renderer>(h.GetComponentsInChildren<Renderer>()); skins.RemoveAll(s => !s.enabled); const int W = 160, H = 90; var small = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32); var t = new Texture2D(W, H, TextureFormat.RGB24, false);
        var groups = new Dictionary<Room, List<Vector3>>(); var taken = new HashSet<Vector3Int>(); foreach (var n in ground) { var r = g.world.At(n.at + Vector3.up); float w = r.outside ? 3 : 1.8f; if (!taken.Add(new Vector3Int(Mathf.RoundToInt(n.at.x / w), Mathf.RoundToInt(n.at.y / 1.5f), Mathf.RoundToInt(n.at.z / w)))) continue; if (!groups.TryGetValue(r, out var l)) groups[r] = l = new List<Vector3>(); l.Add(n.at); }
        foreach (var pair in groups)
        {
            var r = pair.Key; bool open = r.outside || r.name == "Way" || r.name == "Stairs" || r.name == "Hall" || r.name == "Canteen"; bool hall = false; foreach (var q in g.world.rooms) if (q.name == "Hall") hall = World.Seen(r, q, true); g.world.dark.SetActive(!hall); var eyes = new List<(Vector3 e, Quaternion q, float f, int up, int down, Vector3 h)>(); int looks = 0, behind = 0; var backs = new List<(int n, Vector3 e, Quaternion q, Vector3 h)>();
            hud.enabled = false; c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = new Color(1, 0, 1); foreach (var s in skins) s.enabled = false;
            void Count(out int up, out int down)
            {
                c.targetTexture = small; c.Render(); RenderTexture.active = small; t.ReadPixels(new Rect(0, 0, W, H), 0, 0); up = down = 0; var px = t.GetPixels32(); var tr = c.transform; float ty = Mathf.Tan(c.fieldOfView * Mathf.Deg2Rad / 2), tx = ty * W / H;
                for (int i = 0; i < px.Length; i++) if (px[i].r > 110 && px[i].b > 110 && px[i].g < 70) { var d = tr.forward + tr.right * (((i % W + .5f) / W * 2 - 1) * tx) + tr.up * (((i / W + .5f) / H * 2 - 1) * ty); if (d.y < -.12f * d.magnitude) down++; else up++; }
            }
            foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(World.Seen(r, q, true));
            foreach (float zoom in new[] { 1, Options.Farthest }) foreach (var at in pair.Value)
            {
                Options.Zoom = zoom; h.Place(at + Vector3.up * .02f, 0);
                for (int y = 0; y < 8; y++) foreach (float pitch in new[] { -30f, 6, 42 })
                {
                    g.rig.yaw = y * 45; g.rig.pitch = pitch; g.rig.Snap(); for (int i = 0; i < 12; i++) g.rig.Tick(new Pad(), .25f); Shader.SetGlobalVector("_HeroAt", Vector4.zero); looks++; Count(out int up, out int down); var tr = c.transform; if (up + down > 3) eyes.Add((tr.position, tr.rotation, c.fieldOfView, up, down, at));
                    // A wall met from behind isn't drawn: a ray that minds both sides stops earlier than one that minds the front only
                    if (r.name == "Hall") continue; int n = 0; for (int u = 0; u < 9; u++) for (int v = 0; v < 5; v++) { var ray = c.ViewportPointToRay(new Vector3((u + .5f) / 9, (v + .5f) / 5, 0)); float front = Physics.Raycast(ray, out var a, 14, 1 << 6) ? a.distance : 99; Physics.queriesHitBackfaces = true; bool any = Physics.Raycast(ray, out var b, 14, 1 << 6); Physics.queriesHitBackfaces = false; if (any && b.distance < front - .05f) n++; }
                    if (n > 4) { behind++; backs.Add((n, tr.position, tr.rotation, at)); }
                }
            }
            foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(true); var holes = new List<(int n, Vector3 e, Quaternion q, float f, Vector3 h)>(); var gaps = new List<(int n, Vector3 e, Quaternion q, float f, Vector3 h)>();
            foreach (var v in eyes) { c.transform.SetPositionAndRotation(v.e, v.q); c.fieldOfView = v.f; Count(out int up, out int down); int hole = down + (open ? 0 : up); if (hole > 3) holes.Add((hole, v.e, v.q, v.f, v.h)); int gap = v.up + v.down - up - down; if (gap > 5) gaps.Add((gap, v.e, v.q, v.f, v.h)); }
            RenderTexture.active = null; c.targetTexture = null; c.clearFlags = flags; c.backgroundColor = bg; string List1(string kind, List<(int n, Vector3 e, Quaternion q, float f, Vector3 h)> l, bool all)
            {
                l.Sort((a, b) => b.n - a.n); var done = new List<Vector3>(); string s = ""; foreach (var v in l) { if (done.Count >= 5 || done.Exists(w => (w - v.e).sqrMagnitude < 16)) continue; done.Add(v.e); foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(all || World.Seen(r, q, true)); c.transform.SetPositionAndRotation(v.e, v.q); c.fieldOfView = v.f; Shoot($"{kind}_{r.name}_{done.Count}"); s += $"\n       {v.n * 100f / (W * H):0.00}% with the hero at {v.h:0.0}, camera {v.e:0.0} looking {v.q.eulerAngles:0}"; } return s;
            }
            string a1 = List1("hole", holes, true), a2 = List1("gap", gaps, false); var b1 = new List<(int, Vector3, Quaternion, float, Vector3)>(); foreach (var v in backs) b1.Add((v.n * W * H / 45, v.e, v.q, 58f, v.h)); string a3 = List1("behind", b1, true);
            Is(holes.Count == 0, $"{r.name}: no hole to the outside", $"{holes.Count} of {looks} looks from {pair.Value.Count} places{a1}"); Is(gaps.Count == 0, $"{r.name}: nothing missing that should be there", $"{gaps.Count} of {looks} looks{a2}"); if (r.name != "Hall") log.AppendLine($"     {r.name}: {behind} looks with a wall from behind{a3}"); hud.enabled = true; foreach (var s in skins) s.enabled = true; yield return new Pad();
        }
        Options.Zoom = 1;
    }

    /// Part 24: pictures from the very spots Miguel took theirs at, for putting the two side by side.
    IEnumerator<Pad> Asked()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; foreach (var x in g.robots) x.gameObject.SetActive(false); g.mason.Down(); foreach (var s in g.spots) if (s.kind == "hatch") s.thing.SetActive(false); foreach (var x in Wait(12)) yield return x; h.Rest();
        foreach (var (n, at, to, pitch) in new[] {
            ("gate_up", new Vector3(0, .05f, 9), new Vector3(0, .05f, 20), -18f), ("gate_ahead", new Vector3(0, .05f, 11.5f), new Vector3(0, .05f, 20), 4f), ("way_up", new Vector3(0, .05f, 15.5f), new Vector3(0, 0, 24), -26f), ("back_to_mason", new Vector3(0, 4.55f, 30), new Vector3(0, 4.5f, 10), 8f), ("back_from_square", new Vector3(0, 3.35f, 47), new Vector3(0, 3.3f, 20), 2f), ("back_down_way", new Vector3(0, 2.9f, 23), new Vector3(0, 0, 10), 6f),
            ("harbor_far", new Vector3(-7, 3.35f, 58.5f), new Vector3(-18, 3.3f, 58.5f), 6f), ("harbor_near", new Vector3(-15.2f, 3.35f, 58.5f), new Vector3(-20, 3.3f, 58.5f), 2f), ("stairs_foot", new Vector3(0, -5.35f, -28.4f), new Vector3(0, -3, -20), -8f), ("stairs_top", new Vector3(0, -2.6f, -21), new Vector3(0, 0, -12), -4f), ("stairs_down", new Vector3(0, .05f, -12.6f), new Vector3(0, -3, -24), 14f), ("bandstand", new Vector3(1.5f, 4.35f, 75), new Vector3(6, 4.3f, 68), 10f), ("float", new Vector3(11.4f, 3.35f, 42.4f), new Vector3(14.4f, 3.3f, 49), -6f), ("stall", new Vector3(-12.9f, 3.35f, 43.8f), new Vector3(-16.4f, 3.3f, 49), 4f), ("gate_from_stairs", new Vector3(0, -.3f, -15.4f), new Vector3(0, 0, 0), -12f), ("store", new Vector3(7.6f, -5.35f, -50.2f), new Vector3(9.6f, -5.35f, -46), 4f), ("counter", new Vector3(.6f, -5.35f, -33.2f), new Vector3(-3.5f, -5.35f, -31.6f), 6f), ("plants", new Vector3(-.5f, -5.35f, -53), new Vector3(-4, -5.35f, -46), 4f), ("tramstop", new Vector3(19.6f, 3.35f, 69.6f), new Vector3(25, 3.3f, 76), 2f), ("arcade", new Vector3(20, 3.35f, 47.5f), new Vector3(21, 3.3f, 56), 2f), ("terrace", new Vector3(1.5f, 4.55f, 35.6f), new Vector3(-3, 4.5f, 41), 2f), ("shield", new Vector3(10.9f, 3.35f, 49.4f), new Vector3(13.6f, 3.3f, 46), -8f), ("door", new Vector3(0, 3.2f, 24), new Vector3(0, 4.5f, 40), -2f), ("palms", new Vector3(-10, 3.35f, 71), new Vector3(-17, 3.3f, 75), -10f), ("rails", new Vector3(0, .05f, 14.5f), new Vector3(0, 2, 24), -6f), ("awnings", new Vector3(7, 3.35f, 72), new Vector3(12, 3.3f, 79), -4f) })
        { Stand(at, to, pitch); foreach (var x in Wait(.8f)) yield return x; Shoot("asked_" + n); }
        var c = Spot1("clock", "Canteen"); foreach (var (n, turn) in new[] { ("facing", 180f), ("side", 90f), ("away", 0f) }) { var f = c.transform.forward; f.y = 0; f.Normalize(); h.Place(c.transform.position + f * .75f, Quaternion.LookRotation(-f).eulerAngles.y); g.rig.yaw = c.transform.eulerAngles.y + turn; g.rig.pitch = 10; g.rig.Snap(); foreach (var x in Wait(.7f)) yield return x; Shoot("asked_clock_" + n); }
        Is(true, "pictures taken");
    }

    /// Part 23: pictures of both heroes, standing in every kind of place and in the middle of every move.
    IEnumerator<Pad> Heroes()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; foreach (var x in g.robots) x.gameObject.SetActive(false); g.mason.Down(); new[] { 2, 0, 1, 2 }.CopyTo(Traits.Fitted, 0); h.Rest(); foreach (var x in Wait(9)) yield return x;
        foreach (bool woman in new[] { true, false })
        {
            string who = woman ? "woman" : "man"; h.Be(woman);
            foreach (var (place, at, yaw) in new[] { ("home", new Vector3(-13.6f, -5.4f, -55.2f), 20f), ("gallery", new Vector3(.4f, -5.4f, -50), 0f), ("hall", new Vector3(1, 0, -5), 0f), ("square", new Vector3(3, 3.3f, 60), 20f) })
            {
                var d = Quaternion.Euler(0, yaw, 0); Stand(at, at + d * Vector3.forward * 4); foreach (var x in Wait(.9f)) yield return x; Shoot($"{who}_{place}"); var m = h.Pos + Vector3.up * .95f; From($"{who}_{place}_front", m + d * new Vector3(.9f, .35f, 2.3f), m); if (place == "square") { From($"{who}_side", m + d * new Vector3(2.5f, .2f, .1f), m); From($"{who}_back", m + d * new Vector3(-.7f, .3f, -2.3f), m); From($"{who}_face", m + d * new Vector3(.25f, .72f, .95f), m + Vector3.up * .62f); From($"{who}_hand", m + d * new Vector3(1.0f, .1f, .8f), m + d * new Vector3(.25f, .05f, .15f)); }
            }
            foreach (var (move, act, n) in new (string, Action<PadBox>, int)[] { ("light", b => b.p.light = true, 6), ("heavy", b => b.p.heavy = true, 9), ("roll", b => { b.p.roll = true; b.p.move = Vector2.up; }, 7), ("heal", b => b.p.heal = true, 9), ("jolt", b => b.p.jolt = true, 10) })
            {
                h.Rest(); h.coil = 100; h.health = h.maxHealth * .5f; Stand(new Vector3(3, 3.3f, 60), new Vector3(3, 3.3f, 70)); foreach (var x in Wait(.5f)) yield return x; yield return Press(act);
                for (int k = 0; k < n; k++) { foreach (var x in Wait(.1f)) yield return x; var m = h.Pos + Vector3.up; From($"{who}_{move}_{k}", m + h.transform.right * 2.6f + h.transform.forward * 1.2f + Vector3.up * .35f, m); } foreach (var x in Wait(1.2f)) yield return x;
            }
            h.Rest(); Stand(new Vector3(3, 3.3f, 56), new Vector3(3, 3.3f, 70)); for (int k = 0; k < 5; k++) { for (float t = 0; t < .16f; t += Time.deltaTime) yield return Press(b => b.p.block = true); var m = h.Pos + Vector3.up; if (k > 1) From($"{who}_block_{k}", m + h.transform.forward * 2.3f + h.transform.right * (k - 3) * 1.6f + Vector3.up * .3f, m); }
            for (int k = 0; k < 8; k++) { for (float t = 0; t < .13f; t += Time.deltaTime) yield return Press(b => { b.p.move = Vector2.up; b.p.sprint = k > 3; }); var m = h.Pos + Vector3.up; From($"{who}_run_{k}", m + h.transform.right * 2.4f + h.transform.forward * 1.1f + Vector3.up * .3f, m); }
        }
        Is(true, "both heroes shown");
    }

    /// Part 22: every page opens from the pause menu and Escape goes back one step each time. The same with a controller, the mouse, a note in the hand and while a robot is hitting.
    IEnumerator<Pad> Pages()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; Calm();
        static Pad Esc() => Press(b => { b.p.pause = true; b.p.back = true; }); IEnumerable<Pad> Few(int n) { for (int i = 0; i < n; i++) yield return new Pad(); }
        bool Free() => g.state == Game.State.Play && !g.menu.Shown && Time.timeScale == 1 && !AudioListener.pause && g.hud.GetComponent<Canvas>().enabled;
        yield return Esc(); foreach (var x in Few(15)) yield return x; Is(g.state == Game.State.Paused && g.menu.Title == "Paused", "Escape pauses", g.menu.Title); Shoot("page_Paused");
        foreach (var x in Pick("Controls")) yield return x; foreach (var x in Few(5)) yield return x; Is(g.menu.Title == "Controls", "Controls opens from the pause menu", g.menu.Title); Shoot("page_Controls"); yield return Esc(); foreach (var x in Few(5)) yield return x; Is(g.menu.Title == "Paused", "Escape leaves the controls", g.menu.Title);
        foreach (var x in Pick("Settings")) yield return x; foreach (var x in Few(5)) yield return x; Shoot("page_Settings");
        foreach (var page in new[] { "Sound", "Picture", "Camera and controls", "Show the controls" }) { foreach (var x in Pick(page)) yield return x; foreach (var x in Few(5)) yield return x; string open = g.menu.Title; Is(open == page || page == "Show the controls" && open == "Controls", page + " opens", open); Shoot("page_" + page.Replace(" ", "_")); yield return Esc(); foreach (var x in Few(5)) yield return x; Is(g.menu.Title == "Settings", $"Escape leaves \"{page}\"", g.menu.Title); }
        yield return Esc(); foreach (var x in Few(5)) yield return x; Is(g.menu.Title == "Paused", "Escape leaves the settings", g.menu.Title); yield return Esc(); foreach (var x in Few(3)) yield return x; Is(Free(), "Escape goes back to the game", $"{g.state}, time {Time.timeScale}"); foreach (var x in Wait(.4f)) yield return x; Is(!h.Busy, "and the hero does nothing by itself");
        // the mouse on "Continue"
        yield return Esc(); foreach (var x in Few(15)) yield return x; Vector2 on = Vector2.zero; foreach (var q in g.menu.GetComponentsInChildren<RectTransform>()) if (q.name == "row") { on = RectTransformUtility.WorldToScreenPoint(null, q.TransformPoint(q.rect.center)); break; } yield return Press(b => { b.p.point = on; b.p.moved = true; }); yield return Press(b => { b.p.point = on; b.p.click = b.p.hold = b.p.light = b.p.any = true; }); foreach (var x in Few(3)) yield return x; Is(Free() && !h.Busy, "a click on Continue goes back, without a swing", $"{g.state}, {(h.cur != null ? h.cur.name : "nothing")}"); if (g.menu.Shown) { yield return Esc(); yield return new Pad(); }
        // a controller: Start opens and closes, B closes without a roll
        yield return Press(b => { b.p.pause = b.p.back = b.p.usingPad = true; }); foreach (var x in Few(15)) yield return x; yield return Press(b => { b.p.pause = b.p.back = b.p.usingPad = true; }); foreach (var x in Few(3)) yield return x; Is(Free(), "Start opens and closes the pause menu", $"{g.state}"); yield return Press(b => { b.p.pause = b.p.back = b.p.usingPad = true; }); foreach (var x in Few(15)) yield return x; yield return Press(b => { b.p.back = b.p.usingPad = true; }); foreach (var x in Few(3)) yield return x; Is(Free() && !h.Busy, "B closes it, without a roll", $"{g.state}");
        // a note in the hand
        var note = Spot1("note"); foreach (float d in new[] { .8f, 1.1f, 1.4f }) { if (!Put(note.transform.position, d)) continue; foreach (var x in Few(8)) yield return x; if (g.Near == note) break; } yield return Press(b => b.p.use = true); foreach (var x in Few(10)) yield return x; Is(g.Reading == note, "a note opens", g.Reading ? g.Reading.title : "nothing"); yield return Esc(); foreach (var x in Few(5)) yield return x; Is(!g.Reading && Free(), "Escape puts the note away", $"{g.state}"); yield return Esc(); foreach (var x in Few(15)) yield return x; Is(g.state == Game.State.Paused, "and the next one pauses", $"{g.state}"); yield return Esc(); yield return new Pad();
        // the punch clock
        foreach (var x in Clock()) yield return x; yield return Esc(); foreach (var x in Few(5)) yield return x; Is(Free(), "Escape takes the card out of the clock", $"{g.state}");
        // the wheel
        float was = Options.Zoom; for (int i = 0; i < 40; i++) yield return Press(b => b.p.zoom = 1); foreach (var x in Wait(1)) yield return x; float near = Vector3.Distance(Rig.Eye, h.Pos + Vector3.up * 1.4f); Shoot("zoom_near"); for (int i = 0; i < 40; i++) yield return Press(b => b.p.zoom = -1); foreach (var x in Wait(1)) yield return x; float far = Vector3.Distance(Rig.Eye, h.Pos + Vector3.up * 1.4f); Shoot("zoom_far"); Is(Mathf.Approximately(Options.Zoom, Options.Farthest), "the wheel stops at its ends", $"{Options.Zoom}"); log.AppendLine($"     in the canteen {near:0.00} m to {far:0.00} m");
        h.Place(new Vector3(0, 3.4f, 52), 0); g.rig.yaw = 0; g.rig.pitch = 10; g.rig.Snap(); foreach (var x in Wait(1.5f)) yield return x; far = Vector3.Distance(Rig.Eye, h.Pos + Vector3.up * 1.4f); Shoot("zoom_far_square"); for (int i = 0; i < 40; i++) yield return Press(b => b.p.zoom = 1); foreach (var x in Wait(1.5f)) yield return x; near = Vector3.Distance(Rig.Eye, h.Pos + Vector3.up * 1.4f); Shoot("zoom_near_square"); Is(near > 2 && near < 3.2f && far > 5 && far < 6.3f, "closer, but not all the way, and a little further out", $"{near:0.00} m to {far:0.00} m"); Options.Zoom = was;
    }
}
