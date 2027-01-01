using System.Collections.Generic;
using UnityEngine;

/// The test bot's walk from the cradle to the Mason: follows the route, fights what wakes up, opens, collects, clocks in and fits its bolts.
public partial class Bot
{
    public static bool Lab => on && style == "lab"; int step, kinds; float stillT, rollT, swingT2, readT; Vector3 still; bool viewed, read; string room = ""; readonly HashSet<string> seenMoves = new HashSet<string>(); float roomT; int fights;

    Pad Walk(float dt)
    {
        var p = new Pad(); var h = g.hero; if (!viewed && frame == 5) { viewed = true; if (shots && run == 0) Views(); }
        if (g.world.now != null && g.world.now.name != room) { room = g.world.now.name; roomT = clock; Note("enters " + room); } if (shots && roomT > 0 && clock > roomT + 1.2f) { roomT = -1; Shoot($"walk_{room}_{run}"); }
        if (h.Pos.y < -6.2f) { log.AppendLine($"ERROR fell through the floor at {still}"); Finish(); return p; }
        if (g.state == Game.State.Clock) { kinds++; if (kinds == 20) Shoot("menu_clock_" + run); if (kinds == 30 && Save.Now.bolts > 0) { p.more = true; kinds = Save.Now.bolts > 1 ? 28 : 31; } if (kinds > 60) p.use = true; return p; }
        if (g.state != Game.State.Play) return p; rollT -= dt; swingT2 -= dt;
        Polisher foe = null; float b = 9; foreach (var x in g.polishers) if (x.awake && !x.Ending && Mathf.Abs(x.Pos.y - h.Pos.y) < 1.5f) { float d = Vector3.Distance(x.Pos, h.Pos); if (d < b && !Physics.Linecast(x.Pos + Vector3.up, h.Pos + Vector3.up, 1 << 6)) { b = d; foe = x; } }
        if (foe) return Brawl(p, dt);
        var spot = g.Near; if (spot && (spot.kind == "hatch" || spot.kind == "bolt" || spot.kind == "clock" && Save.Now.place == 0)) { if (frame % 10 == 0) p.use = true; return p; }
        if (spot && spot.kind == "note" && !read) { read = true; readT = .7f; p.use = true; return p; } if (readT > 0) { readT -= dt; if (readT <= 0) { Shoot("note_" + run); p.use = true; } return p; }
        if (g.route.Length <= step) { p.move = Vector2.up; return p; } var to = g.route[step] - h.Pos; to.y = 0; if (to.magnitude < .8f) { step++; return p; }
        Look(ref p, to, dt); var l = Quaternion.Inverse(Quaternion.Euler(0, g.rig.yaw, 0)) * to.normalized; p.move = new Vector2(l.x, l.z); stillT += dt; if ((h.Pos - still).magnitude > .8f) { still = h.Pos; stillT = 0; } if (stillT > 4) { Note($"STUCK on the way to point {step} at {h.Pos}"); log.AppendLine($"STUCK run {run} point {step} at {h.Pos}"); Shoot($"stuck_{step}_{run}"); stillT = 0; step++; }
        return p;
    }
    void Look(ref Pad p, Vector3 to, float dt) { float want = Mathf.DeltaAngle(g.rig.yaw, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg); p.look.x = Mathf.Clamp(want, -240 * dt, 240 * dt); }

    Pad Brawl(Pad p, float dt)
    {
        var h = g.hero; if (!(h.foe is Polisher m) || m.Ending || !m.awake) { return p; } var to = m.Pos - h.Pos; to.y = 0; float d = to.magnitude; if (!h.locked) p.lockOn = frame % 20 == 0; if (h.CanUnbolt) { p.use = true; return p; }
        if (shots) foreach (var x in g.polishers) if (x.cur != null && x.awake) { string k = null; var c = x.cur; if (c.active.Length == 2) k = x.t > c.active[0] - .1f && x.t < c.active[0] ? "windup_" + c.name : x.t > c.active[0] + .04f && x.t < c.active[1] ? "strike_" + c.name : null; else if (x.Ending) k = x.t > c.length * .75f ? "down_" + c.name : x.t > .3f ? "falls_" + c.name : null; else if (x.Loose) k = "buckled"; if (k != null && seenMoves.Add(k)) Shoot("polisher_" + k); }
        if (h.Unbolting) { if (shots && seenMoves.Add("pull" + (int)(h.t * 3))) Shoot("polisher_pull_" + (int)(h.t * 3)); return p; }
        foreach (var x in g.polishers) { var v = x.Pos - h.Pos; float inc = x.Incoming; if (x.awake && inc >= 0 && inc < .13f && v.magnitude < (x.Unblockable ? 5 : 2.6f) && rollT <= 0) { rollT = .7f; if (r.NextDouble() < .7) { p.roll = true; p.move = new Vector2(r.NextDouble() < .5 ? -1 : 1, .1f); return p; } } }
        if (h.health < 40 && h.flasks > 0 && d > 2) { p.heal = frame % 15 == 0; return p; }
        if (Traits.Jolt && h.coil >= 100 && d < 3) { p.jolt = true; return p; }
        if (d > 1.55f) p.move = new Vector2(0, 1); else if (h.stamina > 30 && swingT2 <= 0) { swingT2 = .12f; p.light = true; } return p;
    }

    /// Pictures of every room from fixed places, with everything shown.
    void Views()
    {
        foreach (var q in g.world.rooms) if (q.root) q.root.SetActive(true); var c = g.rig.cam.transform; var a = c.position; var t = c.rotation;
        for (int i = 0; i < g.viewNames.Length; i++) { c.position = g.viewFrom[i]; c.LookAt(g.viewTo[i]); g.world.Jump(); g.world.Peek(g.viewFrom[i]); Shoot("view_" + g.viewNames[i]); }
        c.SetPositionAndRotation(a, t); g.world.Jump();
    }
}
