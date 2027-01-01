using System;
using System.Collections.Generic;
using UnityEngine;

/// The test bot's walk from the home to the Mason: follows the route, fights what wakes up, opens, collects, clocks in and fits its bolts.
public partial class Bot
{
    /// With -fit 2,0,1,2 the walk starts with those bolts already fitted.
    static string fit = ""; int most; float mostAt, hpWas = -1, coilWas;
    void Crowd()
    {
        var h = g.hero; int n = 0; string who = ""; foreach (var x in g.robots) if (x.awake && !x.Ending && Vector3.Distance(x.Pos, h.Pos) < 16) { n++; who += $" {x.Called} {Vector3.Distance(x.Pos, h.Pos):0.0} m{(x.cur != null && x.Attacking ? " " + x.cur.name : "")},"; } if (coilWas >= 100 && h.coil < 20) Note("jolt fired"); coilWas = h.coil; if (n > most) { most = n; mostAt = clock; }
        if (hpWas >= 0 && h.health < hpWas - .5f) log.AppendLine($"HURT run {run} at {clock:0.0} s by {hpWas - h.health:0.0} to {h.health:0}, {n} fighting:{who} hero at {h.Pos:0.0}"); hpWas = h.health;
    }
    public static bool Lab => on && style == "lab"; public static bool Square => on && style == "square"; static bool Mine(string view) => view.StartsWith("sq_") == Square; int step, kinds; float stillT, rollT, swingT2, readT; Vector3 still; bool viewed, read; string room = ""; readonly HashSet<string> seenMoves = new HashSet<string>(); float roomT, strollT, blockT2, skyT = -1; int fights, skies, edges; float edgeT; UnityEngine.UI.Image edge;

    Pad Walk(float dt)
    {
        var p = new Pad(); var h = g.hero; if (!viewed && frame == 5) { viewed = true; if (Square) { if (fit != "") { var f = fit.Split(','); for (int i = 0; i < Traits.Count; i++) Traits.Fitted[i] = int.Parse(f[i]); h.Rest(); } step = g.squareFrom; g.hero.Place(new Vector3(0, .03f, 9.5f), 0); g.rig.yaw = 0; g.rig.Snap(); } if (shots && run == 0) { Views(); Costs(); Gaps(); g.world.Jump(); g.world.Tick(g.hero.Pos, 0); } }
        if (viewed && Square && shots && run == 0 && skies < 4) { clock -= dt; Heavens(dt); return p; }
        if (viewed && Square) Crowd(); if (g.world.now != null && g.world.now.name != room) { room = g.world.now.name; roomT = clock; Note("enters " + room); } if (shots && roomT > 0 && clock > roomT + 1.2f) { roomT = -1; Shoot($"walk_{room}_{run}"); }
        if (Square && shots && g.state == Game.State.Play && clock > strollT + 1.4f) { strollT = clock; Shoot($"stroll_{(int)(clock * 10):0000}"); }
        if (h.Pos.y < -6.2f) { log.AppendLine($"ERROR fell through the floor at {still}"); Finish(); return p; }
        if (g.state == Game.State.Clock) { kinds++; if (kinds == 20) Shoot("menu_clock_" + run); if (kinds == 29 && Traits.Total > 0) p.down = true; if (kinds == 30 && Save.Now.bolts >= Traits.Cost(Traits.Total)) { p.more = true; kinds = Save.Now.bolts - Traits.Cost(Traits.Total) >= Traits.Cost(Traits.Total + 1) ? 27 : 31; Note($"buys level {Traits.Total + 1} for {Traits.Cost(Traits.Total)} of {Save.Now.bolts} bolts"); } if (kinds > 60) p.use = true; return p; }
        if (shots) Edge(dt);
        if (g.state != Game.State.Play) return p; rollT -= dt; swingT2 -= dt;
        Small foe = null; float b = 99; foreach (var x in g.robots) if (x.awake && !x.Ending && Mathf.Abs(x.Pos.y - h.Pos.y) < 2) { float d = Vector3.Distance(x.Pos, h.Pos); if (d < b && d < (x is Courier ? 16 : 9) && !Physics.Linecast(x.Pos + Vector3.up, h.Pos + Vector3.up, 1 << 6)) { b = d; foe = x; } }
        if (shots) foreach (var x in g.robots) if (x is Drummer w && w.awake && w.cur != null && w.cur.name == "boom") { string k = w.t > w.cur.impact + .35f ? "drummer_wave" : w.t > w.cur.impact + .05f ? "drummer_boom" : w.t > 1.4f ? "drummer_raised" : null; if (k != null && seenMoves.Add(k)) Shoot(k); }
        if (foe) return Brawl(p, dt);
        var spot = g.Near; if (spot && (spot.kind == "hatch" || spot.kind == "bolt" || spot.kind == "clock" && Save.Now.place < (spot.title == "Tram stop" ? 2 : 1))) { if (frame % 10 == 0) p.use = true; return p; }
        if (spot && spot.kind == "note" && !read) { read = true; readT = .7f; p.use = true; return p; } if (readT > 0) { readT -= dt; if (readT <= 0) { Shoot("note_" + run); p.use = true; } return p; }
        if (Square && g.route.Length <= step) { log.AppendLine($"run {run} walked the whole square in {clock:0.0} s"); Finish(); return p; } if ((Lab ? g.squareFrom : g.route.Length) <= step) { p.move = Vector2.up; return p; } var to = g.route[step] - h.Pos; to.y = 0;
        // Goes right up to a bolt or the clock instead of past it
        bool errand = false; foreach (var s in g.spots) { var v = s.transform.position - g.route[step]; v.y = 0; if (v.magnitude < 2 && (s.kind == "bolt" && !s.done || s.kind == "clock" && Save.Now.place < (s.title == "Tram stop" ? 2 : 1))) { errand = true; to = s.transform.position - h.Pos; to.y = 0; } }
        if (!errand && to.magnitude < .8f) { step++; return p; }
        Look(ref p, to, dt); var l = Quaternion.Inverse(Quaternion.Euler(0, g.rig.yaw, 0)) * to.normalized; p.move = new Vector2(l.x, l.z); stillT += dt; if ((h.Pos - still).magnitude > .8f) { still = h.Pos; stillT = 0; } if (stillT > 1.5f && frame % 40 == 0 && !g.Near) p.light = true; if (stillT > 4) { Note($"STUCK on the way to point {step} at {h.Pos}"); log.AppendLine($"STUCK run {run} point {step} at {h.Pos}"); Shoot($"stuck_{step}_{run}"); stillT = 0; step++; }
        return p;
    }
    /// Pictures the bar that announces a courier outside the view, and says whether it is on the side the courier is on.
    void Edge(float dt)
    {
        if (!edge) { foreach (var x in g.hud.GetComponentsInChildren<UnityEngine.UI.Image>(true)) if (x.name == "aimed") edge = x; if (!edge) return; } edgeT -= dt; if (!edge.enabled || edgeT > 0 || edges >= 8) return;
        edges++; edgeT = 1.5f; var c = g.rig.cam.transform; bool right = edge.rectTransform.anchorMin.x > .5f; string who = ""; foreach (var x in g.robots) if (x is Courier q && q.isActiveAndEnabled && q.Aiming) { float s = Vector3.Dot(c.right, x.Pos - c.position); who += $" {(s > 0 ? "right" : "left")} ({s:0.0} m aside)"; }
        log.AppendLine($"edge bar run {run} at {clock:0.0} s: bar {(right ? "right" : "left")}, courier{who}"); Shoot($"edge_{run}_{edges}_{(right ? "right" : "left")}");
    }
    /// Stands in the square for a while and pictures the sky three times, six seconds apart, then once with a flash. Nobody else is about meanwhile.
    void Heavens(float dt)
    {
        var h = g.hero; var c = g.rig.cam.transform; if (skyT < 0) { skyT = 0; foreach (var x in g.robots) x.gameObject.SetActive(false); h.Place(g.route[g.route.Length - 1] + Vector3.up * .05f, 180); g.rig.yaw = 180; g.rig.Snap(); }
        void From(string n, Vector3 from, Vector3 to) { var a = c.position; var q = c.rotation; c.position = from; c.LookAt(to); Bare(n); c.SetPositionAndRotation(a, q); }
        skyT += dt; if (skyT < 2 + skies * 6 && skies < 3) return; var north = new Vector3(0, 5.5f, 45); var up = new Vector3(-6, 16, 76);
        if (skies < 3) { From("sky_north_" + skies, north, up); From("sky_south_" + skies, new Vector3(0, 5.5f, 70), new Vector3(0, 16, 34)); Shoot("sky_player_" + skies); skies++; return; }
        Shader.SetGlobalVector("_Bolt", new Vector4(.3f, 1, 0, 0)); From("sky_north_flash", north, up); skies++;
        foreach (var x in g.robots) { x.gameObject.SetActive(true); x.Return(); } h.Place(new Vector3(0, .03f, 9.5f), 0); g.rig.yaw = 0; g.rig.Snap(); g.world.Jump(); g.world.Tick(h.Pos, 0);
    }
    void Look(ref Pad p, Vector3 to, float dt) { float want = Mathf.DeltaAngle(g.rig.yaw, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg); p.look.x = Mathf.Clamp(want, -240 * dt, 240 * dt); }

    Pad Brawl(Pad p, float dt)
    {
        var h = g.hero; if (!(h.foe is Small m) || m.Ending || !m.awake) { return p; } var to = m.Pos - h.Pos; to.y = 0; float d = to.magnitude; if (!h.locked) p.lockOn = frame % 20 == 0; if (h.CanUnbolt) { p.use = true; return p; }
        if (shots) foreach (var x in g.robots) if (x.cur != null && x.awake) { string k = null; var c = x.cur; if (c.active.Length == 2) k = x.t > c.active[0] - .1f && x.t < c.active[0] ? "windup_" + c.name : x.t > c.active[0] + .04f && x.t < c.active[1] ? "strike_" + c.name : null; else if (c.name == "shot" || c.name == "volley") k = x.t > c.heaves[0] - .2f && x.t < c.heaves[0] ? "aims_" + c.name : x.t > c.heaves[0] + .03f ? "fires_" + c.name : null; else if (c.name == "reload") k = x.t > 1 ? "reloads" : null; else if (x.Ending) k = x.t > c.length * .75f ? "down_" + c.name : x.t > .3f ? "falls_" + c.name : null; else if (x.Loose) k = "buckled"; if (k != null && seenMoves.Add(k)) Shoot(x.Called + "_" + k); }
        if (shots) foreach (var x in Canister.All) if (x && x.Coming && x.Left < .3f && seenMoves.Add("canister")) { Shoot("courier_canister"); var t = g.rig.cam.transform; var at = t.position; var q = t.rotation; var mid = x.transform.position; t.position = mid + Quaternion.Euler(0, 70, 0) * (at - mid).normalized * 1.4f + Vector3.up * .3f; t.LookAt(mid); Bare("courier_canister_near"); t.SetPositionAndRotation(at, q); }
        if (h.Unbolting) { if (shots && seenMoves.Add("pull" + (int)(h.t * 3))) Shoot("polisher_pull_" + (int)(h.t * 3)); return p; }
        foreach (var x in g.robots) { var v = x.Pos - h.Pos; float inc = x.Incoming; if (x.awake && inc >= 0 && inc < .13f && v.magnitude < (x is Drummer w && w.Rolling ? 8 : x.Unblockable ? 5 : 2.6f) && rollT <= 0) { rollT = .7f; if (r.NextDouble() < .7) { p.roll = true; p.move = new Vector2(r.NextDouble() < .5 ? -1 : 1, .1f); return p; } } }
        foreach (var c in Canister.All) if (c && c.Coming && c.Left < .17f && rollT <= 0) { rollT = .5f; double q = r.NextDouble(); if (q < .45) blockT2 = .3f; else if (q < .8) { p.roll = true; p.move = new Vector2(.3f, 1); return p; } } if (blockT2 > 0) { blockT2 -= dt; p.block = true; return p; }
        if (h.health < 40 && h.flasks > 0 && d > 2) { p.heal = frame % 15 == 0; return p; }
        if (Traits.Jolt && h.coil >= 100 && d < 3) { p.jolt = true; return p; }
        if (d > 1.55f) p.move = new Vector2(0, 1); else if (h.stamina > 30 && swingT2 <= 0) { swingT2 = .12f; p.light = true; } return p;
    }

    /// Cost of one 1440p frame with the camera where a player would have it, each room with only what is shown from it.
    void Costs()
    {
        var c = g.rig.cam.transform; var a = c.position; var t = c.rotation; var h = g.hero.Pos;
        for (int i = 0; i < g.viewNames.Length; i++) { if (!Mine(g.viewNames[i])) continue; var at = g.viewFrom[i]; c.position = at; c.LookAt(g.viewTo[i]); g.world.Jump(); g.world.Tick(at - Vector3.up, 0); log.Append($"cost in {g.world.now.name} ({g.viewNames[i]}): "); Speed(); }
        c.position = new Vector3(0, 1.9f, -10.6f); c.LookAt(new Vector3(0, 1.4f, 0)); g.world.Jump(); g.world.Tick(new Vector3(0, 0, -9), 0); log.Append("cost in Hall (entrance): "); Speed(); c.SetPositionAndRotation(a, t); g.world.Jump(); g.world.Tick(h, 0);
    }

    /// Looks all round from a grid of places in every room against a bright background. Background that shows only while other rooms are hidden means the list of visible rooms is too short; background that shows anyway is a hole to the outside.
    void Gaps()
    {
        var c = g.rig.cam; var tr = c.transform; var at0 = tr.position; var q0 = tr.rotation; var flags = c.clearFlags; var bg = c.backgroundColor; float fov = c.fieldOfView; var hud = g.hud.GetComponent<Canvas>(); hud.enabled = false; c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = new Color(1, 0, 1); c.fieldOfView = 75; Shader.SetGlobalVector("_HeroAt", Vector4.zero);
        var small = new RenderTexture(192, 108, 24, RenderTextureFormat.ARGB32); var t = new Texture2D(192, 108, TextureFormat.RGB24, false); int shown = 0; var gateAt = g.gate.position; g.gate.position += Vector3.up * 6.1f; // as it stands once the Mason is down
        int Count(out Vector2 where) { c.targetTexture = small; c.Render(); RenderTexture.active = small; t.ReadPixels(new Rect(0, 0, 192, 108), 0, 0); int n = 0; where = Vector2.zero; var px = t.GetPixels32(); for (int i = 0; i < px.Length; i++) if (px[i].r > 110 && px[i].b > 110 && px[i].g < 70) { n++; where += new Vector2(i % 192, i / 192); } if (n > 0) where /= n; return n; }
        foreach (var r in g.world.rooms)
        {
            bool airy = r.outside || r.name == "Way"; if (r.name == "City") continue;
            int looks = 0, bad = 0, worst = 0, leaks = 0, leak = 0; string sample = "", hole = "", lacks = "";
            for (int ix = 0; ix < 4; ix++) for (int iz = 0; iz < 5; iz++)
            {
                var b = r.space; var p = new Vector3(Mathf.Lerp(b.min.x + 1.2f, b.max.x - 1.2f, ix / 3f), 0, Mathf.Lerp(b.min.z + 1.2f, b.max.z - 1.2f, iz / 4f)); if (!Physics.Raycast(new Vector3(p.x, airy ? 5.9f : r.name == "Hall" ? 4 : Mathf.Min(b.max.y - .2f, -.9f + (r.name == "Stairs" ? 4 : 0)), p.z), Vector3.down, out var hit, 12, 1 << 6) || airy && r.outside && hit.point.y > 4.7f || !airy && r.name != "Hall" && r.name != "Stairs" && hit.point.y > -5.2f) continue; p.y = hit.point.y + 1.8f; if (Physics.CheckSphere(p, .25f, 1 << 6) || g.world.At(p) != r || r.name == "Hall" && new Vector2(p.x, p.z).magnitude > 11) continue;
                for (int y = 0; y < 8; y++)
                {
                    looks++; tr.SetPositionAndRotation(p, Quaternion.Euler(y % 2 == 0 ? 4 : -14, y * 45, 0)); foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(true); int all = Count(out var w0); foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(World.Seen(r, q, true)); int some = Count(out var w1);
                    if (all > leak && r.name != "Hall" && !airy) { if (all > 15 && shown < 12) { shown++; c.targetTexture = null; foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(true); Shoot($"hole_{r.name}"); } leak = all; var ray = c.ViewportPointToRay(new Vector3(w0.x / 192, w0.y / 108, 0)); hole = $"from {p} towards {ray.direction}"; } if (all > 0) leaks++;
                    if (some <= all + 3) continue; bad++; foreach (var q in g.world.rooms) if (q.root && !q.root.activeSelf) { q.root.SetActive(true); if (Count(out _) < some - 3 && !lacks.Contains(q.name)) lacks += q.name + " "; q.root.SetActive(false); }
                    if (some - all > worst) { worst = some - all; sample = $"from {p}, turned {y * 45}"; if (shown < 12 && worst > 60) { shown++; foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(World.Seen(r, q, true)); c.targetTexture = null; Shoot($"gap_{r.name}"); } }
                }
            }
            log.AppendLine($"gaps in {r.name}: {looks} looks, {bad} show a hidden room (worst {worst * 100f / (192 * 108):0.0}% of the picture {sample}), missing in its list: {(lacks == "" ? "none" : lacks)}; {leaks} looks see outside even with everything shown, worst {leak} of 20736 points {hole}");
        }
        g.gate.position = gateAt; RenderTexture.active = null; c.targetTexture = null; c.clearFlags = flags; c.backgroundColor = bg; c.fieldOfView = fov; hud.enabled = true; tr.SetPositionAndRotation(at0, q0);
    }

    /// Pictures of every room from fixed places, with everything shown.
    void Views()
    {
        foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(true); var c = g.rig.cam.transform; var a = c.position; var t = c.rotation;
        for (int i = 0; i < g.viewNames.Length; i++) { if (!Mine(g.viewNames[i])) continue; c.position = g.viewFrom[i]; c.LookAt(g.viewTo[i]); g.world.Jump(); g.world.Peek(g.viewFrom[i]); Bare("view_" + g.viewNames[i]); }
        c.SetPositionAndRotation(a, t); 
        g.world.Jump(); g.world.Tick(g.hero.Pos, 0);      // the room has to be known again before anything asks for it
    }
}
