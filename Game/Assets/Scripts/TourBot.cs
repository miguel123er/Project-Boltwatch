using System.Collections.Generic;
using UnityEngine;

/// Part 32: once through everything behind the square, with a hero who can't fall: the harbor gate, pictures of every view, the quay's latch and clock, the Stevedore to its end, Cathedral Street, the lift, the clock on the ledge and the boss up there, if it is in.
public partial class Bot
{
    IEnumerator<Pad> Pace(string n) { int f = Time.frameCount; float t = Time.realtimeSinceStartup; foreach (var x in Wait(1.5f)) yield return x; log.AppendLine($"     {n}: {(Time.realtimeSinceStartup - t) * 1000 / (Time.frameCount - f):0.0} ms a frame"); }
    static bool Clear(Vector3 a, Vector3 b) => !Physics.Linecast(a, b, 1 << 6, QueryTriggerInteraction.Ignore);

    /// Fights one boss to its end and takes pictures of its moves.
    IEnumerator<Pad> Beat(Small m, string n, float most, int pics)
    {
        var h = g.hero; var said = new List<string>(); float began = Time.time, every = 0, rest = 0; string was = ""; int shot = 0; h.hitsTaken = 0; m.Happened += e => { said.Add(e); log.AppendLine($"     {Time.time - began:0.0} {e}, health {m.health:0}, hero hit {h.hitsTaken}"); };
        for (float t = 0; t < most && !m.Gone; t += Time.deltaTime)
        {
            h.health = h.maxHealth; h.foe = m; var d = m.Pos - h.Pos; d.y = 0; var side = m.Loose ? m.transform.forward * m.Grip + m.transform.right * m.Aside - d.normalized * 0 : Vector3.zero; if (m.Loose) { d = m.Pos + side - h.Pos; d.y = 0; } var look = m.Pos - h.Pos; g.rig.yaw = Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg; rest -= Time.deltaTime; bool pull = h.CanUnbolt, go = !pull && !m.Loose && d.magnitude < m.Bulk + .7f && rest < 0 && !h.Busy; if (go) rest = .9f; bool walk = d.magnitude > (m.Loose ? .5f : m.Bulk + .3f);
            if (m.cur != null && m.cur.name != was && !m.Loose) { was = m.cur.name; every = .6f; } if ((every -= Time.deltaTime) < 0 && shot < pics) { every = 2.2f; if (shot % 2 == 0) Shoot($"{n}_{shot:00}_{m.cur?.name}"); else { var mid = (m.Pos + h.Pos) / 2 + Vector3.up * 1.5f; From($"{n}_{shot:00}_{m.cur?.name}", mid + Vector3.Cross(Vector3.up, look.normalized) * 6 + Vector3.up * .8f, mid); } shot++; }
            var go2 = Quaternion.Euler(0, -g.rig.yaw, 0) * d.normalized; yield return Press(x => { x.p.use = pull; x.p.light = go; if (walk) x.p.move = new Vector2(go2.x, go2.z); });
        }
        foreach (var x in Wait(3)) yield return x; Shoot(n + "_over"); Is(m.Gone, n + " can be beaten", $"health {m.health:0}"); log.AppendLine($"     {n}: {Time.time - began:0} s, hero hit {h.hitsTaken} times");
    }

    IEnumerator<Pad> Beyond()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; new[] { 2, 2, 2, 2 }.CopyTo(Traits.Fitted, 0); g.mason.Down(); h.Rest(); foreach (var x in Wait(6)) yield return x;
        // The gate to the harbor: shut, then open
        var q0 = new Vector3(-14, 3.35f, 58.5f); Stand(q0, q0 + Vector3.left * 5); foreach (var x in Wait(1)) yield return x; Shoot("harbor_gate_shut"); Is(!Clear(h.Pos + Vector3.up, h.Pos + Vector3.up + Vector3.left * 8), "the harbor gate is shut"); foreach (var x in Pace("square, harbor gate shut")) yield return x;
        Save.Now.Add("Mason"); Save.Now.Add("Marshal"); foreach (var x in Wait(3.2f)) yield return x; Shoot("harbor_gate_open"); Is(Clear(h.Pos + Vector3.up, h.Pos + Vector3.up + Vector3.left * 8), "it opens when the Marshal is down"); foreach (var x in Pace("square, harbor gate open")) yield return x; float t; for (t = 0; t < 5 && h.Pos.x > -28; t += Time.deltaTime) yield return Press(b => { b.p.move = Vector2.up; b.p.sprint = true; }); Is(h.Pos.x < -27, "the hero walks through it", "" + h.Pos); Shoot("harbor_street");
        foreach (var r in g.robots) r.gameObject.SetActive(false);
        // Every view of the new areas, with the hero standing under it so that its rooms are there
        for (int i = 0; i < g.viewNames.Length; i++) { var n = g.viewNames[i]; if (!n.StartsWith("sq_ha_") && !n.StartsWith("hi_")) continue; var e = g.viewFrom[i]; if (Physics.Raycast(e, Vector3.down, out var f, 30, 1 << 6)) h.Place(f.point + Vector3.up * .05f, 0); g.rig.Snap(); for (int k = 0; k < 5; k++) yield return new Pad(); From(n, e, g.viewTo[i]); }
        foreach (string title in new[] { "Harbor office", "Cathedral ledge" })
        {
            var c = Spot1("clock", title); Is(c, "a clock: " + title); if (!c) continue; bool put = false; foreach (float d in new[] { .9f, 1.1f, 1.3f }) if (!put) put = Put(c.transform.position, d); foreach (var x in Wait(.8f)) yield return x; Is(g.Near == c, title + ": the clock can be used", g.Near ? g.Near.kind + " " + g.Near.title : "nothing"); Shoot("clock_" + title); foreach (var x in Pace(title)) yield return x;
        }
        var latch = Spot1("latch"); Is(latch, "the quay's latch"); if (latch) { var s = latch.transform; Stand(s.position - s.forward * .2f, s.position + s.forward); foreach (var x in Wait(.6f)) yield return x; Shoot("latch"); log.AppendLine($"     latch: near {(g.Near ? g.Near.kind : "nothing")}"); yield return Press(b => b.p.use = true); foreach (var x in Wait(3.2f)) yield return x; Shoot("latch_open"); Is(latch.done, "the latch opens from its side"); }
        // The Stevedore
        Small crane = null, bell = null; foreach (var r in g.robots) { var n = r.GetType().Name; if (n == "Stevedore") crane = r; if (n == "Bellringer") bell = r; }
        Is(crane, "the Stevedore is there"); if (crane)
        {
            crane.gameObject.SetActive(true); crane.Return(); h.Rest(); var to = crane.transform.forward; Stand(crane.Pos + to * 11, crane.Pos); foreach (var x in Wait(1.5f)) yield return x; Shoot("crane_work"); var at = crane.Pos + Vector3.up * 2; From("crane_front", at + to * 6 + crane.transform.right * 2, at); From("crane_side", at + crane.transform.right * 6.5f + Vector3.up * .5f, at); From("crane_back", at - to * 5.5f + Vector3.up, at); foreach (var x in Pace("crane yard")) yield return x; foreach (var x in Beat(crane, "crane", 240, 46)) yield return x; Is(Save.Now.Has("Stevedore"), "the game remembers the Stevedore");
        }
        // Up to the cathedral
        Stand(new Vector3(0, 3.35f, 79), new Vector3(0, 3.35f, 90)); foreach (var x in Wait(5)) yield return x; Shoot("cathedral_gate"); Is(Save.Now.Has("Cathedral Street"), "the gate to Cathedral Street opens after the Stevedore"); for (t = 0; t < 6 && h.Pos.z < 92; t += Time.deltaTime) yield return Press(b => b.p.move = Vector2.up); Is(h.Pos.z > 88, "the hero walks up Cathedral Street", "" + h.Pos); Shoot("cathedral_street");
        var lever = Spot1("lift"); Is(lever, "the lift"); if (lever) { h.Place(lever.transform.position + lever.transform.forward * -.5f + Vector3.up * .05f, 0); g.rig.Snap(); foreach (var x in Wait(1)) yield return x; Shoot("lift_up"); float y = h.Pos.y; log.AppendLine($"     lift: near {(g.Near ? g.Near.kind : "nothing")} at {h.Pos}"); yield return Press(b => b.p.use = true); foreach (var x in Wait(4)) yield return x; Shoot("lift_ride"); foreach (var x in Wait(10)) yield return x; Shoot("lift_down"); Is(h.Pos.y < y - 8, "the lift takes the hero down", $"{y:0.0} to {h.Pos.y:0.0}"); }
        if (bell) { bell.gameObject.SetActive(true); bell.Return(); h.Rest(); var to = bell.transform.forward; Stand(bell.Pos + to * 10, bell.Pos); foreach (var x in Wait(1.5f)) yield return x; Shoot("bell_work"); var at = bell.Pos + Vector3.up * 1.8f; From("bell_front", at + to * 5.5f + bell.transform.right * 2, at); From("bell_back", at - to * 5 + Vector3.up, at); foreach (var x in Beat(bell, "bell", 240, 46)) yield return x; Is(Save.Now.Has("Bellringer"), "the game remembers the Bellringer"); }
        // Coming back to a clock out there
        Save.Now.place = 3; g.Enter(Game.Mode.Story); foreach (var x in Wait(1.5f)) yield return x; Shoot("back_at_harbor"); var o = Spot1("clock", "Harbor office"); Is(o && Vector3.Distance(h.Pos, o.transform.position) < 3, "coming back to the harbor's clock", "" + h.Pos);
    }
}
