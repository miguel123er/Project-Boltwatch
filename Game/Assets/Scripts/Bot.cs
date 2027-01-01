using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.SceneManagement;

/// Plays the fight by itself for silent tests. Only runs when the game is started with -autotest.
/// Add -realtime to run on the real clock, the way a player gets it.
/// Add -big for 2560x1440 pictures, and -nofeet to switch the foot lock off for a comparison.
/// Add -bursts for 16 pictures over one whole slam, 16 over the three light swings, and 12 each of the moves in Series.
/// Game.exe -batchmode -autotest careful|average|careless|block|show -runs 5 -out folder [-shots]
public partial class Bot : MonoBehaviour
{
    static string style, outDir; static int runs, run; static bool shots, live, bursts, big, loose; static readonly StringBuilder log = new StringBuilder(); static bool on, parsed;
    Game g; float react, decide, clock, shotT, held, handled = -9; string plan = ""; Clip seen; System.Random r; int frame, errors; readonly List<string> events = new List<string>(); RenderTexture rt; HashSet<string> taken = new HashSet<string>(); float minSlam = 9, maxGap;

    public static string Style => on ? "bot " + style : null;

    public static void Setup(Game game)
    {
        if (!parsed)
        {
            parsed = true; var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, "-autotest"); on = i >= 0; if (!on) return; style = a[i + 1]; runs = Arg(a, "-runs", 3); outDir = Text(a, "-out", "."); shots = Array.IndexOf(a, "-shots") >= 0; live = Array.IndexOf(a, "-realtime") >= 0; bursts = Array.IndexOf(a, "-bursts") >= 0; big = Array.IndexOf(a, "-big") >= 0; loose = Array.IndexOf(a, "-nofeet") >= 0; Directory.CreateDirectory(outDir);
            Stats.Folder = outDir; Save.Folder = Text(a, "-save", outDir); part = Arg(a, "-part", 1); fit = Text(a, "-fit", ""); Sound.Mute = true; Application.logMessageReceived += (m, s, t) => { if (t == LogType.Error || t == LogType.Exception) log.AppendLine("ERROR " + m + " " + s); };
        }
        if (!on) return; if (!live) Time.captureDeltaTime = 1f / 60; else Application.targetFrameRate = 60; var b = game.gameObject.AddComponent<Bot>(); b.g = game; b.r = new System.Random(run * 77 + 5); game.mason.Seed(run * 31 + 7); UnityEngine.Random.InitState(run + 1); game.bot = b; b.react = style == "careful" ? .24f : style == "block" ? .15f : .34f;
    }
    static int Arg(string[] a, string n, int d) { int i = Array.IndexOf(a, n); return i >= 0 ? int.Parse(a[i + 1]) : d; }
    static string Text(string[] a, string n, string d) { int i = Array.IndexOf(a, n); return i >= 0 ? a[i + 1] : d; }

    public void Note(string e) { events.Add($"{clock:0.0}s {e} (hero {g.hero.health:0}, mason {g.mason.health:0})"); }

    public Pad Think(float dt)
    {
        if (Checks && !(Check(dt, out var told))) return told;
        QualitySettings.vSyncCount = 0; if ((Lab || Square) && !g.mason.awake) { clock += dt; frame++; if (clock > 600) { log.AppendLine("ERROR lab run took too long"); Finish(); return new Pad(); } if (g.state == Game.State.Lost && End(3)) { Finish(); return new Pad(); } return Walk(dt); }
        clock += dt; frame++; var p = new Pad(); var h = g.hero; var m = g.mason; if (shots) Watch(); if (bursts) { Burst(); foreach (var q in Series) Serie(q); } Music(); FlaskCheck(); Drift(); LegCheck(); HoldCheck(); ScarfCheck(); GuardCheck();
        var tip = m.Along("weapon", 1.35f).y; if (m.cur != null && m.cur.name == "slam" && m.t > 1.26f && m.t < 1.45f) minSlam = Mathf.Min(minSlam, tip);
        if (clock > (Lab ? 700 : 300) || g.state == Game.State.Won && clock > 0 && End(4) || g.state == Game.State.Lost && End(3)) { Finish(); return p; }
        if (g.state != Game.State.Play) return p;
        var to = m.Pos - h.Pos; to.y = 0; float d = to.magnitude; if (!h.locked && m.awake) p.lockOn = true;
        if (!m.awake) { var f = g.rig.transform.forward; f.y = 0; var l = Quaternion.Inverse(Quaternion.LookRotation(f)) * to.normalized; p.move = new Vector2(l.x, l.z); p.sprint = sprinting = bursts && run % 2 == 1; return p; } sprinting = false;
        if (h.CanUnbolt) { p.use = true; return p; }
        float inc = m.Incoming; bool near = d < 5.2f || m.cur != null && m.cur.name.StartsWith("charge");
        if (m.cur != seen) { seen = m.cur; handled = -9; double x = r.NextDouble(); plan = style == "careless" ? "none" : style == "block" ? (m.Unblockable ? "roll" : "block") : x < (style == "careful" ? .93 : .72) ? "roll" : x < .96 ? "block" : "none"; }
        bool danger = inc >= 0 && near && !m.Recovering;
        if (danger && plan != "none" && handled < 0)
        {
            float lead = plan == "roll" ? .12f : .11f; lead += (float)(r.NextDouble() - .5) * (style == "careful" ? .08f : .18f);
            if (inc <= lead) { handled = clock; if (plan == "roll") { p.roll = true; float s = m.cur.name == "sweep" ? -1 : 1; p.move = m.cur.name.StartsWith("charge") || m.cur.name == "slam" ? new Vector2(s, .2f) : m.cur.name == "stomp" ? new Vector2(0, -1) : new Vector2(s * .4f, 1); return p; } held = .45f; }
        }
        if (style == "show" && !danger && !(held > 0)) return Show(d, dt);
        if (held > 0) { held -= dt; p.block = true; return p; }
        if (style != "careless" && h.health < 45 && h.flasks > 0 && (!m.Attacking || m.Recovering) && d > 2) { p.heal = frame % 20 == 0; p.move = new Vector2(0, -1); return p; }
        if (style == "average" && !m.Loose && clock % 14 > 11) { if (!danger) p.move = new Vector2(.2f, -1); return p; }      // backs off now and then, to draw a charge
        float reach = m.Loose ? 2.4f : 2.05f; if (m.Loose) { var spot = m.Pos + m.transform.forward * 2.1f - h.Pos; spot.y = 0; var f = g.rig.transform.forward; f.y = 0; var l = Quaternion.Inverse(Quaternion.LookRotation(f)) * spot; p.move = new Vector2(l.x, l.z).normalized; return p; }
        bool open = m.Recovering || !m.Attacking; decide -= dt;
        if (d > reach + .25f) { if (!danger || style == "careless") p.move = new Vector2(0, 1); else if (d < 4.5f) p.move = new Vector2(.5f, .3f); }
        else if ((open || style == "careless") && h.stamina > (style == "careless" ? 2 : 38) && decide <= 0) { if (m.Recovering && m.cur.name == "slam" && m.t < 1.6f && r.NextDouble() < .7 || m.Recovering && style == "average" && r.NextDouble() < .3) { p.heavy = true; } else p.light = true; decide = style == "careless" ? .3f : .36f + (float)r.NextDouble() * .2f; }
        p.heavyHeld = false; return p;
    }
    // ---- style "show": goes through strafing with a change of direction, a backstep, the three light swings and a heavy one, over and over
    float showT; bool strafing; int showAt;
    Pad Show(float d, float dt)
    {
        var p = new Pad(); var h = g.hero; string n = h.cur != null ? h.cur.name : ""; showT += dt; strafing = false; void Next() { showT = 0; showAt = (showAt + 1) % 4; }
        if (showAt == 0) { strafing = n == ""; p.move = new Vector2(showT < 1.1f ? -1 : 1, d > 4 ? .5f : 0); if (showT > 2.3f) Next(); }
        else if (showAt == 1) { if (showT < .2f) return p; if (showT < .22f) p.roll = true; if (showT > .8f) Next(); }
        else if (d > 2.3f && n == "") { p.move = new Vector2(0, 1); showT = 0; }
        else if (showAt == 2) { p.light = frame % 6 == 0 && n != "light3"; if (n == "light3" && h.t > .9f || showT > 3) Next(); }
        else { p.heavy = showT < .03f; p.heavyHeld = showT < .75f; if (showT > 2.2f) Next(); }
        return p;
    }

    // ---- per move, every frame: how far the left hand is from the handle, and the lowest wrench end, hand and foot over the hero's floor
    class Hold { public float hand, head = 9, butt = 9, palm = 9, foot = 9; public int n; } static readonly SortedDictionary<string, Hold> holds = new SortedDictionary<string, Hold>();
    // How high the scarf ends climb beside the head, measured along the head itself: its joint is 0, the eyes 12, the top of the hair about 25 cm
    static readonly SortedDictionary<string, float[]> scarf = new SortedDictionary<string, float[]>(); Transform[] ends;
    void ScarfCheck()
    {
        var h = g.hero; if (clock < .5f) return; if (ends == null) { ends = new Transform[4]; for (int i = 0; i < 4; i++) ends[i] = h.Bone("tail" + (i + 1)); }
        string k = h.cur != null ? h.cur.name : h.locked ? "strafing" : "running and sprinting"; if (!scarf.TryGetValue(k, out var o)) scarf[k] = o = new[] { -9f, -9f, 9f, 0f }; var hd = h.Bone("head"); Vector3 mid = hd.position + hd.up * .11f; bool over = false;
        for (int i = 1; i <= 4; i++) { Vector3 p = i < 4 ? ends[i].position : ends[3].position + ends[3].up * .08f; float up = Vector3.Dot(p - hd.position, hd.up); o[0] = Mathf.Max(o[0], up); o[1] = Mathf.Max(o[1], p.y - hd.position.y); o[2] = Mathf.Min(o[2], Vector3.Distance(p, mid)); over |= up > .10f; }
        if (over) o[3]++;
    }
    void HoldCheck()
    {
        var h = g.hero; if (clock < .7f || h.cur != null && h.t < .15f) return; string k = h.cur != null ? h.cur.name : h.locked ? "strafing" : "moving"; if (!holds.TryGetValue(k, out var o)) holds[k] = o = new Hold(); o.n++; float y = h.Pos.y; Vector3 a = h.Along("weapon", 0), b = h.Along("weapon", .86f), l = h.Bone("hand.L").position, r = h.Bone("hand.R").position;
        o.hand = Mathf.Max(o.hand, Vector3.Cross(l - a, (b - a).normalized).magnitude); o.head = Mathf.Min(o.head, b.y - y); o.butt = Mathf.Min(o.butt, h.Along("weapon", -.25f).y - y); o.palm = Mathf.Min(o.palm, Mathf.Min(l.y, r.y) - y); o.foot = Mathf.Min(o.foot, Mathf.Min(h.Bone("foot.L").position.y, h.Bone("foot.R").position.y) - y);
    }

    float endT; bool End(float s) => (endT += Time.deltaTime) > s;

    void Watch()
    {
        var m = g.mason; var h = g.hero; string key = null; if (clock > .5f) key = "00_entrance"; if (clock > 2 && taken.Contains("00_entrance")) key = "01_approach";
        if (m.cur != null && m.awake) { if (m.cur.active.Length == 2 && m.t > m.cur.active[0] - .12f && m.t < m.cur.active[0]) key = "windup_" + m.cur.name; if (m.cur.active.Length == 2 && m.t > m.cur.active[1] - .03f && m.t < m.cur.active[1] + .05f) key = "strike_" + m.cur.name; if (m.cur.name == "charge" && m.t > .25f) key = "strike_charge"; if (m.cur.name == "notice" && m.t > 1) key = "02_notice"; if (m.cur.name == "enrage" && m.t > 1) key = "enrage"; if (m.cur.name == "kneel") key = "kneel"; if (m.cur.name == "stuck" && m.t > .5f) key = "stuck"; if (m.cur.name == "crash" && m.t > .4f) key = "crash"; if (m.cur.name == "death" && m.t > 3.3f) key = "zz_fallen"; }
        if (h.cur != null) { if (h.cur.name == "unbolt") key = h.t > 1.2f ? "unbolt_c" : h.t > .8f ? "unbolt_b" : h.t > .45f ? "unbolt_a" : key; else if (h.cur.active.Length == 2 && h.t > h.cur.active[0] + .05f && h.t < h.cur.active[1]) key = "hero_" + h.cur.name; else if ((h.cur.name == "roll" || h.cur.name == "parry" || h.cur.name == "knockdown" || h.cur.name == "heal" || h.cur.name == "guard_break" || h.cur.name == "heavy_charge" || h.cur.name == "hit" || h.cur.name == "block_hit") && h.t > .18f) key = "hero_" + h.cur.name; }
        if (run == 0 && frame == 4) { g.Pause(true); Shoot("menu_pause"); g.Pause(false); }
        if (g.state == Game.State.Lost && endT > 2.9f) key = "zz_lost"; if (g.state == Game.State.Won && endT > 3.5f) key = "zz_won"; if (key != null && taken.Add(key)) Shoot(key + "_" + run);
    }

    // ---- movement: 16 pictures over one uncut move, started over whenever it is cut short
    static bool slamDone, swingDone; int slamN, swingN; float slamT, swingT; bool third;
    // ---- twelve pictures each of these moves, from the side (burst_) and from the fight camera (fight_); it sprints to the Mason every second fight
    class Row { public string name; public float every, t; public int n, all = 12; }
    static readonly HashSet<string> pictured = new HashSet<string>(); bool sprinting;
    readonly Row[] Series = { new Row { name = "roll", every = .066f }, new Row { name = "run", every = .06f }, new Row { name = "sprint", every = .05f }, new Row { name = "counter", every = .082f }, new Row { name = "heal", every = .115f }, new Row { name = "walk", every = .11f },
        new Row { name = "strafe", every = .11f, all = 20 }, new Row { name = "chain", every = .12f, all = 18 }, new Row { name = "heavy", every = .12f, all = 18 }, new Row { name = "backstep", every = .034f }, new Row { name = "block_hit", every = .028f }, new Row { name = "guard_break", every = .08f }, new Row { name = "hit", every = .04f }, new Row { name = "knockdown", every = .135f }, new Row { name = "death", every = .2f } }; Vector3 heroWas, masonWas; float heroV, masonV; int vFrame = -1;
    void Serie(Row q)
    {
        var h = g.hero; var m = g.mason; if (vFrame != frame) { vFrame = frame; float d = Mathf.Max(.001f, Time.deltaTime); heroV = Vector3.Distance(h.Pos, heroWas) / d; masonV = Vector3.Distance(m.Pos, masonWas) / d; heroWas = h.Pos; masonWas = m.Pos; }
        if (pictured.Contains(q.name)) return; string n = h.cur != null ? h.cur.name : ""; bool on = q.name == "roll" ? n == "roll" : q.name == "strafe" ? n == "" && strafing : q.name == "chain" ? n.StartsWith("light") && (q.n > 0 || n == "light1" && h.t < .05f) : q.name == "heavy" ? n.StartsWith("heavy") && (q.n > 0 || n == "heavy_charge" && h.t < .05f) : q.name != "run" && q.name != "sprint" && q.name != "walk" ? n == q.name : q.name == "run" ? n == "" && !sprinting && heroV > 3 && heroV < 12 : q.name == "sprint" ? n == "" && sprinting && heroV > 5 : g.state == Game.State.Play && m.cur == null && masonV > .5f && masonV < 5;
        if (!on) { if (q.n >= (q.name == "walk" ? 8 : q.name == "chain" ? 15 : q.all * 5 / 6)) { pictured.Add(q.name); Note(q.name + " pictured, " + q.n); } q.n = 0; return; } if (q.n == 0) q.t = clock;
        if (clock >= q.t + q.n * q.every) { Actor a = q.name == "walk" ? m : (Actor)h; float s = a is Hero ? 1 : 1.9f; Shoot($"fight_{q.name}_{q.n:00}"); Side(a, s); Shoot($"burst_{q.name}_{q.n:00}"); g.rig.cam.transform.SetPositionAndRotation(camAt, camTurn); if (++q.n == q.all) { pictured.Add(q.name); Note(q.name + " pictured"); } }
    }
    Vector3 camAt; Quaternion camTurn;
    void Side(Actor a, float s) { var c = g.rig.cam.transform; camAt = c.position; camTurn = c.rotation; var look = a.Pos + Vector3.up * .85f * s; var r = a.transform.right; if (Vector3.Dot(-a.Pos, r) < 0) r = -r; c.position = a.Pos + (r + a.transform.forward * .35f).normalized * 3.1f * s + Vector3.up * 1.15f * s; c.LookAt(look); }

    // ---- the bottle shows while drinking and never otherwise
    Renderer bottle; int bottleShown, bottleWrong;
    void FlaskCheck() { if (!bottle) foreach (var r in g.hero.GetComponentsInChildren<Renderer>(true)) if (r.name == "Flask") bottle = r; if (bottle && bottle.enabled) { bottleShown++; if (g.hero.cur == null || g.hero.cur.name != "heal") bottleWrong++; } }

    // ---- how long after breaking a guard the Mason starts its next attack
    float brokeAt = -1, foeT; Clip foeClip; bool foeBusy, guardWas; readonly List<float> gaps = new List<float>(); static readonly List<float> allGaps = new List<float>();
    void GuardCheck()
    {
        var h = g.hero; var m = g.mason; bool down = h.cur != null && h.cur.name == "guard_break"; if (down && (!guardWas || h.t < .02f)) brokeAt = clock; guardWas = down;
        bool begun = m.Attacking && (!foeBusy || m.cur != foeClip && !(m.cur.name.StartsWith("charge") && foeClip != null && foeClip.name.StartsWith("charge")) || m.cur == foeClip && m.t < foeT - .1f); foeBusy = m.Attacking; foeClip = m.cur; foeT = m.t;
        if (begun && brokeAt >= 0) { float gap = clock - brokeAt; brokeAt = -1; if (!h.Dead) { gaps.Add(gap); allGaps.Add(gap); Note($"{m.cur.name} starts {gap:0.00}s after a broken guard"); } }
    }

    void Burst()
    {
        var m = g.mason; var h = g.hero;
        if (!slamDone)
        {
            bool on = m.cur != null && m.cur.name == "slam"; if (!on || m.t < slamT) slamN = 0; slamT = on ? m.t : 0;
            if (on && m.t >= slamN * m.cur.Free / 16) { Shoot($"burst_slam_{slamN:00}"); if (++slamN == 16) { slamDone = true; Note("slam pictured"); } }
        }
        if (!swingDone)
        {
            string n = h.cur != null ? h.cur.name : ""; if (swingN == 0) { if (n != "light1" || h.t > .03f) return; swingT = clock; third = false; } else if (n == "light3") third = true; else if (third ? n != "" : n != "light1" && n != "light2") { swingN = 0; return; }
            if (clock >= swingT + swingN * .13f) { Shoot($"burst_swings_{swingN:00}"); if (++swingN == 16) { if (third) { swingDone = true; Note("swings pictured"); } else swingN = 0; } }
        }
    }

    // ---- how far a foot that stands on the floor drifts during each move, in centimetres
    class Foot { public Actor a; public Transform t; public Vector3 was; public float low = 9, slid; public Clip clip; }
    Foot[] feet; readonly SortedDictionary<string, List<float>> drift = new SortedDictionary<string, List<float>>();
    void Drift()
    {
        if (feet == null) { var l = new List<Foot>(); foreach (var a in new Actor[] { g.hero, g.mason }) foreach (var n in new[] { "foot.L", "foot.R" }) l.Add(new Foot { a = a, t = a.Bone(n), was = a.Bone(n).position }); feet = l.ToArray(); return; }
        foreach (var f in feet)
        {
            var p = f.t.position; if (clock < .7f) f.low = Mathf.Min(f.low, p.y); float flat = f.a is Hero ? .012f : .03f;
            if (f.a.cur != f.clip) { if (f.clip != null && f.clip.active.Length == 2) { var k = (f.a is Hero ? "hero " : "mason ") + f.clip.name; if (!drift.TryGetValue(k, out var d)) drift[k] = d = new List<float>(); d.Add(f.slid * 100); } f.clip = f.a.cur; f.slid = 0; }
            if (p.y < f.low + flat && f.was.y < f.low + flat) { var v = p - f.was; v.y = 0; f.slid += v.magnitude; } f.was = p;
        }
    }

    // ---- legs, every frame after everything has moved them: share of frames with something odd
    class Legs { public Actor a; public Transform[] t; public Vector3[] ball = new Vector3[2], was = new Vector3[2]; public float[] low = { 9, 9 }, slid = new float[2]; public float size, len; public int frames, crossed, back, buried, hover, stretched; public int jumps; public float topJump, drift, topPop; public int moves, pops, lifted; public Clip clip; public BeforeFeet pre; public Vector3[] off = new Vector3[2]; }
    static readonly SortedDictionary<string, int> odds = new SortedDictionary<string, int>(); static void Odd(string k) { odds.TryGetValue(k, out int n); odds[k] = n + 1; }
    Legs[] legs; int odd, popLines, trace;
    void LegCheck()
    {
        if (legs == null)
        {
            if (loose) foreach (var a in new Actor[] { g.hero, g.mason }) a.GetComponent<Feet>().enabled = false;
            var l = new List<Legs>(); foreach (var a in new Actor[] { g.hero, g.mason }) l.Add(new Legs { a = a, size = a is Hero ? 1 : 1.9f, len = a is Hero ? .12f : .27f, t = new[] { a.Bone("thigh.L"), a.Bone("shin.L"), a.Bone("foot.L"), a.Bone("thigh.R"), a.Bone("shin.R"), a.Bone("foot.R") } }); legs = l.ToArray(); foreach (var b in legs) { b.pre = b.a.gameObject.AddComponent<BeforeFeet>(); b.pre.foot = new[] { b.t[2], b.t[5] }; b.pre.len = b.len; } for (int i = 0; i < 2; i++) foreach (var b in legs) b.was[i] = b.t[i * 3 + 2].position + b.t[i * 3 + 2].up * b.len; return;
        }
        foreach (var l in legs)
        {
            for (int i = 0; i < 2; i++) { l.ball[i] = l.t[i * 3 + 2].position + l.t[i * 3 + 2].up * l.len; if (clock < .7f) l.low[i] = Mathf.Min(l.low[i], l.ball[i].y - l.a.Pos.y); }
            if (shots && run == 0 && l.a is Hero && l.a.cur != null && (l.a.cur.name == "light3" || l.a.cur.name == "counter") && trace++ < 160) log.AppendLine($"   trace {l.a.cur.name} {clock:0.00} low {l.low[0] * 100:0.0} {l.low[1] * 100:0.0}, L h {(l.ball[0].y - l.a.Pos.y) * 100:0.0} at {l.ball[0].x * 100:0} {l.ball[0].z * 100:0}, R h {(l.ball[1].y - l.a.Pos.y) * 100:0.0} at {l.ball[1].x * 100:0} {l.ball[1].z * 100:0}");
            string who = l.a is Hero ? "hero" : "mason", doing = l.a.cur != null ? l.a.cur.name + (l.a.t < .12f ? " start" : "") : "move"; bool swung = l.a.cur != null && l.a.cur.active.Length == 2;
            if (l.a.cur != l.clip) { if (l.clip != null && l.clip.active.Length == 2) { l.drift += l.slid[0] + l.slid[1]; l.moves += 2; } l.clip = l.a.cur; l.slid[0] = l.slid[1] = 0; }
            if (clock > .7f && !l.a.FeetFree)
            {
                l.frames++; var f = l.a.transform.forward; var right = l.a.transform.right; string bad = null; float h0 = l.ball[0].y - l.a.Pos.y - l.low[0], h1 = l.ball[1].y - l.a.Pos.y - l.low[1];
                if (Vector3.Dot(l.ball[1] - l.ball[0], right) < -.06f * l.size) { l.crossed++; bad = "crossed"; } if (h0 > .07f * l.size && h1 > .07f * l.size) { l.hover++; bad = "hover"; if (l.a is Hero) Odd("both up in " + doing); } if (Mathf.Min(h0, h1) < -.04f * l.size) { l.buried++; bad = "buried"; if (l.a is Hero) Odd("buried in " + doing); }
                for (int i = 0; i < 2; i++)
                {
                    Vector3 h = l.t[i * 3].position, k = l.t[i * 3 + 1].position, a = l.t[i * 3 + 2].position; float u = (k - h).magnitude, v = (a - k).magnitude, c = (a - h).magnitude; var line = Vector3.Lerp(h, a, u / (u + v)); if (Vector3.Dot(k - line, f) < -.05f * l.size) { l.back++; bad = "back"; } if (c > (u + v) * .9992f) l.stretched++;
                    var d = l.ball[i] - l.was[i]; if (d.magnitude > .16f * l.size) { l.jumps++; bad = "jump"; if (l.a is Hero) Odd("foot over 16 cm a frame in " + doing); } l.topJump = Mathf.Max(l.topJump, d.magnitude); float y = l.ball[i].y - l.a.Pos.y - l.low[i]; d.y = 0; if (swung && y < .015f * l.size) l.slid[i] += d.magnitude;
                }
                // What the foot lock adds to the animation, and how suddenly that changes
                for (int i = 0; i < 2; i++)
                {
                    var o = l.ball[i] - l.pre.ball[i]; float pop = (o - l.off[i]).magnitude;
                    if (pop > .06f * l.size && l.pre.ready) { l.pops++; l.topPop = Mathf.Max(l.topPop, pop); if (popLines++ < 60) log.AppendLine($"   pop {who} {clock:0.00}s foot {i} {pop * 100:0} cm, offset {l.off[i]:0.00} to {o:0.00}, animated height {(l.pre.ball[i].y - l.a.Pos.y - l.low[i]) * 100:0} cm, foot pitch {l.pre.pitch[i]:0}, clip {l.a.cur?.name ?? "move"}"); }
                    if (o.y > .03f * l.size) l.lifted++;
                }
                if (bad != null && shots && odd < 24 && taken.Add($"{bad}{who}{(int)(clock / 5)}")) { odd++; Shoot($"legs_{bad}_{who}_{run}_{(int)(clock * 10):000}"); }
            }
            l.was[0] = l.ball[0]; l.was[1] = l.ball[1]; if (l.pre.ready) for (int i = 0; i < 2; i++) l.off[i] = l.ball[i] - l.pre.ball[i];
        }
    }
    string LegLines()
    {
        var b = new StringBuilder(); foreach (var l in legs) { float n = Mathf.Max(1, l.frames) / 100f; b.AppendLine($"   legs {(l.a is Hero ? "hero" : "mason")}: frames {l.frames}, crossed {l.crossed / n:0.0}%, knee back {l.back / n:0.0}%, buried {l.buried / n:0.0}%, both up {l.hover / n:0.0}%, full stretch {l.stretched / n:0.0}%, pops {l.pops}, top pop {l.topPop * 100:0} cm, lifted by the lock {l.lifted / n / 2:0.0}%, jumps {l.jumps}, top jump {l.topJump * 100:0} cm, ball drift per attack {l.drift * 100 / Mathf.Max(1, l.moves):0.0} cm over {l.moves}"); } return b.ToString();
    }

    // ---- once per fight: are both fight layers loaded and on the same sample?
    bool heard; float heardAt = -1;
    void Music()
    {
        if (heard || !g.mason.awake) return; if (heardAt < 0) heardAt = Time.realtimeSinceStartup; if (Time.realtimeSinceStartup < heardAt + .6f) return; heard = true; var s = "music:";
        foreach (var a in g.sound.GetComponentsInChildren<AudioSource>()) if (a.name != "voice") s += $" {a.name} {(a.clip ? a.clip.loadState.ToString() : "MISSING")} playing {a.isPlaying} at {a.timeSamples};"; events.Add(s);
    }

    void Shoot(string n)
    {
        if (SystemInfo.graphicsDeviceType == UnityEngine.Rendering.GraphicsDeviceType.Null) return;
        int W = big ? 2560 : Checks || Square ? 1920 : 1280, H = big ? 1440 : Checks || Square ? 1080 : 720;         if (!rt) rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32); var c = g.rig.cam; var all = new[] { g.hud.GetComponent<Canvas>(), g.menu.GetComponent<Canvas>() }; foreach (var canvas in all) { canvas.renderMode = RenderMode.ScreenSpaceCamera; canvas.worldCamera = c; canvas.planeDistance = .5f; } c.targetTexture = rt; Canvas.ForceUpdateCanvases(); c.Render(); c.targetTexture = null; foreach (var canvas in all) canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        var old = RenderTexture.active; RenderTexture.active = rt; var t = new Texture2D(W, H, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, W, H), 0, 0); t.Apply(); RenderTexture.active = old; File.WriteAllBytes(Path.Combine(outDir, n + ".png"), t.EncodeToPNG()); Destroy(t);
    }

    /// Rough cost of one frame at 1440p, including waiting for the graphics card.
    void Speed()
    {
        var big = new RenderTexture(2560, 1440, 24, RenderTextureFormat.ARGB32); var t = new Texture2D(1, 1, TextureFormat.RGB24, false); var c = g.rig.cam; c.targetTexture = big; var w = new System.Diagnostics.Stopwatch();
        for (int i = 0; i < 130; i++) { if (i == 10) w.Start(); c.Render(); RenderTexture.active = big; t.ReadPixels(new Rect(0, 0, 1, 1), 0, 0); } log.AppendLine($"drawing one 2560x1440 frame: {w.Elapsed.TotalMilliseconds / 120:0.00} ms"); RenderTexture.active = null; c.targetTexture = null;
    }

    bool done;
    void Finish()
    {
        if (done) return; done = true; var h = g.hero; var m = g.mason; var hits = new StringBuilder(); for (int i = 0; i < Mason.Names.Length; i++) if (m.landed[i] > 0) hits.Append($"{Mason.Names[i]} {m.landed[i]} ");
        log.AppendLine($"run {run} {style}: {(g.state == Game.State.Won ? "WON" : g.state == Game.State.Lost ? "LOST" : "TIMEOUT")} after {g.time:0.0}s, hero {h.health:0}, mason {m.health:0}, phase {m.phase}, hits taken {h.hitsTaken} ({hits.ToString().Trim()}), perfect blocks {h.parries}, counters {h.counters}, rolls {h.rolls}, landed {h.lightsLanded} light {h.heaviesLanded} heavy, flasks left {h.flasks}, lowest slam head height {minSlam:0.00}, hero y {h.Pos.y:0.00}, mason y {m.Pos.y:0.00}"); if (Square) log.AppendLine($"   most robots after the hero at once: {most} at {mostAt:0.0} s; bolts {string.Join(" ", Traits.Fitted)}, jolts {events.FindAll(x => x.Contains(" jolt ")).Count}"); foreach (var e in events) log.AppendLine("   " + e); foreach (var d in drift) { float sum = 0, top = 0; foreach (var x in d.Value) { sum += x; top = Mathf.Max(top, x); } log.AppendLine($"   standing foot drift, {d.Key}: average {sum / d.Value.Count:0} cm, most {top:0} cm, {d.Value.Count} feet"); }
        if (legs != null) log.Append(LegLines()); foreach (var k in odds) log.AppendLine($"   so far {k.Key}: {k.Value}"); foreach (var k in holds) log.AppendLine($"   hold {k.Key}: {k.Value.n} frames, left hand off the handle line {k.Value.hand * 100:0} cm, lowest over the floor in cm: head {k.Value.head * 100:0}, butt {k.Value.butt * 100:0}, palms {k.Value.palm * 100:0}, ankles {k.Value.foot * 100:0}"); foreach (var k in scarf) log.AppendLine($"   scarf {k.Key}: highest {k.Value[0] * 100:0} cm along the head (eyes 12, hair 25), {k.Value[1] * 100:0} cm in world height, nearest to the middle of the head {k.Value[2] * 100:0} cm, {k.Value[3]:0} frames at eye height"); log.AppendLine($"   next attack after a broken guard: {gaps.Count} times, {gaps.FindAll(x => x < 1).Count} within 1 s; all fights so far {allGaps.Count}, {allGaps.FindAll(x => x < 1).Count} within 1 s, soonest {(allGaps.Count > 0 ? Mathf.Min(allGaps.ToArray()) : 0):0.00} s"); log.AppendLine($"   bottle found {(bool)bottle}, shown {bottleShown} frames, {bottleWrong} of them while not drinking"); if (shots && run == 0) Speed();
        File.WriteAllText(Path.Combine(outDir, style + ".txt"), log.ToString()); run++; if (run >= runs) { Application.Quit(0); return; } SceneManager.LoadScene(0);
    }
}

/// Notes where the animation alone puts the feet, just before Feet moves them. Only the test bot adds it.
[DefaultExecutionOrder(39)]
public class BeforeFeet : MonoBehaviour
{
    public Transform[] foot; public float len; public Vector3[] ball = new Vector3[2]; public float[] pitch = new float[2]; public bool ready;
    void LateUpdate() { for (int i = 0; i < 2; i++) { ball[i] = foot[i].position + foot[i].up * len; pitch[i] = Mathf.Asin(Mathf.Clamp(foot[i].up.y, -1, 1)) * Mathf.Rad2Deg; } ready = true; }
}
