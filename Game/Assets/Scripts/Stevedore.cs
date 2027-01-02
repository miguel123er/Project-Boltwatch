using UnityEngine;
using UnityEngine.UI;

/// The Stevedore, the quay crane of Harbor Works that climbed off its portal and went on loading ships that never came.
/// It is slow on its rail bogies and fights with what a crane has: a hook on a long rope, and a counterweight.
/// Where the Mason presses and the Grand Marshal keeps time, this one owns the ground. The question is always where to stand:
/// drop - it casts the hook high, a ring on the quay shows where it comes down. The hook bites into the stones and the crane has to haul it out: hit the hook and the rope jerks the whole crane, or run in and hit the crane;
/// sweep - it lays the hook out and slews it across its whole front. Roll through the hook, or be inside the rope's length;
/// slam - for whoever stands under the jib, the counterweight comes over the top;
/// haul (second stage) - it throws the hook straight at you and winds in what it catches. Block it at the last moment and the hook goes back into its own house;
/// carousel (third stage) - the house turns twice right round with the rope paying out, and then it has to find its feet.
/// Plain hits always count. Three stages, each ended by a bolt: the winch guard comes off (its back is soft from then on), then the cab's roof, and the last pull takes the hook itself.
public class Stevedore : Small
{
    static readonly float[] Floor = { .66f, .33f, 0 };      // each stage ends at this share of its health, and a bolt ends it sooner
    static readonly float[] Pace = { 1, 1.12f, 1.22f };     // how fast it moves in each stage
    const float HookMid = .50f, RopeRest = 1.5f, G = 24, Head = .16f;
    public int stage = 1;
    /// Half the size of its quay, east-west and north-south. It stands in the middle of it when the game starts.
    public Vector2 half = new Vector2(15, 13);
    enum Rope { Hang, Hoist, Fall, Stuck, Sweep, Fly, Lie, Back, Gone }
    Rope rope; Vector3 hookAt, hookV, lastHook, mark, flyDir, centre, leanDir; Quaternion homeTurn; float ropeLen = RopeRest, far, flown, dragT, hugT, down, lean, leanV, sparkT, stepT, rehit, markT = -1, overT = -1, shown = 1, spin;
    int rounds, same; bool spent, forced, last, saved, follow; string before; System.Random dice = new System.Random();
    Renderer guard, visor, hook; Material eyeMat, beacon; LineRenderer line, ring, spot; float wave = -1, waveFar; Vector3 waveAt;
    readonly Transform[] leaf = new Transform[2]; readonly Vector3[] leafAt = new Vector3[2], hinge = new Vector3[2]; readonly Quaternion[] leafTurn = new Quaternion[2]; readonly float[] leafSign = new float[2]; Collider[] gateCol; float gateOpen, gateTo;
    GameObject bar; Image hp, lag, st; Text over;

    public override string Called => "stevedore";
    float Rate => Pace[stage - 1]; float Mult => stage == 1 ? 1 : stage == 2 ? 1.1f : 1.2f; float Least => Mathf.Max(1, maxHealth * Floor[stage - 1]); float Far => stage == 1 ? 5.2f : stage == 2 ? 5.8f : 6.2f;
    float Roll() => (float)dice.NextDouble(); public void Seed(int s) => dice = new System.Random(s);
    Vector3 Tip => Along("hand.R", Head);
    protected override float Gives => .6f;
    public override bool Loose => mind == Mind.Kneel || mind == Mind.Stagger && t > .85f;
    public override bool Recovering => mind == Mind.Attack && cur != null && (rope == Rope.Stuck || rope == Rope.Lie || spent || cur.active.Length == 2 && t > cur.active[1] + .05f);
    public override bool Unblockable => mind == Mind.Attack && cur != null && (cur.name == "slam" || cur.name == "drop");
    public override float Incoming => mind != Mind.Attack || cur == null ? -1 : cur.name == "drop" ? (rope == Rope.Hoist || rope == Rope.Fall ? Mathf.Max(0, cur.impact - t) / Rate + (rope == Rope.Fall ? 0 : .7f) : -1) : cur.name == "haul" ? (t < cur.impact + .5f && rope != Rope.Lie ? Mathf.Max(0, cur.impact - t) / Rate : -1) : cur.active.Length == 2 && t < cur.active[1] ? Mathf.Max(0, cur.active[0] - t) / Rate : -1;
    public override float Bulk => 1.5f; public override float Grip => 2.0f; public override float Aside => 0; public override float Lying => 2.2f; public override bool FeetFree => Ending; public override Vector3 Middle => centre;
    protected override bool Early => false;
    protected override (float far, float wide, float close) Sight => (14, 180, 14);
    static readonly (string bone, float a, float b, float r)[] body =
    {
        ("chest", .0f, .80f, .70f), ("pelvis", -.20f, .22f, .55f), ("head", .0f, .50f, .38f), ("thigh.L", 0, .54f, .20f), ("thigh.R", 0, .54f, .20f), ("shin.L", 0, .46f, .18f), ("shin.R", 0, .46f, .18f),
        ("upperarm.L", 0, 1.08f, .16f), ("upperarm.R", 0, 1.08f, .18f), ("forearm.L", 0, 1.02f, .16f), ("forearm.R", 0, 1.02f, .16f), ("hand.L", .05f, .45f, .28f)
    };
    protected override (string bone, float a, float b, float r)[] Body => body;

    protected override void Awake()
    {
        base.Awake(); centre = transform.position; homeTurn = transform.rotation; t = prevT = 0; anim.Play("work", 0, 0);
        foreach (var r in anim.GetComponentsInChildren<Renderer>())
        {
            if (r.name == "Guard") guard = r; if (r.name == "Visor") visor = r; if (r.name == "Hook") hook = r;
            var ms = r.sharedMaterials; bool mine = false; for (int i = 0; i < ms.Length; i++) { if (!ms[i]) continue; if (ms[i].name.StartsWith("eye") && !ms[i].name.StartsWith("eyewhite")) eyeMat = ms[i]; if (ms[i].name.StartsWith("core")) { ms[i] = beacon = beacon ? beacon : new Material(ms[i]); mine = true; } } if (mine) r.sharedMaterials = ms;
        }
        hookAt = lastHook = transform.position + Vector3.up * 2.4f + transform.forward * 1.6f;
    }

    void Start()
    {
        LineRenderer Line(string n, int points, bool loop, float width, Material m)
        {
            var g = new GameObject(n); g.transform.SetParent(transform.parent, true); var l = g.AddComponent<LineRenderer>(); l.useWorldSpace = true; l.loop = loop; l.positionCount = points; l.widthMultiplier = width; l.sharedMaterial = m; l.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; l.enabled = false;
            if (loop) { g.transform.rotation = Quaternion.Euler(90, 0, 0); l.alignment = LineAlignment.TransformZ; } return l;
        }
        // The rope is drawn here, from the jib head to the hook, in the hook's own rusted steel
        line = Line("stevedore rope", 10, false, .055f, hook ? hook.sharedMaterial : FX.Soft); line.numCapVertices = 2; line.startColor = line.endColor = new Color(.42f, .40f, .36f); line.enabled = true;
        ring = Line("stevedore wave", 56, true, .3f, FX.Band); spot = Line("stevedore mark", 40, true, .16f, FX.Band);
        FindGate(); gateOpen = 0; gateTo = 0; Gate(true, false);
    }

    /// Back in the middle of its quay with every part on, for a new try.
    public override void Return()
    {
        if (mind == Mind.Dead && saved) return; base.Return(); stage = 1; rounds = 0; same = 0; before = null; spent = forced = last = follow = false; wave = markT = -1; dragT = 0; hugT = 0; if (ring) ring.enabled = false; if (spot) spot.enabled = false; t = prevT = 0; anim.Play("work", 0, 0);
        foreach (var r in new[] { guard, visor, hook }) if (r) r.enabled = true; rope = Rope.Hang; ropeLen = RopeRest; hookV = Vector3.zero; hookAt = lastHook = Pos + Vector3.up * 2.4f + transform.forward * 1.6f; if (line) line.enabled = true; if (bar) bar.SetActive(false); Gate(true, false);
    }

    /// Beaten on an earlier day: it lies where its last shift ended, and the hook is gone.
    void Lie() { saved = true; Do("death", 0, 1, clips["death"].length - .02f); mind = Mind.Dead; awake = false; health = 0; glow = glowTo = 0; foreach (var r in new[] { guard, visor, hook }) if (r) r.enabled = false; rope = Rope.Gone; if (line) line.enabled = false; Gate(true, false); }

    bool Inside(Vector3 p, float margin) { var o = p - centre; return Mathf.Abs(o.x) < half.x - margin && Mathf.Abs(o.z) < half.y - margin; }
    /// A place on the quay the hook can reach: inside the railing, not under its own feet, no further than the rope.
    Vector3 Reach(Vector3 p)
    {
        var o = Flat(p - Pos); float d = Mathf.Clamp(o.magnitude, 2.8f, 11); o = o.sqrMagnitude > .01f ? o.normalized * d : transform.forward * d; var q = Pos + o - centre;
        q.x = Mathf.Clamp(q.x, -half.x + 1, half.x - 1); q.z = Mathf.Clamp(q.z, -half.y + 1, half.y - 1); q.y = 0; return centre + q;
    }

    public override void Tick(float dt)
    {
        if (!saved && mind == Mind.Work && Save.Now != null && Save.Now.Has("Stevedore")) Lie();
        glow = Mathf.MoveTowards(glow, glowTo, dt * (glowTo > glow ? 9 : 4)); if (eyeMat) eyeMat.SetColor("_Emission", new Color(.005f, 1, .045f) * (mind == Mind.Dead ? 0 : glow * 1.25f));
        // the red lamp every crane carries on its jib head: slow while it works, quick once it has seen you, out when it is down
        if (beacon) beacon.SetColor("_Emission", new Color(.9f, .07f, .04f) * (Ending || Loose ? .03f : .15f + 1.6f * Mathf.Pow(Mathf.Max(0, Mathf.Sin(Time.time * (awake ? 6.5f * Rate : 2.1f))), 6)));
        GateTick(dt); Wave(dt); float real = dt; dt = Step(dt); Show(real); if (dt <= 0) return;
        if (!Ending && health < Least) health = Least;       // nothing from outside ends a stage early
        strainRest -= dt; if (strainRest <= 0 && !Loose) strain = Mathf.Max(0, strain - 5 * dt);
        var to = Flat(hero.Pos - Pos); float dist = to.magnitude, ang = Vector3.SignedAngle(transform.forward, to, Vector3.up); Vector3 planar = Vector3.zero;
        hugT = dist < 2.6f || Mathf.Abs(ang) > 105 && dist < 3.6f ? hugT + dt : Mathf.Max(0, hugT - dt * 2);
        if (stage == 3 && !Ending && (sparkT -= dt) < 0) { sparkT = Random.Range(.3f, 1.4f); FX.Arc(Bone("head").position + Vector3.up * .45f, 8); if (Random.value < .4f) Sound.At("zap", Pos, .22f, Random.Range(.8f, 1.1f)); }

        switch (mind)
        {
            case Mind.Work:
                if (t >= cur.length) { t -= cur.length; prevT = t - .001f; }
                if (Crossed(3f) || Crossed(9f)) Sound.At("winch", Pos + Vector3.up * 2, .5f, .8f); if (Crossed(.2f) || Crossed(6.2f)) Sound.At("slew", Pos + Vector3.up * 2, .5f);
                if (!hero.Dead && !Haven && Inside(hero.Pos, 1.2f) && Mathf.Abs(hero.Pos.y - Pos.y) < 1.5f) Rouse(); break;
            case Mind.Notice:
                Turn(to, 110 * dt); if (Crossed(cur.impact)) { Sound.At("crane_horn", Pos + Vector3.up * 2, 1); glow = 4; rig.Shake(.3f); }
                if (t >= cur.Free) Roam(.9f); break;
            case Mind.Stalk: planar = Prowl(to, dist, ang, true, dt); break;
            case Mind.Attack: Swing(to, dist, ang, dt); break;
            case Mind.Flinch: if (t >= cur.Free) Roam(.3f); break;
            case Mind.Stagger: if (Crossed(.86f)) { Sound.At("kneel", Pos, 1, .85f); Sound.At("hook_land", Tip, .7f, 1.2f); rig.Shake(.4f); FX.Puff(Pos + transform.forward * 1.2f, FX.Dust, 22, 2.2f); } if (t >= cur.length) { mind = Mind.Kneel; Do("kneel", .15f); down = 5; } break;
            case Mind.Kneel:
                if (t >= cur.length) { t -= cur.length; prevT = t - .001f; } down -= dt;
                if (down <= 0 && !last) { strain = 0; forced = true; rounds = 0; Happened?.Invoke("recovered"); Sound.Duck(false); mind = Mind.Back; Do("enrage", .3f, Rate); } break;
            case Mind.Back:
                if (cur.name == "unbolted") { if (Crossed(cur.pop)) PartOff(); if (t >= cur.length) Do("enrage", .15f, Rate); break; }
                Turn(to, 80 * dt); if (Crossed(cur.impact)) { Sound.At("crane_horn", Pos + Vector3.up * 2, 1, stage == 1 ? 1 : stage == 2 ? 1.12f : 1.26f); glow = 4; rig.Shake(.3f); if (dist < 3.4f) hero.Shove(to.normalized * 8); }
                if (t >= cur.length) Roam(.5f); break;
            case Mind.Dying:
                if (Crossed(cur.pop))
                {
                    Sound.At("pop", Pos, 1); Sound.At("rope_snap", Tip, 1); Sound.At("powerdown", Pos, 1, .7f); glowTo = 0; FX.Burst(hookAt); rig.Shake(.5f);
                    // the last pull takes the hook off the rope
                    if (hook && hook.enabled) Throw(hook, Flat(hero.Pos - hookAt).normalized * 1.6f + Vector3.up * 3.2f); rope = Rope.Gone; if (line) line.enabled = false;
                }
                if (Crossed(cur.impact)) { Sound.At("slam", Pos, 1, .8f); Sound.At("hook_land", Tip, 1, .7f); rig.Shake(.8f); FX.Puff(Pos + transform.forward * 1.6f, FX.Dust, 40, 3.2f); FX.Chips(Tip, 12); }
                if (t >= cur.length) { mind = Mind.Dead; health = 0; saved = true; if (Save.Now != null) { Save.Now.Add("Stevedore"); Save.Now.Add("Hook"); Save.Write(); } overT = 0; if (cur.name == "death") Happened?.Invoke("broken"); Sound.At("release", hero.Pos, .8f); Gate(true, true); }
                break;
        }
        // It keeps to its quay
        if (awake) { var o = Pos - centre; if (Mathf.Abs(o.x) > half.x - 2.4f && planar.x * o.x > 0) planar.x = 0; if (Mathf.Abs(o.z) > half.y - 2.4f && planar.z * o.z > 0) planar.z = 0; }
        if (cc.enabled) Move(planar, dt); Hang(dt);
    }

    void Rouse()
    {
        if (mind != Mind.Work) return; awake = true; mind = Mind.Notice; Do("notice", .3f); Happened?.Invoke("seen"); Gate(false, true);
    }

    /// Every way back into the fight goes through here: at the end of a stage's health it buckles again until somebody pulls the bolt.
    void Roam(float w)
    {
        if (forced && health <= Least + .5f && rounds > 0) { Buckle(); return; } if (rope != Rope.Gone && rope != Rope.Hang) rope = Rope.Hang; spent = false; markT = -1; Stalk(w / Rate); rate = 1; anim.SetFloat("Pace", Rate);
    }

    protected override Vector3 Prowl(Vector3 to, float dist, float ang, bool level, float dt)
    {
        if (hero.Dead)
        {
            // back to the middle of the quay and to work; the gate lets the next try in
            var back = Flat(centre - Pos); if (back.magnitude < .4f) { transform.rotation = Quaternion.RotateTowards(transform.rotation, homeTurn, 120 * dt); if (Quaternion.Angle(transform.rotation, homeTurn) < 2) { awake = false; mind = Mind.Work; Do("work", .6f); if (bar) bar.SetActive(false); Gate(true, true); } return Lean(Vector3.zero, dt); }
            Turn(back, 100 * dt); return Lean(back.normalized * .9f * Rate, dt);
        }
        wait -= dt; Turn(to, 95 * Rate * dt); float keep = 5.5f; var side = Vector3.Cross(Vector3.up, to.normalized) * circle;
        var v = Mathf.Abs(ang) > 80 ? Vector3.zero : dist > keep + 2 ? to.normalized * .9f + side * .1f : dist < keep - 2.3f ? -to.normalized * .55f : side * .45f;
        if (Time.frameCount % 120 == 0 && Roll() < .3f) circle = -circle;
        if ((stepT -= dt * Rate) < 0 && v.sqrMagnitude > .04f) { stepT = .85f; Sound.At("rail_step", Pos, .55f, Random.Range(.9f, 1.1f)); FX.Puff(Pos, FX.Dust, 4, .8f); }
        if (wait <= 0 && (Mathf.Abs(ang) < 55 || hugT > 1)) { Open(Pick(dist)); return Vector3.zero; }
        return Lean(v * Rate, dt);
    }
    protected override void Fight(Vector3 to, float dist, float dt) { }

    /// Each distance has its own answer and each answer its own warning: counterweight going up behind it (slam), jib level and the hook laid out (sweep), jib right up and a ring on the quay (drop), jib drawn back like an arm (haul), rope paying out while the house winds back (carousel).
    string Pick(float dist)
    {
        string a;
        if (hugT > 1 && dist < 3.6f && (before != "slam" || Roll() < .3f)) { hugT = 0; a = "slam"; }
        else if (rope == Rope.Gone) a = "slam";
        else if (stage == 3 && dist < 7 && before != "carousel" && Roll() < .34f) a = "carousel";
        else if (dist > 6.5f) a = stage >= 2 && Roll() < .5f ? "haul" : "drop";
        else if (dist > 3.2f) a = stage >= 2 && Roll() < .22f ? "haul" : Roll() < .55f ? "sweep" : "drop";
        else a = Roll() < .55f ? "sweep" : "slam";
        // never the same thing three times running
        if (a == before && ++same >= 2 && rope != Rope.Gone) { same = 0; a = a == "drop" ? "sweep" : "drop"; } else if (a != before) same = 0;
        return a;
    }

    void Open(string a)
    {
        before = a; mind = Mind.Attack; struck = false; spent = false; follow = false; dragT = 0; rehit = 0; push = Vector3.zero; glowTo = a == "carousel" ? 4.2f : 3.2f; Do(a, .25f, Rate);
        Sound.At(a == "slam" ? "servo" : "slew", Pos + Vector3.up * 2, .8f, a == "haul" ? 1.25f : 1); Happened?.Invoke("begins " + a); if (a == "carousel") Sound.At("crane_horn", Pos + Vector3.up * 2, .6f, 1.5f);
    }

    void Swing(Vector3 to, float dist, float ang, float dt)
    {
        string a = cur.name; Vector3 feet = hero.Pos + Vector3.up * .3f, top = hero.Pos + Vector3.up * 1.45f;
        if (a == "drop")
        {
            if (Crossed(cur.heaves[0])) { rope = Rope.Hoist; mark = Reach(hero.Pos); markT = 0; Sound.At("winch", Tip, .9f, 1.15f); }
            // the ring follows you while the hook is hoisted, and stops a moment before the cast
            if (rope == Rope.Hoist) { if (t < cur.impact - .18f) mark = Vector3.MoveTowards(mark, Reach(hero.Pos), (stage == 3 ? 7 : 5.5f) * dt); Turn(Flat(mark - Pos), 130 * Rate * dt); }
            if (Crossed(cur.impact) && rope == Rope.Hoist)
            {
                // cast: up and over, down onto the ring
                float air = stage == 3 ? .62f : .72f; var d = mark + Vector3.up * .25f - hookAt; hookV = d / air + Vector3.up * (.5f * G * air); rope = Rope.Fall; glowTo = 1.2f; Sound.At("whoosh_big", Tip, .9f); Sound.At("chain_out", Tip, .8f);
            }
            if (rope == Rope.Stuck && Crossed(cur.pop)) { rope = Rope.Hang; hookV = (Tip - hookAt).normalized * 9; Sound.At("crack", hookAt, .6f, 1.3f); FX.Chips(hookAt, 10); FX.Puff(hookAt, FX.Dust, 10, 1.6f); }
            if (rope == Rope.Stuck && Time.frameCount % 24 == 0) Sound.At("rope_creak", (Tip + hookAt) / 2, .4f, Random.Range(.9f, 1.15f));
        }
        else if (a == "sweep" || a == "carousel")
        {
            bool round = a == "carousel"; if (Crossed(cur.heaves[0])) { rope = Rope.Sweep; far = Mathf.Max(2.2f, Flat(hookAt - Pos).magnitude); Sound.At("chain_out", Tip, .8f, round ? .85f : 1); }
            float want = round ? Mathf.Lerp(3.4f, Far + .5f, Mathf.InverseLerp(cur.active[0], cur.active[1], t)) : Far; far = Mathf.MoveTowards(far, want, 5 * dt);
            if (t < cur.active[0] - .30f) Turn(to, 90 * Rate * dt); else if (glowTo > 1.5f && !round) glowTo = 1.2f;
            if (Crossed(cur.active[0] - .06f)) Sound.At("whoosh_big", Pos, 1, round ? .8f : .95f); if (round && (Crossed(cur.active[0] + .75f) || Crossed(cur.active[0] + 1.5f))) Sound.At("whoosh_big", Pos, 1, .9f);
            if (round) { rehit -= dt; if (rehit <= 0 && struck && cur.Hot(t)) struck = false; }
            if (cur.Hot(t) && rope == Rope.Sweep)
            {
                Breakable.Burst(hookAt, .8f, 3); if (Time.frameCount % 3 == 0) FX.Sparks(hookAt + Vector3.down * .2f, 2);
                if (!struck && SegmentDistance(lastHook, hookAt, feet, top, out _) < .36f + .26f) { Land(round ? 26 : 24, 36, true, round, hookAt, a); rehit = .9f; }
            }
            if (Crossed(cur.active[1] + .30f)) { rope = Rope.Hang; if (round) { spent = true; glowTo = .4f; Sound.At("stagger", Pos, .5f, 1.2f); } }
        }
        else if (a == "haul")
        {
            if (t < cur.impact - .22f) Turn(to, 150 * Rate * dt); else if (glowTo > 1.5f) glowTo = 1.2f;
            if (Crossed(cur.heaves[0])) { Sound.At("winch", Tip, .8f, 1.3f); glow = 5; FX.Twinkle(hookAt, .6f); }
            if (Crossed(cur.impact) && rope == Rope.Hang) { rope = Rope.Fly; flown = 0; var aim = hero.Pos + Vector3.up * 1.0f - hookAt; aim.y *= .5f; flyDir = aim.normalized; Sound.At("whoosh_heavy", Tip, .9f, 1.1f); Sound.At("chain_out", Tip, .9f, 1.2f); }
            if (rope == Rope.Fly && !struck && SegmentDistance(lastHook, hookAt, feet, top, out _) < .36f + .26f)
            {
                var r = Land(16, 30, true, false, hookAt - flyDir, a);
                if (r == Hero.Result.Parried) { rope = Rope.Back; Happened?.Invoke("hook sent back"); Sound.At("hook_ring", hookAt, 1, 1.1f); }
                else if (r == Hero.Result.Hit || r == Hero.Result.Blocked || r == Hero.Result.Broken) { rope = Rope.Lie; dragT = .55f; Happened?.Invoke("caught"); Sound.At("winch", Tip, 1, 1.5f); }
            }
            // what it has caught, it winds in to its feet, and the counterweight is already on its way up
            if (dragT > 0) { dragT -= dt; hookAt = hero.Pos + Vector3.up * .9f; if (dist > 3.0f && !hero.Dead) hero.Shove(-to.normalized * 12); if (dragT <= 0) { follow = true; rope = Rope.Hang; } }
            if (rope == Rope.Lie && dragT <= 0 && t > cur.impact + 1.15f) rope = Rope.Hang;
            if (follow && !hero.Dead) { rounds++; Open("slam"); return; }
        }
        else if (a == "slam")
        {
            if (t < cur.impact - .30f) Turn(to, 170 * Rate * dt); else if (glowTo > 1.5f) glowTo = 1.2f;
            if (Crossed(cur.active[0] - .10f)) Sound.At("whoosh_big", Pos, .9f, .9f);
            if (Crossed(cur.impact))
            {
                var at = Along("hand.L", .3f); at.y = Pos.y + .05f; Sound.At("slam", at, 1, .85f); Sound.At("boom", at, .7f, .9f); rig.Shake(.6f); FX.Puff(at, FX.Dust, 30, 3.2f); FX.Chips(at, 12); Surge(at, 2.6f);
                if (!struck && Flat(hero.Pos - at).magnitude < 2.6f && Mathf.Abs(hero.Pos.y - Pos.y) < 1) Land(30, 0, false, true, at, a);
            }
        }
        if (mind != Mind.Attack || t < cur.Free) return;
        rounds++; Roam(hero.Dead ? .3f : stage == 1 ? 1.1f : stage == 2 ? .8f : .55f);
    }

    Hero.Result Land(float dmg, float weight, bool blockable, bool knock, Vector3 from, string what)
    {
        var r = hero.TakeHit(dmg * Mult, from, weight, blockable, knock); if (r == Hero.Result.Missed) return r; Happened?.Invoke(r.ToString().ToLowerInvariant() + " " + what); if (r == Hero.Result.Dodged) return r;
        struck = true; freeze = .06f; if (hero.Dead) { Felled(); return r; }
        if (r == Hero.Result.Parried) { freeze = .14f; strainRest = 4; if (what != "haul") { Tire(26); Check2(); } } return r;
    }

    /// The hook and its rope. The hook hangs and swings under the jib head, is cast, bites, is dragged and thrown; the pictures of the jib come from the movements, the hook from here.
    void Hang(float dt)
    {
        if (rope == Rope.Gone || dt <= 0) return; lastHook = hookAt; Vector3 tip = Tip; float ground = Pos.y + .22f;
        switch (rope)
        {
            case Rope.Hang: case Rope.Hoist:
                float want = rope == Rope.Hoist ? .7f : mind == Mind.Work ? 2.0f + .9f * Mathf.Sin(Time.time * .45f) : Loose || mind == Mind.Stagger ? 3.2f : RopeRest; ropeLen = Mathf.MoveTowards(ropeLen, want, 3.5f * dt);
                var goal = tip + Vector3.down * ropeLen; hookV += ((goal - hookAt) * 70 - hookV * 7) * dt; hookV = Vector3.ClampMagnitude(hookV, 30); hookAt += hookV * dt; break;
            case Rope.Fall:
                hookV += Vector3.down * G * dt; hookAt += hookV * dt; spin += 500 * dt;
                if (hookAt.y <= ground + .03f && hookV.y < 0)
                {
                    // it bites into the quay and stays there until the winch has it out again
                    hookAt.y = ground; rope = Rope.Stuck; hookV = Vector3.zero; markT = -1; Sound.At("hook_land", hookAt, 1); Sound.At("slam", hookAt, .8f, 1.1f); rig.Shake(.55f); FX.Puff(hookAt, FX.Dust, 28, 3); FX.Chips(hookAt, 14); FX.Sparks(hookAt, 12); Surge(hookAt, 1.9f);
                    if (!struck && Flat(hero.Pos - hookAt).magnitude < 1.9f && Mathf.Abs(hero.Pos.y - Pos.y) < 1) Land(30, 0, false, true, hookAt, "drop"); Happened?.Invoke("hook stuck");
                }
                break;
            case Rope.Sweep:
                // out at the end of the rope, where the jib head points, a little behind it
                var way = Flat(tip - Pos); way = way.sqrMagnitude > .01f ? way.normalized : transform.forward; var there = Pos + way * far + Vector3.up * .45f; hookAt = Vector3.Lerp(hookAt, there, 1 - Mathf.Exp(-13 * dt)); hookV = (hookAt - lastHook) / dt; break;
            case Rope.Fly:
                float step = 22 * Rate * dt; hookAt += flyDir * step; flown += step; spin += 700 * dt;
                if (flown > 12.5f || !Inside(hookAt, .4f) || hookAt.y <= ground) { rope = Rope.Lie; hookV = Vector3.zero; hookAt.y = ground; Sound.At("hook_land", hookAt, .7f, 1.25f); FX.Chips(hookAt, 6); FX.Sparks(hookAt, 8); } break;
            case Rope.Back:
                // sent back by a block at the last moment: into its own house
                var home = Bone("chest").position + Bone("chest").up * .4f; hookAt = Vector3.MoveTowards(hookAt, home, 26 * dt); spin += 700 * dt;
                if ((hookAt - home).sqrMagnitude < .5f)
                {
                    rope = Rope.Hang; hookV = Vector3.up * 3; health = Mathf.Max(Least, health - 45); strain += 45; strainRest = 4; Blink(new Color(.18f, .19f, .18f)); Sound.At("hit_heavy", home, 1); Sound.At("hook_ring", home, .9f, .85f); FX.Burst(home); rig.Shake(.5f); leanDir = -transform.forward; leanV += 150; Happened?.Invoke("own hook");
                    if (!Check2()) { mind = Mind.Flinch; glowTo = 1; Do("flinch", .05f); }
                }
                break;
        }
        if (hookAt.y < ground) { hookAt.y = ground; if (hookV.y < 0) hookV.y *= -.25f; }
    }

    void LateUpdate()
    {
        if (!hero || cur == null && mind != Mind.Stalk) return;
        leanV += (-lean * 170 - leanV * 13) * Time.deltaTime; lean += leanV * Time.deltaTime; if (Mathf.Abs(lean) > .05f && freeze <= 0) { var c = Bone("chest"); c.rotation = Quaternion.AngleAxis(lean, Vector3.Cross(Vector3.up, leanDir)) * c.rotation; }
        if (rope == Rope.Gone) return;
        // the hook goes where the rope has it, whatever the movement says
        Vector3 tip = Tip, d = hookAt - tip; float len = d.magnitude; d = len > .05f ? d / len : Vector3.down; bool lies = rope == Rope.Stuck || rope == Rope.Lie;
        var w = Bone("weapon"); var along = lies ? (Vector3.down + Flat(d) * .45f).normalized : d; var fwd = Vector3.Cross(transform.right, along); if (fwd.sqrMagnitude < .01f) fwd = transform.forward;
        var turn = Quaternion.LookRotation(fwd.normalized, along); if (rope == Rope.Fall || rope == Rope.Fly || rope == Rope.Back) turn = Quaternion.AngleAxis(spin, along) * turn;
        w.SetPositionAndRotation(hookAt - along * (lies ? HookMid * .55f : HookMid), turn);
        if (!line) return; Vector3 end = w.position; float slack = Mathf.Max(0, (lies ? len * 1.04f : ropeLen) - len), ground = Pos.y + .05f;
        for (int i = 0; i < line.positionCount; i++) { float k = i / (line.positionCount - 1f); var p = Vector3.Lerp(tip, end, k); p.y -= Mathf.Sin(k * Mathf.PI) * (slack * .6f + (lies ? Mathf.Min(1.2f, len * .08f) : 0)); if (p.y < ground) p.y = ground; line.SetPosition(i, p); }
        // the ring on the quay that says where the hook comes down
        if (spot) { spot.enabled = markT >= 0; if (markT >= 0) { markT += Time.deltaTime; float r = 1.9f, beat = .5f + .5f * Mathf.Sin(markT * 14); spot.widthMultiplier = .14f + .10f * beat; var col = new Color(1, .62f + .2f * beat, .30f, .55f + .35f * beat); spot.startColor = spot.endColor = col; for (int i = 0; i < spot.positionCount; i++) { float a = i * Mathf.PI * 2 / spot.positionCount; spot.SetPosition(i, mark + new Vector3(Mathf.Cos(a) * r, .06f, Mathf.Sin(a) * r)); } } }
    }

    public override bool Touch(Vector3 a, Vector3 b, float r, out Vector3 at, out string what)
    {
        at = default; what = "joint"; if (Ending || mind == Mind.Back && cur != null && cur.name == "unbolted") return false;
        // a hook that lies on the quay or sticks in it can be hit: the rope jerks the crane
        if ((rope == Rope.Stuck || rope == Rope.Lie) && dragT <= 0 && SegmentDistance(a, b, hookAt, hookAt + Vector3.up * .5f, out var on) < r + .42f) { at = on; what = "hook"; return true; }
        bool hit = base.Touch(a, b, r, out at, out what);
        // with the guard gone the winch lies open at its back
        if (hit && what == "plate" && stage >= 2 && Vector3.Dot(transform.forward, Flat(hero.Pos - Pos).normalized) < -.35f) what = "core"; return hit;
    }

    protected override bool Jars => false;
    public override void Struck(float dmg, float str, Vector3 at, bool heavy, string what)
    {
        if (Ending) return; if (mind == Mind.Work) Rouse();
        if (what == "hook")
        {
            if (!Loose) Tire(heavy ? 38 : 25); strainRest = 4; Blink(new Color(.12f, .13f, .12f)); leanDir = Flat(hookAt - Pos).normalized; leanV += heavy ? 150 : 95; rig.Shake(.2f);
            Sound.At("hook_ring", at, 1, Random.Range(.95f, 1.06f)); Sound.At("rope_creak", (Tip + hookAt) / 2, .8f, 1.3f); FX.Sparks(at, heavy ? 18 : 10); FX.Chips(at, 4); Happened?.Invoke("hook struck"); Check2(); return;
        }
        if (what == "core") dmg *= 1.3f; if (Loose) dmg *= 1.4f;
        // spent after the carousel, or busy with a hook that won't come: this is where running in pays
        if (spent) str *= hero.CounterReady ? 3.0f : 2.3f; else if (Recovering) str *= 1.35f;
        health = Mathf.Max(Least, health - dmg); if (!Loose) Tire(str); strainRest = 3.5f; Blink(new Color(.16f, .17f, .16f)); leanDir = Flat(Pos - hero.Pos).normalized; leanV += heavy ? 90 : 45;
        Sound.At(what == "plate" ? "hit_plate" : what == "core" ? "hit_core" : "hit", at, heavy ? .9f : .8f, Random.Range(.84f, .96f)); if (heavy) Sound.At("hit_heavy", at, .9f, .9f); FX.Sparks(at, heavy ? 18 : 9); if (what == "core") FX.Arc(at, heavy ? 22 : 12); FX.Chips(at, heavy ? 6 : 3); Check2();
    }

    public override void Shocked(float dmg, float str)
    {
        if (Ending || Loose) return; if (mind == Mind.Work) Rouse(); health = Mathf.Max(Least, health - dmg); Tire(str); strainRest = 3.5f; Blink(new Color(.10f, .20f, .18f)); FX.Arc(Bone("chest").position, 20); Check2();
    }

    bool Check2()
    {
        if (Loose || Ending || mind == Mind.Stagger || mind == Mind.Back || mind == Mind.Notice || mind == Mind.Work) return false;
        bool end = health <= Least + .5f && !forced; if (strain < StrainMax && !end) return false; forced |= end; Buckle(); return true;
    }
    void Buckle()
    {
        if (Loose || Ending || mind == Mind.Stagger) return; last = stage == 3 && health <= Least + .5f; strain = StrainMax; rate = 1; spent = false; follow = false; dragT = 0; markT = -1; if (rope != Rope.Gone) rope = Rope.Hang;
        mind = Mind.Stagger; glowTo = .25f; Do("stagger", .08f); Sound.At("stagger", Pos, 1, .8f); Sound.Duck(true); rig.Shake(.5f); FX.Burst(Bone("chest").position + Vector3.up * .5f - transform.forward * .5f); Happened?.Invoke("buckled");
    }

    /// The hero has the wrench on a bolt. The first two each tear a part off; in the last stage every pull costs it dearly and the last one takes the hook.
    public override void Unbolt()
    {
        strain = 0; forced = false; rounds = 0; Sound.Duck(false);
        if (stage == 3) { health -= maxHealth * .14f; if (last || health <= maxHealth * .05f) { health = 1; mind = Mind.Dying; Do("death", .12f); Happened?.Invoke("final"); return; } Happened?.Invoke("pulled again"); mind = Mind.Back; Do("unbolted", .12f); return; }
        health = Mathf.Min(health, maxHealth * Floor[stage - 1]); Happened?.Invoke("stage " + (stage + 1)); mind = Mind.Back; Do("unbolted", .12f);
    }

    void PartOff()
    {
        Sound.At("pop", Pos, 1); Sound.At("plate", Pos, .9f, .85f); FX.Burst(Bone("chest").position + transform.forward * .5f + Vector3.up * .4f);
        if (stage == 1) { stage = 2; Throw(guard, Vector3.up * 4 - transform.forward * 2.6f + transform.right * 1.2f); }
        else if (stage == 2) { stage = 3; Throw(visor, Vector3.up * 4.6f - transform.right * 1.8f + transform.forward * 1.4f); FX.Arc(Bone("head").position + Vector3.up * .4f, 30); }
    }
    /// A part becomes a loose thing that lands and stays on the quay.
    void Throw(Renderer part, Vector3 v)
    {
        if (!part || !part.enabled) return; var m = new Mesh(); ((SkinnedMeshRenderer)part).BakeMesh(m, true); var c = new GameObject(part.name); c.transform.SetPositionAndRotation(part.transform.position, part.transform.rotation); c.transform.localScale = part.transform.lossyScale; c.AddComponent<MeshFilter>().sharedMesh = m; c.AddComponent<MeshRenderer>().sharedMaterials = part.sharedMaterials;
        var p = new GameObject("Fallen " + part.name); p.transform.position = c.GetComponent<Renderer>().bounds.center; c.transform.SetParent(p.transform, true); part.enabled = false; p.AddComponent<FallenPart>().Throw(v, Pos.y);
    }

    void Surge(Vector3 at, float reach) { wave = .3f; waveFar = reach; waveAt = at; Breakable.Burst(at, reach, 3); }
    void Wave(float dt)
    {
        if (wave < 0 || !ring) return; wave += 9 * dt; float fade = 1 - wave / waveFar; if (fade <= 0) { wave = -1; ring.enabled = false; return; }
        ring.enabled = true; ring.widthMultiplier = .18f + .26f * fade; var c = new Color(.92f, .88f, .74f, .15f + .55f * fade); ring.startColor = ring.endColor = c; for (int i = 0; i < ring.positionCount; i++) { float a = i * Mathf.PI * 2 / ring.positionCount; ring.SetPosition(i, waveAt + new Vector3(Mathf.Cos(a) * wave, .05f, Mathf.Sin(a) * wave)); }
    }

    // The yard gate on the mole: open until it has seen somebody, shut while they fight, open again when one of them is down
    void FindGate()
    {
        var rs = new Renderer[2]; Vector3 mid = Vector3.zero; int n = 0;
        for (int i = 0; i < 2; i++) { var g = GameObject.Find("YardGate_" + i); if (!g) continue; leaf[i] = g.transform; rs[i] = g.GetComponentInChildren<Renderer>(); leafAt[i] = g.transform.position; leafTurn[i] = g.transform.rotation; if (rs[i]) { mid += rs[i].bounds.center; n++; } }
        if (n > 0) mid /= n;
        for (int i = 0; i < 2; i++)
        {
            if (!leaf[i] || !rs[i]) { leaf[i] = null; continue; } var b = rs[i].bounds; bool z = b.size.z > b.size.x; var c = b.center; float side = z ? Mathf.Sign(c.z - mid.z) : Mathf.Sign(c.x - mid.x); if (n < 2) side = i == 0 ? -1 : 1;
            // each leaf hangs on its outer post and swings away from the quay
            hinge[i] = c + (z ? Vector3.forward * b.extents.z : Vector3.right * b.extents.x) * side; var swung = Quaternion.AngleAxis(85, Vector3.up) * (c - hinge[i]); leafSign[i] = Vector3.Dot(swung, Flat(c - transform.position)) > 0 ? 1 : -1;
        }
        var col = GameObject.Find("COL_yardgate"); if (col) gateCol = col.GetComponentsInChildren<Collider>();
    }
    void Gate(bool open, bool loud)
    {
        if (gateCol != null) foreach (var c in gateCol) if (c) c.enabled = !open; float to = open ? 1 : 0; if (to == gateTo) return; gateTo = to; if (!loud) { gateOpen = to; Swing2(); } else if (leaf[0]) Sound.At("gate", leaf[0].position, .8f, 1.2f);
    }
    void GateTick(float dt) { if (gateOpen == gateTo) return; gateOpen = Mathf.MoveTowards(gateOpen, gateTo, dt / 1.6f); Swing2(); if (gateOpen == gateTo && leaf[0]) Sound.At("knock_metal", leaf[0].position, .9f, .7f); }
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
        var hud = FindFirstObjectByType<Hud>(); bar = new GameObject("Stevedore bar", typeof(RectTransform)); bar.transform.SetParent(hud.transform, false); bar.transform.SetAsFirstSibling(); var all = (RectTransform)bar.transform; all.anchorMin = Vector2.zero; all.anchorMax = Vector2.one; all.offsetMin = all.offsetMax = Vector2.zero;
        var row = new GameObject("row", typeof(RectTransform)); row.transform.SetParent(bar.transform, false); var rt = (RectTransform)row.transform; rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.offsetMin = rt.offsetMax = Vector2.zero;
        Image Box(Transform p, float x, float y, float w, float h, Color col, bool fill = false) { var g = new GameObject("box", typeof(RectTransform)); g.transform.SetParent(p, false); var r = (RectTransform)g.transform; r.anchorMin = r.anchorMax = new Vector2(.5f, 0); r.pivot = new Vector2(0, 0); r.anchoredPosition = new Vector2(x, y); r.sizeDelta = new Vector2(w, h); var im = g.AddComponent<Image>(); im.color = col; im.raycastTarget = false; if (fill) { im.sprite = Sprite.Create(Texture2D.whiteTexture, new Rect(0, 0, 4, 4), Vector2.one * .5f); im.type = Image.Type.Filled; im.fillMethod = Image.FillMethod.Horizontal; } return im; }
        Text Words(Transform p, string words, float y, int size) { var g = new GameObject("text", typeof(RectTransform)); g.transform.SetParent(p, false); var r = (RectTransform)g.transform; r.anchorMin = r.anchorMax = new Vector2(.5f, 0); r.pivot = new Vector2(.5f, .5f); r.anchoredPosition = new Vector2(0, y); r.sizeDelta = new Vector2(1400, size * 1.4f); var x = g.AddComponent<Text>(); x.font = hud ? hud.font : Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf"); x.fontSize = size; x.alignment = TextAnchor.MiddleCenter; x.color = new Color(.90f, .87f, .78f); x.text = words; x.raycastTarget = false; g.AddComponent<Shadow>().effectColor = new Color(0, 0, 0, .85f); return x; }
        var ink = new Color(.035f, .04f, .04f, .82f); Box(row.transform, -424, 100, 848, 26, ink); lag = Box(row.transform, -420, 104, 840, 18, new Color(.78f, .74f, .62f), true); hp = Box(row.transform, -420, 104, 840, 18, new Color(.55f, .11f, .09f), true); Box(row.transform, -424, 78, 848, 12, ink); st = Box(row.transform, -420, 80, 840, 8, new Color(.62f, .70f, .70f), true);
        Box(row.transform, -160, 141, 320, 44, ink); Words(row.transform, "The Stevedore", 163, 36);
        over = Words(bar.transform, "The last shift is over", 560, 84); over.color = Color.clear;
    }
    protected override void OnDisable() { base.OnDisable(); if (bar) bar.SetActive(false); if (ring) ring.enabled = false; if (spot) spot.enabled = false; if (line) line.enabled = false; }
    protected override void OnEnable() { base.OnEnable(); if (line && rope != Rope.Gone) line.enabled = true; }
}
