using System;
using System.Collections.Generic;
using UnityEngine;

/// Part 29: one look at the shortcut over City Hall's steps (the float seen from both sides, its bolt pulled, rolling, and standing aside after a new start), and at the camera in the corridor beside home.
public partial class Bot
{
    IEnumerator<Pad> Shortcut()
    {
        foreach (var x in Wait(1)) yield return x; foreach (var x in Pick("Begin")) yield return x; foreach (var x in Wait(1)) yield return x; var h = g.hero; foreach (var x in g.robots) x.gameObject.SetActive(false);
        // The corridor: back to the wall, then once round
        float most = 0; var near = new Vector3(-7.5f, -5.35f, -52.85f); foreach (var spot in new[] { near, new Vector3(-7.5f, -5.35f, -53.95f) }) { Stand(spot, spot + Vector3.back); foreach (var x in Wait(.6f)) yield return x; var last = Rig.Eye; for (int i = 0; i < 120; i++) { yield return Press(b => b.p.look = new Vector2(3, 0)); float j = Vector3.Distance(Rig.Eye, last); last = Rig.Eye; if (j > most) most = j; if (i % 10 == 0) Shoot($"corridor_{(spot == near ? "wall" : "middle")}_{i * 3:000}"); } } Is(most < .5f, "the camera doesn't jump in the corridor", $"{most:0.00} m in one frame");
        g.mason.Down(); h.Rest(); foreach (var x in Wait(9)) yield return x; var f = g.wagon.transform; var back = Spot1("stuck"); var bolt = Spot1("float"); var start = f.position; Vector3 m = g.wagon.GetComponent<Renderer>().bounds.center;
        From("float_far", new Vector3(-3, 4.9f, 48), m); From("float_back", m + new Vector3(-2.2f, .9f, -3.6f), m); Stand(back.transform.position, back.transform.position + back.transform.forward); foreach (var x in Wait(.8f)) yield return x; Is(g.Near == back, "from City Hall's side the float can be pushed"); Shoot("float_push"); yield return Press(b => b.p.use = true); foreach (var x in Wait(.3f)) yield return x; Shoot("float_stuck"); Is(f.position == start, "and doesn't move");
        var feet = bolt.transform.position; if (Physics.Raycast(feet + Vector3.up * 1.5f, Vector3.down, out var hit, 4, 1 << 6)) feet = hit.point; Stand(feet - bolt.transform.forward * .5f + Vector3.up * .05f, feet); foreach (var x in Wait(.8f)) yield return x; Is(g.Near == bolt, "from the steps its bolt is offered", g.Near ? g.Near.kind : "nothing"); Shoot("float_bolt"); var n = bolt.thing.GetComponent<Renderer>().bounds.center; From("float_bolt_near", n + new Vector3(.5f, .25f, 1.5f), n);
        yield return Press(b => b.p.use = true); float t = 0; for (int i = 0; i < 24; i++) { while (t < .4f * (i + 1)) { t += Time.deltaTime; yield return Press(b => { }); } Shoot($"float_roll_{i:00}"); if (i % 4 == 2) From($"float_roll_{i:00}_side", h.Pos + new Vector3(4.2f, 2.4f, 2.6f), h.Pos + new Vector3(.6f, .9f, -1)); }
        foreach (var x in Wait(2)) yield return x; var end = f.position; Is((end - start).magnitude > 4 && bolt.done && back.done && Save.Now.Has(bolt.title), "the float stands aside and that is saved", $"{(end - start).magnitude:0.00} m"); m = g.wagon.GetComponent<Renderer>().bounds.center; From("float_aside", new Vector3(-3, 4.9f, 48), new Vector3(0, 5, 38)); From("float_aside_back", new Vector3(-3.5f, 6.1f, 35), new Vector3(3, 5, 40));
        // Up the steps, through where it stood and in at City Hall's door
        Stand(new Vector3(-1.2f, 3.35f, 43.2f), new Vector3(-1.2f, 3.35f, 36)); for (t = 0; t < 3.5f && h.Pos.z > 35.6f; t += Time.deltaTime) yield return Press(b => b.p.move = Vector2.up); Is(h.Pos.z < 36.2f && h.Pos.y > 4.3f, "the way up the steps is free", "" + h.Pos); Shoot("float_through");
        g.Enter(Game.Mode.Story); foreach (var x in Wait(1)) yield return x; Is((g.wagon.transform.position - end).magnitude < .01f && !bolt.thing.activeSelf, "after coming back it still stands aside");
    }
}
