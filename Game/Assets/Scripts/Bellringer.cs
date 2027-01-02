using UnityEngine;
using UnityEngine.UI;

/// The Bellringer, the cathedral's ringing machine. It took the tenor bell out of the tower when the ringers stopped coming, carries it in its own frame and strikes it with the bell's clapper.
/// It cannot see. It finds people by what comes back when the bell has rung. Where the Mason presses, the Grand Marshal keeps time and the Stevedore owns the ground, this fight is about being heard:
/// toll - it strikes the bell and a ring runs out over the floor. Whoever the ring touches, it has. Roll through the ring and it has lost you: a pale ring stays where it heard you last, and that is where it goes and strikes;
/// strike - both hands, over the roof and down. When it only guesses where you are, it is spent afterwards, and running in pays;
/// sweep - the clapper carried right round at the height of a belt;
/// peal - for whoever stands under it: the whole frame comes down with the bell's mouth first;
/// lunge (second stage) - it runs the clapper through the place it heard you;
/// knell (third stage) - with its roof gone the bell goes right over, four times, a ring with every turn, and afterwards the floor won't keep still under it.
/// Running close by, touching it and hitting it give you away. Blocking a ring at the last moment sends it back into the bell.
/// Plain hits always count. Three stages, each ended by a bolt: the roof of the bell-cote comes off (the bell is open to the wrench from then on), then the wheel, and the last pull takes the clapper.
public class Bellringer : Small
{
    static readonly float[] Floor = { .66f, .33f, 0 };      // each stage ends at this share of its health, and a bolt ends it sooner
    static readonly float[] Pace = { 1, 1.1f, 1.2f };       // how fast it moves in each stage
    public int stage = 1;
    /// The middle of the open floor of the nave, and half its size east-west and north-south.
    public Vector3 middle; public Vector2 half = new Vector2(10, 11);
    /// It knows where the hero is. Otherwise it only knows where it heard them last.
    public bool Heard => heard;
    bool heard = true, spent, forced, last, saved; Vector3 mark, centre, homeAt, leanDir, doorMid; Quaternion homeTurn; float lostT, touchT, hugT, down, lean, leanV, sparkT, stepT, overT = -1, shown = 1, vol;
    int rounds, same, blind, sinceToll = 9, tune; string before; System.Random dice = new System.Random();
    Renderer cote, wheel, clapper; Material eyeMat; LineRenderer spot; AudioSource music;
    struct Wave { public Vector3 at; public float r, speed, far; public bool on, done; }
    readonly Wave[] waves = new Wave[5]; readonly LineRenderer[] lines = new LineRenderer[5]; int nextWave;
    readonly Transform[] leaf = new Transform[2]; readonly Vector3[] leafAt = new Vector3[2], hinge = new Vector3[2]; readonly Quaternion[] leafTurn = new Quaternion[2]; readonly float[] leafSign = new float[2]; readonly Collider[] gateCol = new Collider[2]; float gateOpen, gateTo; bool doors, opened;
    GameObject bar; Image hp, lag, st; Text over;

    public override string Called => "bellringer";
    float Rate => Pace[stage - 1]; float Mult => stage == 1 ? 1 : stage == 2 ? 1.1f : 1.2f; float Least => Mathf.Max(1, maxHealth * Floor[stage - 1]);
    float Roll() => (float)dice.NextDouble(); public void Seed(int s) => dice = new System.Random(s);
    string TollName => stage >= 2 ? "toll2" : "toll";
    Vector3 Ball => Along("weapon", .95f);
    protected override float Gives => .6f;
    public override bool Loose => mind == Mind.Kneel || mind == Mind.Stagger && t > .85f;
    public override bool Recovering => mind == Mind.Attack && cur != null && (spent || cur.name == "listen" || cur.active.Length == 2 && t > cur.active[1] + .05f || cur.hits.Length > 0 && t > cur.hits[cur.hits.Length - 1] + .2f);
    public override bool Unblockable => mind == Mind.Attack && cur != null && cur.name == "peal";
    public override float Incoming => mind != Mind.Attack || cur == null || cur.active.Length != 2 || t >= cur.active[1] ? -1 : Mathf.Max(0, cur.active[0] - t) / Rate;
    public override float Bulk => 1.2f; public override float Grip => 1.75f; public override float Aside => 0; public override float Lying => 2.0f; public override bool FeetFree => Ending; public override Vector3 Middle => centre;
    protected override bool Early => false;
    protected override (float far, float wide, float close) Sight => (14, 180, 14);
    static readonly (string bone, float a, float b, float r)[] body =
    {
        ("chest", .0f, 1.04f, .42f), ("pelvis", -.10f, .16f, .34f), ("head", -.62f, -.14f, .30f), ("thigh.L", 0, .53f, .13f), ("thigh.R", 0, .53f, .13f), ("shin.L", 0, .51f, .11f), ("shin.R", 0, .51f, .11f),
        ("upperarm.L", 0, .78f, .11f), ("upperarm.R", 0, .78f, .11f), ("forearm.L", 0, .76f, .10f), ("forearm.R", 0, .76f, .10f)
    };
    protected override (string bone, float a, float b, float r)[] Body => body;

    protected override void Awake()
    {
        base.Awake(); homeAt = transform.position; homeTurn = transform.rotation; centre = middle.sqrMagnitude > .01f ? middle : homeAt; centre.y = homeAt.y; mark = homeAt; t = prevT = 0; anim.Play("work", 0, 0);
        foreach (var r in anim.GetComponentsInChildren<Renderer>())
        {
            if (r.name == "Cote") cote = r; if (r.name == "Wheel") wheel = r; if (r.name == "Clapper") clapper = r;
            foreach (var m in r.sharedMaterials) if (m && m.name.StartsWith("eye") && !m.name.StartsWith("eyewhite")) eyeMat = m;
        }
        // the ringers' rope hangs behind it and swings as it moves
        gameObject.AddComponent<Tail>().Init(this, 4);
    }

    void Start()
    {
        LineRenderer Line(string n, int points, float width)
        {
            var g = new GameObject(n); g.transform.SetParent(transform.parent, true); var l = g.AddComponent<LineRenderer>(); l.useWorldSpace = true; l.loop = true; l.positionCount = points; l.widthMultiplier = width; l.sharedMaterial = FX.Band; l.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; l.enabled = false;
            g.transform.rotation = Quaternion.Euler(90, 0, 0); l.alignment = LineAlignment.TransformZ; return l;
        }
        for (int i = 0; i < lines.Length; i++) lines[i] = Line("bellringer ring " + i, 72, .3f); spot = Line("bellringer mark", 36, .12f);
        FindGate(); gateOpen = 0; gateTo = 0; Gate(false, false);
    }

    /// Back under the crossing with every part on, for a new try.
    public override void Return()
    {
        if (mind == Mind.Dead && saved) return; base.Return(); stage = 1; rounds = 0; same = 0; blind = 0; sinceToll = 9; before = null; spent = forced = last = false; heard = true; hugT = touchT = 0; t = prevT = 0; anim.Play("work", 0, 0);
        for (int i = 0; i < waves.Length; i++) { waves[i].on = false; if (lines[i]) lines[i].enabled = false; } if (spot) spot.enabled = false;
        foreach (var r in new[] { cote, wheel, clapper }) if (r) r.enabled = true; if (bar) bar.SetActive(false); if (doors) Gate(opened, false);
    }

    /// Beaten on an earlier day: it lies where it fell, the bell in front of it, and the clapper is gone.
    void Lie() { saved = true; Do("death", 0, 1, clips["death"].length - .02f); mind = Mind.Dead; awake = false; health = 0; glow = glowTo = 0; foreach (var r in new[] { cote, wheel, clapper }) if (r) r.enabled = false; Gate(true, false); }

    bool Inside(Vector3 p, float margin) { var o = p - centre; return Mathf.Abs(o.x) < half.x - margin && Mathf.Abs(o.z) < half.y - margin; }

    public override void Tick(float dt)
    {
        if (!saved && mind == Mind.Work && Save.Now != null && Save.Now.Has("Bellringer")) Lie();
        // the lamp in the bell and the pilot lamp: steady while it has you, low and unsteady while it listens
        glow = Mathf.MoveTowards(glow, glowTo, dt * (glowTo > glow ? 9 : 4)); float seen = heard || !awake ? 1 : .22f + .16f * Mathf.Sin(Time.time * 11) * Mathf.Sin(Time.time * 3.1f);
        if (eyeMat) eyeMat.SetColor("_Emission", new Color(.005f, 1, .045f) * (mind == Mind.Dead ? 0 : glow * 1.25f * seen));
        GateTick(dt); Tune(dt); float real = dt; dt = Step(dt); Show(real); if (dt <= 0) return; Rings(dt);
        if (!Ending && health < Least) health = Least;       // nothing from outside ends a stage early
        strainRest -= dt; if (strainRest <= 0 && !Loose) strain = Mathf.Max(0, strain - 5 * dt);
        var toHero = Flat(hero.Pos - Pos); float near = toHero.magnitude; var to = heard ? toHero : Flat(mark - Pos); float dist = to.magnitude, ang = Vector3.SignedAngle(transform.forward, to, Vector3.up); Vector3 planar = Vector3.zero;
        hugT = heard && near < 2.3f ? hugT + dt : Mathf.Max(0, hugT - dt * 2);
        // what gives somebody away to a thing that listens: running close by, and standing against it
        if (awake && !heard && !Ending && !Loose && !hero.Dead && mind != Mind.Stagger && mind != Mind.Back)
        {
            lostT -= dt; if (hero.Sprinting && near < 7) Hear("running"); else if (near < 1.5f) { touchT += dt; if (touchT > 1.2f) Hear("touch"); } else touchT = 0;
        }
        if (stage == 3 && !Ending && (sparkT -= dt) < 0) { sparkT = Random.Range(.3f, 1.4f); FX.Arc(Bone("chest").position + Vector3.up * .25f, 8); if (Random.value < .4f) Sound.At("zap", Pos, .22f, Random.Range(.8f, 1.1f)); }

        switch (mind)
        {
            case Mind.Work:
                if (t >= cur.length) { t -= cur.length; prevT = t - .001f; }
                // it tolls for nobody, and the whole hill hears it. It stops when the doors move: it is listening
                if (cur.name == "work" && Crossed(4f)) Toll(.9f, .94f);
                if (doors && gateTo == 0 && !hero.Dead && Flat(hero.Pos - doorMid).magnitude < 4.5f && Mathf.Abs(hero.Pos.y - Pos.y) < 2.5f) { opened = true; Gate(true, true); Happened?.Invoke("doors"); }
                if (cur.name == "work" && gateTo == 1 && near < 40 && t > 5.5f) Do("idle", 1.2f);
                if (!hero.Dead && !Haven && Inside(hero.Pos, .5f) && Mathf.Abs(hero.Pos.y - Pos.y) < 1.5f) Rouse(); break;
            case Mind.Notice:
                Turn(toHero, 110 * dt); if (Crossed(cur.impact)) { glow = 4; rig.Shake(.2f); Sound.At("bell_hum", Pos + Vector3.up * 2.2f, .9f); }
                if (t >= cur.Free) Roam(.5f); break;
            case Mind.Stalk: planar = Prowl(to, dist, ang, true, dt); break;
            case Mind.Attack: Swing(to, dist, toHero, near, dt); break;
            case Mind.Flinch: if (t >= cur.Free) Roam(.3f); break;
            case Mind.Stagger: if (Crossed(.86f)) { Sound.At("kneel", Pos, 1, .9f); Sound.At("bell_hit", Pos + Vector3.up, .6f, .8f); rig.Shake(.4f); FX.Puff(Pos + transform.forward * .8f, FX.Dust, 22, 2.2f); } if (t >= cur.length) { mind = Mind.Kneel; Do("kneel", .15f); down = 5; } break;
            case Mind.Kneel:
                if (t >= cur.length) { t -= cur.length; prevT = t - .001f; } down -= dt;
                if (down <= 0 && !last) { strain = 0; forced = true; rounds = 0; Happened?.Invoke("recovered"); Sound.Duck(false); mind = Mind.Back; Do("enrage", .3f, Rate); } break;
            case Mind.Back:
                if (cur.name == "unbolted") { if (Crossed(cur.pop)) PartOff(); if (t >= cur.length) Do("enrage", .15f, Rate); break; }
                // up again: one stroke in anger. It pushes whoever stands close away, and whoever it touches, it has
                Turn(toHero, 80 * dt); if (Crossed(cur.impact)) { Toll(1, stage == 1 ? 1 : stage == 2 ? 1.06f : 1.12f); glow = 4; rig.Shake(.3f); heard = true; sinceToll = 0; if (near < 3.4f) hero.Shove(toHero.normalized * 8); }
                if (t >= cur.length) Roam(.5f); break;
            case Mind.Dying:
                if (Crossed(cur.pop))
                {
                    Sound.At("pop", Pos, 1); Sound.At("powerdown", Pos, 1, .7f); glowTo = 0; FX.Burst(Ball); rig.Shake(.5f);
                    // the last pull takes the clapper out of its hand
                    if (clapper && clapper.enabled) Throw(clapper, Flat(hero.Pos - Ball).normalized * 1.6f + Vector3.up * 3.2f);
                }
                if (Crossed(cur.impact)) { Sound.At("slam", Pos, 1, .8f); Sound.At("bell_crack", Pos + transform.forward * 1.5f, 1); rig.Shake(.8f); FX.Puff(Pos + transform.forward * 1.6f, FX.Dust, 40, 3.2f); FX.Chips(Pos + transform.forward * 1.8f, 12); }
                if (t >= cur.length) { mind = Mind.Dead; health = 0; saved = true; if (Save.Now != null) { Save.Now.Add("Bellringer"); Save.Now.Add("Clapper"); Save.Write(); } overT = 0; if (cur.name == "death") Happened?.Invoke("broken"); Sound.At("release", hero.Pos, .8f); Gate(true, true); }
                break;
        }
        // It keeps to the open floor
        if (awake) { var o = Pos - centre; if (Mathf.Abs(o.x) > half.x - 1 && planar.x * o.x > 0) planar.x = 0; if (Mathf.Abs(o.z) > half.y - 1 && planar.z * o.z > 0) planar.z = 0; }
        if (cc.enabled) Move(planar, dt);
    }

    void Rouse()
    {
        if (mind != Mind.Work) return; awake = true; heard = true; sinceToll = 9; mind = Mind.Notice; Do("notice", .3f); Happened?.Invoke("seen"); Gate(false, true);
    }

    /// The bell itself. Near, it comes from the bell; from the streets below it is the far bell the whole hill knows.
    void Toll(float loud, float pitch)
    {
        var at = Pos + Vector3.up * 2.2f; float d = Vector3.Distance(hero.Pos, at);
        if (d < 36) { Sound.At("bell_toll", at, loud, pitch); if (d < 12) rig.Shake(.12f + .2f * (1 - d / 12)); } else Sound.Far("bell_far", .5f * loud * Mathf.Clamp01(1.2f - d / 150), pitch);
    }

    /// A stroke in a fight: the sound, and the ring that runs out over the floor with it.
    void Ring()
    {
        Toll(1, (stage == 1 ? 1 : stage == 2 ? 1.06f : 1.12f) * (waves[nextWave].on ? 1.02f : 1)); glow = 5; FX.Sparks(Ball, 10); FX.Puff(Pos, FX.Dust, 14, 2.4f); Breakable.Burst(Pos, 2.5f, 3);
        waves[nextWave] = new Wave { at = Pos + Vector3.up * .06f, r = .9f, speed = stage == 1 ? 8 : stage == 2 ? 9.5f : 11, far = 30, on = true }; nextWave = (nextWave + 1) % waves.Length; Happened?.Invoke("tolls");
    }

    void Rings(float dt)
    {
        for (int i = 0; i < waves.Length; i++)
        {
            if (!waves[i].on) continue; var w = waves[i]; w.r += w.speed * dt; float fade = 1 - w.r / w.far;
            if (fade <= 0) { w.on = false; waves[i] = w; if (lines[i]) lines[i].enabled = false; continue; }
            if (!w.done && !hero.Dead && awake && Flat(hero.Pos - w.at).magnitude <= w.r) { w.done = true; if (Mathf.Abs(hero.Pos.y - w.at.y) < 1.6f) { waves[i] = w; Caught(w.at); } }
            waves[i] = w; var l = lines[i]; if (!l) continue; l.enabled = true; l.widthMultiplier = .16f + .30f * fade; var c = new Color(.80f, .95f, .78f, .12f + .6f * fade * fade); l.startColor = l.endColor = c;
            for (int k = 0; k < l.positionCount; k++) { float a = k * Mathf.PI * 2 / l.positionCount; l.SetPosition(k, w.at + new Vector3(Mathf.Cos(a) * w.r, 0, Mathf.Sin(a) * w.r)); }
            if (Time.frameCount % 2 == 0) { float a = Random.value * Mathf.PI * 2; var d = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); FX.Ripple(w.at + d * w.r, d * 2); }
        }
    }

    /// The ring has reached the hero. Rolled through: nothing came back, and it has lost them. Blocked at the last moment: the sound goes back into the bell. Anything else: it knows where they are.
    void Caught(Vector3 from)
    {
        if (Ending) return; var r = hero.TakeHit(8 * Mult, from, 16, true, false); if (r == Hero.Result.Missed) return; Happened?.Invoke(r.ToString().ToLowerInvariant() + " ring");
        if (r == Hero.Result.Dodged) { Lose(); return; }
        if (r == Hero.Result.Parried) { Lose(); Sound.At("bell_choke", Pos + Vector3.up * 2.2f, 1); Blink(new Color(.10f, .20f, .14f)); leanDir = -transform.forward; leanV += 110; if (!Loose) { Tire(30); strainRest = 4; Check2(); } return; }
        if (hero.Dead) { Felled(); return; } if (!heard) Hear("ring"); else mark = hero.Pos;
    }

    void Lose()
    {
        if (Loose || Ending) return; bool was = heard; heard = false; mark = hero.Pos; mark.y = Pos.y; lostT = 8; blind = 0; touchT = 0; if (was) { Happened?.Invoke("lost"); Sound.At("bell_hush", Pos + Vector3.up * 2.2f, .8f); }
    }

    void Hear(string how)
    {
        if (heard) return; heard = true; glow = 5; Happened?.Invoke("heard " + how); Sound.At("servo", Pos + Vector3.up * 2, .7f, 1.5f); if (mind == Mind.Attack && cur != null && cur.name == "listen") Roam(.25f);
    }

    /// Every way back into the fight goes through here: at the end of a stage's health it buckles again until somebody pulls the bolt.
    void Roam(float w)
    {
        if (forced && health <= Least + .5f && rounds > 0) { Buckle(); return; } spent = false; Stalk(w / Rate); rate = 1; anim.SetFloat("Pace", Rate);
    }

    protected override Vector3 Prowl(Vector3 to, float dist, float ang, bool level, float dt)
    {
        if (hero.Dead)
        {
            // back under the crossing and to its work; the doors let the next try in
            var back = Flat(homeAt - Pos); if (back.magnitude < .4f) { transform.rotation = Quaternion.RotateTowards(transform.rotation, homeTurn, 120 * dt); if (Quaternion.Angle(transform.rotation, homeTurn) < 2) { awake = false; heard = true; mind = Mind.Work; Do("idle", .6f); if (bar) bar.SetActive(false); Gate(true, true); } return Lean(Vector3.zero, dt); }
            Turn(back, 100 * dt); return Lean(back.normalized * 1.1f * Rate, dt);
        }
        wait -= dt; Turn(to, 110 * Rate * dt); Vector3 v;
        if (!heard)
        {
            // it goes to where it heard you last, strikes there, listens, and then asks the bell again
            if (wait > 0) return Lean(Vector3.zero, dt);
            if (blind == 0)
            {
                if (dist > 2.7f && lostT > 5) { Step2(dt); return Lean(to.normalized * 1.25f * Rate, dt); }
                if (Mathf.Abs(ang) < 30 || lostT <= 5) { blind = 1; Open(stage >= 2 && dist > 4.2f ? "lunge" : "strike"); }
                return Lean(Vector3.zero, dt);
            }
            if (blind == 1) { blind = 2; Open("listen"); return Vector3.zero; }
            blind = 0; Open(TollName); return Vector3.zero;
        }
        float keep = 3.0f; var side = Vector3.Cross(Vector3.up, to.normalized) * circle;
        v = Mathf.Abs(ang) > 80 ? Vector3.zero : dist > keep + .8f ? to.normalized * 1.2f + side * .1f : dist < keep - 1.6f ? -to.normalized * .5f : side * .4f;
        if (Time.frameCount % 120 == 0 && Roll() < .3f) circle = -circle; if (v.sqrMagnitude > .04f) Step2(dt);
        if (wait <= 0 && (Mathf.Abs(ang) < 50 || hugT > 1)) { Open(Pick(dist)); return Vector3.zero; }
        return Lean(v * Rate, dt);
    }
    void Step2(float dt) { if ((stepT -= dt * Rate) < 0) { stepT = .65f; Sound.At("tread", Pos, .5f, Random.Range(.8f, .95f)); FX.Puff(Pos, FX.Dust, 3, .7f); } }
    protected override void Fight(Vector3 to, float dist, float dt) { }

    /// While it has you, each distance has its own answer and each answer its own warning: the frame rearing with the bell swung back (peal), the clapper over the roof in both hands (strike), carried out to its right (sweep), drawn in under the frame (lunge), the arm out and the bell swinging up to face you (toll).
    string Pick(float dist)
    {
        string a;
        if (hugT > 1 && dist < 3) { hugT = 0; a = "peal"; }
        else if (sinceToll >= 2) a = stage == 3 && before != "knell" && Roll() < .45f ? "knell" : TollName;
        else if (dist > 6) a = stage >= 2 && Roll() < .55f ? "lunge" : TollName;
        else if (dist > 3.4f) a = stage >= 2 && Roll() < .3f ? "lunge" : Roll() < .6f ? "strike" : TollName;
        else a = Roll() < .5f ? "sweep" : "strike";
        // never the same thing three times running
        if (a == before && ++same >= 2) { same = 0; a = a == "strike" ? "sweep" : "strike"; } else if (a != before) same = 0;
        return a;
    }

    void Open(string a)
    {
        before = a; mind = Mind.Attack; struck = false; spent = !heard && (a == "strike" || a == "lunge"); push = Vector3.zero; bool bell = a.StartsWith("toll") || a == "knell"; if (bell) sinceToll = 0; else if (a != "listen") sinceToll++;
        glowTo = a == "listen" ? .6f : a == "knell" ? 4.2f : 3.2f; Do(a, .25f, a == "listen" ? 1 : Rate); if (a != "listen") Sound.At("servo", Pos + Vector3.up * 2, .8f, a == "lunge" ? 1.25f : .9f); Happened?.Invoke("begins " + a);
    }

    void Swing(Vector3 to, float dist, Vector3 toHero, float near, float dt)
    {
        string a = cur.name; Vector3 feet = hero.Pos + Vector3.up * .3f, top = hero.Pos + Vector3.up * 1.45f;
        if (a == "listen") { Turn(to, 40 * dt); }
        else if (cur.hits.Length > 0)
        {
            // toll and knell: every stroke sends a ring
            if (t < cur.hits[0] - .3f) Turn(to, 120 * Rate * dt); foreach (float h in cur.hits) if (Crossed(h)) Ring();
            if (a == "knell") { if (Crossed(4.4f)) { spent = true; glowTo = .4f; Sound.At("stagger", Pos, .5f, 1.2f); } else if (t > 1.2f && t < 4.2f && Time.frameCount % 6 == 0) FX.Sparks(Ball, 2); }
            else if (t > cur.hits[cur.hits.Length - 1] + .1f && glowTo > 1.5f) glowTo = 1.2f;
        }
        else if (a == "strike")
        {
            if (t < cur.impact - .35f) Turn(to, 150 * Rate * dt); else if (glowTo > 1.5f) glowTo = 1.2f;
            if (Crossed(cur.active[0] - .10f)) Sound.At("whoosh_big", Pos + Vector3.up * 2, .9f, .9f);
            if (Crossed(cur.impact))
            {
                var at = Ball; at.y = Pos.y + .05f; Sound.At("slam", at, 1, .9f); Sound.At("bell_hit", at, .5f, .6f); rig.Shake(.55f); FX.Puff(at, FX.Dust, 26, 3); FX.Chips(at, 12); FX.Sparks(at, 10); Breakable.Burst(at, 1.8f, 3);
                if (!struck && Flat(hero.Pos - at).magnitude < 1.5f && Mathf.Abs(hero.Pos.y - Pos.y) < 1) Land(30, 40, true, true, at - transform.forward, a);
            }
        }
        else if (a == "sweep" || a == "lunge")
        {
            if (t < cur.active[0] - .25f) Turn(to, (a == "lunge" ? 170 : 90) * Rate * dt); else if (glowTo > 1.5f) glowTo = 1.2f;
            if (Crossed(cur.active[0] - .06f)) Sound.At(a == "lunge" ? "whoosh_heavy" : "whoosh_big", Pos + Vector3.up, 1, .95f);
            if (cur.Hot(t))
            {
                Breakable.Burst(Ball, .8f, 3);
                if (!struck && SegmentDistance(Along("weapon", .25f), Along("weapon", 1.2f), feet, top, out _) < .36f + .20f) Land(a == "lunge" ? 26 : 22, a == "lunge" ? 34 : 30, true, a == "lunge", Pos, a);
            }
            if (a == "lunge" && Crossed(cur.active[1] + .3f) && spent) Sound.At("stagger", Pos, .5f, 1.3f);
        }
        else if (a == "peal")
        {
            if (t < cur.impact - .30f) Turn(toHero, 170 * Rate * dt); else if (glowTo > 1.5f) glowTo = 1.2f;
            if (Crossed(cur.active[0] - .10f)) Sound.At("whoosh_big", Pos + Vector3.up * 2, .9f, .8f);
            if (Crossed(cur.impact))
            {
                var at = Pos + transform.forward * 1.1f; Toll(1, .84f); Sound.At("slam", at, .9f, .8f); rig.Shake(.6f); FX.Puff(at, FX.Dust, 30, 3.2f); FX.Chips(at, 10); Breakable.Burst(at, 2.8f, 3);
                if (!struck && Flat(hero.Pos - at).magnitude < 2.7f && Mathf.Abs(hero.Pos.y - Pos.y) < 1) { Land(26, 0, false, true, at, a); if (!hero.Dead) hero.Shove(Flat(hero.Pos - Pos).normalized * 9); }
            }
        }
        if (mind != Mind.Attack || t < cur.Free) return;
        rounds++; Roam(hero.Dead ? .3f : a == "listen" ? .1f : !heard ? .25f : stage == 1 ? 1.0f : stage == 2 ? .75f : .5f);
    }

    Hero.Result Land(float dmg, float weight, bool blockable, bool knock, Vector3 from, string what)
    {
        var r = hero.TakeHit(dmg * Mult, from, weight, blockable, knock); if (r == Hero.Result.Missed) return r; Happened?.Invoke(r.ToString().ToLowerInvariant() + " " + what); if (r == Hero.Result.Dodged) return r;
        struck = true; freeze = .06f; if (hero.Dead) { Felled(); return r; }
        // whatever it touches, it has
        if (!heard) Hear("blow"); if (r == Hero.Result.Parried) { freeze = .14f; strainRest = 4; Tire(26); Check2(); } return r;
    }

    void LateUpdate()
    {
        if (!hero || cur == null && mind != Mind.Stalk) return;
        leanV += (-lean * 170 - leanV * 13) * Time.deltaTime; lean += leanV * Time.deltaTime; if (Mathf.Abs(lean) > .05f && freeze <= 0) { var c = Bone("chest"); c.rotation = Quaternion.AngleAxis(lean, Vector3.Cross(Vector3.up, leanDir)) * c.rotation; }
        // the pale ring on the floor: where it believes you are
        if (!spot) return; bool on = awake && !heard && !Ending && !Loose; spot.enabled = on; if (!on) return;
        float beat = .5f + .5f * Mathf.Sin(Time.time * 5), r = .85f + .05f * beat; spot.widthMultiplier = .10f + .05f * beat; var col = new Color(.86f, .90f, .80f, .30f + .25f * beat); spot.startColor = spot.endColor = col;
        for (int i = 0; i < spot.positionCount; i++) { float a = i * Mathf.PI * 2 / spot.positionCount; spot.SetPosition(i, mark + new Vector3(Mathf.Cos(a) * r, .07f, Mathf.Sin(a) * r)); }
    }

    public override bool Touch(Vector3 a, Vector3 b, float r, out Vector3 at, out string what)
    {
        at = default; what = "joint"; if (Ending || mind == Mind.Back && cur != null && cur.name == "unbolted") return false;
        bool hit = base.Touch(a, b, r, out at, out what);
        if (hit) { var h = Bone("head"); if ((at - (h.position - h.up * .38f)).magnitude < .48f) what = "bell"; } return hit;
    }

    public override void Struck(float dmg, float str, Vector3 at, bool heavy, string what)
    {
        if (Ending) return; if (mind == Mind.Work) Rouse();
        // with the roof gone the bell is open to the wrench, and it doesn't like what that does to its hearing
        if (what == "bell" && stage >= 2) { dmg *= 1.3f; str *= 1.2f; } if (Loose) dmg *= 1.4f;
        // it struck at nothing, or the bell has just been right over: this is where running in pays
        if (spent) str *= hero.CounterReady ? 3.0f : 2.3f; else if (Recovering) str *= 1.35f;
        health = Mathf.Max(Least, health - dmg); if (!Loose) Tire(str); strainRest = 3.5f; Blink(new Color(.16f, .17f, .16f)); leanDir = Flat(Pos - hero.Pos).normalized; leanV += heavy ? 90 : 45;
        Sound.At(what == "bell" ? "bell_hit" : what == "plate" ? "hit_plate" : "hit", at, heavy ? .9f : .8f, Random.Range(.92f, 1.04f)); if (heavy) Sound.At("hit_heavy", at, .9f, .9f); FX.Sparks(at, heavy ? 18 : 9); FX.Chips(at, heavy ? 6 : 3);
        if (Check2()) return; if (awake && !heard && !Loose && mind != Mind.Stagger && mind != Mind.Back && mind != Mind.Notice) Hear("hit");
    }

    public override void Shocked(float dmg, float str)
    {
        if (Ending || Loose) return; if (mind == Mind.Work) Rouse(); health = Mathf.Max(Least, health - dmg); Tire(str); strainRest = 3.5f; Blink(new Color(.10f, .20f, .18f)); FX.Arc(Bone("chest").position, 20); if (!Check2() && awake && !heard) Hear("jolt");
    }

    bool Check2()
    {
        if (Loose || Ending || mind == Mind.Stagger || mind == Mind.Back || mind == Mind.Notice || mind == Mind.Work) return false;
        bool end = health <= Least + .5f && !forced; if (strain < StrainMax && !end) return false; forced |= end; Buckle(); return true;
    }
    void Buckle()
    {
        if (Loose || Ending || mind == Mind.Stagger) return; last = stage == 3 && health <= Least + .5f; strain = StrainMax; rate = 1; spent = false; heard = true; blind = 0;
        mind = Mind.Stagger; glowTo = .25f; Do("stagger", .08f); Sound.At("stagger", Pos, 1, .8f); Sound.Duck(true); rig.Shake(.5f); FX.Burst(Bone("chest").position + Vector3.up * .5f); Happened?.Invoke("buckled");
    }

    /// The hero has the wrench on a bolt. The first two each tear a part off; in the last stage every pull costs it dearly and the last one takes the clapper.
    public override void Unbolt()
    {
        strain = 0; forced = false; rounds = 0; Sound.Duck(false);
        if (stage == 3) { health -= maxHealth * .14f; if (last || health <= maxHealth * .05f) { health = 1; mind = Mind.Dying; Do("death", .12f); Happened?.Invoke("final"); return; } Happened?.Invoke("pulled again"); mind = Mind.Back; Do("unbolted", .12f); return; }
        health = Mathf.Min(health, maxHealth * Floor[stage - 1]); Happened?.Invoke("stage " + (stage + 1)); mind = Mind.Back; Do("unbolted", .12f);
    }

    void PartOff()
    {
        Sound.At("pop", Pos, 1); Sound.At("plate", Pos, .9f, .85f); FX.Burst(Bone("chest").position + transform.forward * .4f + Vector3.up * .9f);
        if (stage == 1) { stage = 2; Throw(cote, Vector3.up * 4.4f - transform.forward * 2.4f + transform.right * 1.0f); Sound.At("knock_wood", Pos + Vector3.up * 2.6f, 1, .7f); }
        else if (stage == 2) { stage = 3; Throw(wheel, Vector3.up * 4.2f - transform.right * 2.4f + transform.forward * .8f); FX.Arc(Bone("chest").position + Vector3.up * .3f, 30); }
    }
    /// A part becomes a loose thing that lands and stays on the floor.
    void Throw(Renderer part, Vector3 v)
    {
        if (!part || !part.enabled) return; var m = new Mesh(); ((SkinnedMeshRenderer)part).BakeMesh(m, true); var c = new GameObject(part.name); c.transform.SetPositionAndRotation(part.transform.position, part.transform.rotation); c.transform.localScale = part.transform.lossyScale; c.AddComponent<MeshFilter>().sharedMesh = m; c.AddComponent<MeshRenderer>().sharedMaterials = part.sharedMaterials;
        var p = new GameObject("Fallen " + part.name); p.transform.position = c.GetComponent<Renderer>().bounds.center; c.transform.SetParent(p.transform, true); part.enabled = false; p.AddComponent<FallenPart>().Throw(v, Pos.y);
    }

    // The fight's own music, from no place: a slow round of bells that gains a voice with every stage
    void Tune(float dt)
    {
        bool on = awake && !Ending && !hero.Dead; if (!music) { if (!on) return; music = gameObject.AddComponent<AudioSource>(); music.spatialBlend = 0; music.loop = true; music.playOnAwake = false; music.volume = 0; tune = 0; }
        if (on && tune != stage) { tune = stage; var c = Sound.Clip("knell" + stage); if (c) { float at = music.isPlaying && music.clip ? music.time : 0; music.clip = c; music.time = Mathf.Clamp(at, 0, c.length - .2f); music.Play(); } }
        vol = Mathf.MoveTowards(vol, on ? (Loose ? .22f : .55f) : 0, dt * .45f); music.volume = vol * Options.Music; if (!on && vol <= 0 && music.isPlaying) { music.Stop(); tune = 0; }
    }

    // The cathedral's doors: shut until somebody comes up to them, shut again while they fight, open when one of them is down
    void FindGate()
    {
        var rs = new Renderer[2]; Vector3 mid = Vector3.zero; int n = 0;
        for (int i = 0; i < 2; i++)
        {
            var g = GameObject.Find("CathedralDoor_" + i); var col = GameObject.Find("COL_cathedraldoor" + i); if (col) gateCol[i] = col.GetComponentInChildren<Collider>(); if (!g) continue;
            leaf[i] = g.transform; rs[i] = g.GetComponentInChildren<Renderer>(); leafAt[i] = g.transform.position; leafTurn[i] = g.transform.rotation; if (rs[i]) { mid += rs[i].bounds.center; n++; }
        }
        if (n == 0) return; mid /= n; doorMid = mid; doors = true;
        for (int i = 0; i < 2; i++)
        {
            if (!leaf[i] || !rs[i]) { leaf[i] = null; continue; } var b = rs[i].bounds; bool z = b.size.z > b.size.x; var c = b.center; float side = z ? Mathf.Sign(c.z - mid.z) : Mathf.Sign(c.x - mid.x); if (n < 2) side = i == 0 ? -1 : 1;
            // each leaf hangs on its outer edge and swings into the porch, towards the nave
            hinge[i] = c + (z ? Vector3.forward * b.extents.z : Vector3.right * b.extents.x) * side; var swung = Quaternion.AngleAxis(85, Vector3.up) * (c - hinge[i]); leafSign[i] = Vector3.Dot(swung, Flat(transform.position - c)) > 0 ? 1 : -1;
        }
    }
    void Gate(bool open, bool loud)
    {
        foreach (var c in gateCol) if (c) c.enabled = !open; float to = open ? 1 : 0; if (to == gateTo && loud) return; gateTo = to; if (!loud) { gateOpen = to; Swing2(); } else if (leaf[0]) Sound.At("gate", leaf[0].position, .8f, .8f);
    }
    void GateTick(float dt) { if (gateOpen == gateTo) return; gateOpen = Mathf.MoveTowards(gateOpen, gateTo, dt / 2.2f); Swing2(); if (gateOpen == gateTo && leaf[0]) Sound.At("knock_wood", leaf[0].position, .9f, .6f); }
    void Swing2() { float e = Mathf.SmoothStep(0, 1, gateOpen); for (int i = 0; i < 2; i++) if (leaf[i]) { leaf[i].SetPositionAndRotation(leafAt[i], leafTurn[i]); leaf[i].RotateAround(hinge[i], Vector3.up, 85 * leafSign[i] * e); } }

    // Its own line at the foot of the screen: name, health, strain
    void Show(float dt)
    {
        bool on = awake && !Ending && !hero.Dead || overT >= 0 && overT < 6; if (!on) { if (bar) bar.SetActive(false); return; } if (!bar) Make(); bar.SetActive(true); if (overT >= 0) overT += dt;
        bool fight = overT < 0; hp.transform.parent.gameObject.SetActive(fight); over.color = new Color(.90f, .87f, .78f, fight ? 0 : Mathf.Clamp01(overT) * Mathf.Clamp01(6 - overT)); if (!fight) return;
        float f = health <= 1.01f ? 0 : health / maxHealth; shown = Mathf.Max(f, Mathf.MoveTowards(shown, f, dt * .25f)); hp.fillAmount = f; lag.fillAmount = shown; st.fillAmount = strain / StrainMax;
    }
    void Make()
    {
        var hud = FindFirstObjectByType<Hud>(); bar = new GameObject("Bellringer bar", typeof(RectTransform)); bar.transform.SetParent(hud.transform, false); bar.transform.SetAsFirstSibling(); var all = (RectTransform)bar.transform; all.anchorMin = Vector2.zero; all.anchorMax = Vector2.one; all.offsetMin = all.offsetMax = Vector2.zero;
        var row = new GameObject("row", typeof(RectTransform)); row.transform.SetParent(bar.transform, false); var rt = (RectTransform)row.transform; rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.offsetMin = rt.offsetMax = Vector2.zero;
        Image Box(Transform p, float x, float y, float w, float h, Color col, bool fill = false) { var g = new GameObject("box", typeof(RectTransform)); g.transform.SetParent(p, false); var r = (RectTransform)g.transform; r.anchorMin = r.anchorMax = new Vector2(.5f, 0); r.pivot = new Vector2(0, 0); r.anchoredPosition = new Vector2(x, y); r.sizeDelta = new Vector2(w, h); var im = g.AddComponent<Image>(); im.color = col; im.raycastTarget = false; if (fill) { im.sprite = Sprite.Create(Texture2D.whiteTexture, new Rect(0, 0, 4, 4), Vector2.one * .5f); im.type = Image.Type.Filled; im.fillMethod = Image.FillMethod.Horizontal; } return im; }
        Text Words(Transform p, string words, float y, int size) { var g = new GameObject("text", typeof(RectTransform)); g.transform.SetParent(p, false); var r = (RectTransform)g.transform; r.anchorMin = r.anchorMax = new Vector2(.5f, 0); r.pivot = new Vector2(.5f, .5f); r.anchoredPosition = new Vector2(0, y); r.sizeDelta = new Vector2(1400, size * 1.4f); var x = g.AddComponent<Text>(); x.font = hud ? hud.font : Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf"); x.fontSize = size; x.alignment = TextAnchor.MiddleCenter; x.color = new Color(.90f, .87f, .78f); x.text = words; x.raycastTarget = false; g.AddComponent<Shadow>().effectColor = new Color(0, 0, 0, .85f); return x; }
        var ink = new Color(.035f, .04f, .04f, .82f); Box(row.transform, -424, 100, 848, 26, ink); lag = Box(row.transform, -420, 104, 840, 18, new Color(.78f, .74f, .62f), true); hp = Box(row.transform, -420, 104, 840, 18, new Color(.55f, .11f, .09f), true); Box(row.transform, -424, 78, 848, 12, ink); st = Box(row.transform, -420, 80, 840, 8, new Color(.62f, .70f, .70f), true);
        Box(row.transform, -160, 141, 320, 44, ink); Words(row.transform, "The Bellringer", 163, 36);
        over = Words(bar.transform, "The great bell hangs still", 560, 84); over.color = Color.clear;
    }
    protected override void OnDisable() { base.OnDisable(); if (bar) bar.SetActive(false); if (spot) spot.enabled = false; foreach (var l in lines) if (l) l.enabled = false; if (music) music.Stop(); tune = 0; vol = 0; }
}
