using System.Collections.Generic;
using UnityEngine;

/// Part 26: one look at the Grand Marshal and the scuffs, with a hero who can't fall: at work, in each of its moves, every stage to the end.
public partial class Bot
{
    IEnumerator<Pad> Parade()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; new[] { 2, 2, 1, 2 }.CopyTo(Traits.Fitted, 0); g.mason.Down(); h.Rest(); foreach (var x in Wait(9)) yield return x;
        Marshal m = null; foreach (var r in g.robots) if (r is Marshal q) m = q; Is(m, "the Grand Marshal is there"); if (!m) yield break; var said = new List<string>(); float began = 0; m.Happened += e => { said.Add(e); log.AppendLine($"{Time.time - began:0.0} {e}   stage {m.stage} health {m.health:0} hero {h.hitsTaken} hit"); };
        // The pack first
        Scuff near = null; foreach (var r in g.robots) if (r is Scuff s && !near) near = s; Is(near, "the scuffs are there");
        if (near)
        {
            Stand(near.Pos + new Vector3(-6, 0, -3), near.Pos); foreach (var x in Wait(.5f)) yield return x; Shoot("scuffs_far"); From("scuffs_near", near.Pos + new Vector3(-2.2f, 1.1f, -1.2f), near.Pos + Vector3.up * .35f); int n = 0, k = 0; float hit = 0;
            for (float t = 0; t < 16; t += Time.deltaTime) { h.health = h.maxHealth; Scuff c = null; float b = 99; foreach (var r in g.robots) if (r is Scuff s && !s.Ending && Vector3.Distance(s.Pos, h.Pos) < b) { b = Vector3.Distance(s.Pos, h.Pos); c = s; } if (!c) break; var d = c.Pos - h.Pos; g.rig.yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; hit -= Time.deltaTime; bool go = t > 3 && b < 2.1f && hit < 0; if (go) hit = .75f; if (++n % 75 == 0 && k < 10) Shoot("scuffs_" + k++); yield return Press(x => { x.p.light = go; if (b > 3 && t > 3) x.p.move = Vector2.up; }); }
            int left = 0; foreach (var r in g.robots) if (r is Scuff s && !s.Ending) left++; log.AppendLine($"scuffs left {left}, hero hit {h.hitsTaken} times"); foreach (var x in Wait(1)) yield return x; Shoot("scuffs_after");
        }
        foreach (var r in g.robots) { if (r is Scuff || r is Polisher || r is Courier) r.gameObject.SetActive(false); if (r is Drummer && r.awake) r.gameObject.SetActive(false); }
        h.Rest(); Stand(m.Pos + new Vector3(1.5f, 0, -13), m.Pos); foreach (var x in Wait(3)) yield return x; Shoot("marshal_work"); var at = m.Pos + Vector3.up * 1.3f; From("marshal_front", at + new Vector3(1.2f, .3f, -4), at); From("marshal_side", at + new Vector3(4, .3f, -1), at); From("marshal_back", at + new Vector3(1.5f, .8f, 3.6f), at);
        int shot = 0; float every = 0, rest = 0; string was = ""; began = Time.time; h.hitsTaken = 0;
        for (float t = 0; t < 200 && !m.Gone; t += Time.deltaTime)
        {
            h.health = h.maxHealth; h.foe = m; var d = m.Pos - h.Pos; d.y = 0; g.rig.yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; rest -= Time.deltaTime; bool pull = h.CanUnbolt, go = !pull && !m.Loose && d.magnitude < 2.4f && rest < 0 && !h.Busy; if (go) rest = .9f; bool walk = d.magnitude > (m.Loose ? 1.5f : 2.1f); if (pull && rest > .2f) rest = 0;
            if (m.cur != null && m.cur.name != was && !m.Loose) { was = m.cur.name; every = .55f; } if ((every -= Time.deltaTime) < 0 && shot < 64) { every = 1.6f; if (shot % 2 == 0) Shoot($"marshal_{shot:00}_{m.cur?.name}"); else { var mid = (m.Pos + h.Pos) / 2 + Vector3.up * 1.2f; From($"marshal_{shot:00}_{m.cur?.name}", mid + Vector3.Cross(Vector3.up, d.normalized) * 4.4f + Vector3.up * .5f, mid); } shot++; }
            yield return Press(x => { x.p.use = pull; x.p.light = go; if (walk) x.p.move = Vector2.up; });
        }
        foreach (var x in Wait(3)) yield return x; Shoot("marshal_over"); at = m.Pos + Vector3.up * .5f; From("marshal_down", at + new Vector3(2.4f, 1.6f, -3), at); Is(m.Gone, "the Grand Marshal can be beaten", $"stage {m.stage} health {m.health:0}"); Is(m.stage == 3, "through three stages"); Is(Save.Now.Has("Marshal"), "and the game remembers it"); log.AppendLine($"fight {Time.time - began:0} s, hero hit {h.hitsTaken} times, {said.Count} events");
    }
}
