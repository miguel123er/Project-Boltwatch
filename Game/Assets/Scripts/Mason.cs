using UnityEngine;

/// The Mason. Lays paving until someone walks onto its floor.
public class Mason : Actor
{
    public const float StrainMax = 100;
    public float strain; public int phase = 1; public string lastAttack = "";
    public int[] landed = new int[8];
    public Renderer plate, emblem; public Transform leash;
    [HideInInspector] public Hero hero; [HideInInspector] public Rig rig; [HideInInspector] public bool awake;
    public System.Action<string> Happened;

    enum Mind { Work, Notice, Stalk, Attack, Charge, Stagger, Kneel, Opened, Dying, Dead }
    Mind mind; float wait, kneelT, strainRest, circle, chargeT, hugT, stepT, chargeHit; bool struck, finalPull, fromHalf; Vector3 lastTip, lastGrip; Vector2 loco;
    Material eyes, core; float glow = 1, glowTo = 1; TrailRenderer trail; System.Random dice = new System.Random();

    public bool Loose => mind == Mind.Kneel || mind == Mind.Stagger && t > .75f;
    public bool Gone => mind == Mind.Dead;
    public bool Ending => mind == Mind.Dying || mind == Mind.Dead;
    public bool Attacking => mind == Mind.Attack || mind == Mind.Charge;
    public bool Recovering => mind == Mind.Attack && (cur.active.Length == 2 ? t > cur.active[1] + .05f : t > .3f);
    public bool Unblockable => cur != null && (cur.name.StartsWith("charge") || cur.name == "stomp");
    /// Seconds until the current attack can hurt, or -1.
    public float Incoming => mind == Mind.Charge ? (cur.name == "charge" ? Mathf.Max(0, (Flat(hero.Pos - Pos).magnitude - 1.9f) / 6.4f) : 9) : mind == Mind.Attack && cur.active.Length == 2 && t < cur.active[1] ? Mathf.Max(0, cur.active[0] - t) / rate : -1;
    public void Seed(int s) => dice = new System.Random(s);
    float Roll() => (float)dice.NextDouble();
    static Vector3 Flat(Vector3 v) { v.y = 0; return v; }

    // Body volumes the wrench can hit: bone, start and length along it, radius
    static readonly (string bone, float a, float b, float r)[] Body =
    {
        ("chest", .10f, .85f, .66f), ("pelvis", -.10f, .30f, .46f), ("head", .05f, .35f, .30f), ("thigh.L", .0f, .58f, .25f), ("thigh.R", .0f, .58f, .25f), ("shin.L", .0f, .62f, .26f), ("shin.R", .0f, .62f, .26f),
        ("upperarm.L", .0f, .78f, .26f), ("upperarm.R", .0f, .78f, .26f), ("forearm.L", .0f, .80f, .24f), ("forearm.R", .0f, .80f, .24f)
    };

    protected override void Awake()
    {
        base.Awake();
        foreach (var r in anim.GetComponentsInChildren<Renderer>())
        {
            var ms = r.sharedMaterials; bool mine = false;
            for (int i = 0; i < ms.Length; i++) { if (!ms[i]) continue; if (ms[i].name == "eye") { ms[i] = eyes = new Material(ms[i]); mine = true; } else if (ms[i].name == "core") { ms[i] = core = new Material(ms[i]); mine = true; } }
            if (mine) r.sharedMaterials = ms;
        }
        anim.Play("work");
    }

    void Start()
    {
        cur = clips["work"]; var g = new GameObject("trail"); g.transform.SetParent(Bone("weapon"), false); g.transform.position = Along("weapon", 1.35f); trail = g.AddComponent<TrailRenderer>();
        trail.time = .2f; trail.minVertexDistance = .08f; trail.widthCurve = AnimationCurve.Linear(0, .6f, 1, 0); trail.sharedMaterial = FX.Soft; trail.startColor = new Color(.80f, .82f, .74f, .28f); trail.endColor = new Color(.7f, .72f, .66f, 0); trail.emitting = false;
    }

    public void Tick(float dt)
    {
        glow = Mathf.MoveTowards(glow, glowTo, dt * (glowTo > glow ? 9 : 4)); if (eyes) eyes.SetColor("_Emission", new Color(.005f, 1.0f, .045f) * (mind == Mind.Dead ? 0 : glow * 1.25f)); if (core) core.SetColor("_Emission", new Color(.85f, .07f, .05f) * (phase == 2 && mind != Mind.Dead ? 1.1f + .5f * Mathf.Sin(Time.time * 9) : .05f));
        dt = Step(dt); if (dt <= 0) return;
        strainRest -= dt; if (strainRest <= 0 && !Loose) strain = Mathf.Max(0, strain - 5 * dt);
        var to = Flat(hero.Pos - Pos); float dist = to.magnitude, ang = Vector3.SignedAngle(transform.forward, to, Vector3.up); Vector3 planar = Vector3.zero;
        hugT = dist < 2.1f || Mathf.Abs(ang) > 100 && dist < 3 ? hugT + dt : Mathf.Max(0, hugT - dt * 2);

        switch (mind)
        {
            case Mind.Work:
                if (t >= cur.length) { t -= cur.length; prevT = t - .001f; }
                if (Crossed(cur.hits[0])) { Sound.At("tamp", Pos, .8f, Random.Range(.96f, 1.04f)); FX.Puff(Along("weapon", 1.5f), FX.Dust, 6, .8f); }
                if (dist < 6.2f) Wake(); break;
            case Mind.Notice: if (t > .45f) Turn(to, 150 * dt); if (Crossed(.55f)) { Sound.At("horn", Pos, .9f); glowTo = 2.4f; FX.Steam(this); rig.Shake(.15f); } if (t >= cur.length) Stalk(.25f); break;
            case Mind.Stalk: planar = Prowl(to, dist, ang, dt); break;
            case Mind.Attack: Swing(to, dist, dt); break;
            case Mind.Charge: planar = Barge(to, dist, dt); break;
            case Mind.Stagger: if (Crossed(.78f)) { Sound.At("kneel", Pos, 1); rig.Shake(.4f); FX.Puff(Pos + transform.forward * .4f, FX.Dust, 20, 2); } if (t >= cur.length) { mind = Mind.Kneel; Do("kneel", .15f); } break;
            case Mind.Kneel: kneelT -= dt; if (kneelT <= 0 && !finalPull) { strain = 0; Happened?.Invoke("recovered"); mind = Mind.Opened; Do("enrage", .3f); } break;
            case Mind.Opened:
                if (cur.name == "unbolted" && Crossed(cur.pop)) PlateOff();
                if (cur.name == "unbolted" && t >= cur.length) { Do("enrage", .15f); }
                if (cur.name == "enrage") { Turn(to, 90 * dt); if (Crossed(.95f)) { Sound.At("horn", Pos, 1, phase == 2 ? .8f : 1); FX.Steam(this); glowTo = 2.6f; rig.Shake(.3f); if (dist < 3.6f) hero.Shove(to.normalized * 9); } if (t >= cur.length) Stalk(.15f); }
                break;
            case Mind.Dying:
                if (Crossed(cur.pop)) { Sound.At("pop", Pos, 1); Sound.At("powerdown", Pos, 1); glowTo = 0; FX.Burst(Bone("chest").position + transform.forward * .7f + Vector3.up * .4f); rig.Shake(.5f); health = 0; }
                if (Crossed(cur.impact)) { Sound.At("slam", Pos, 1, .8f); rig.Shake(.8f); FX.Puff(Pos + transform.forward * 1.2f, FX.Dust, 40, 3); }
                if (t >= cur.length) { mind = Mind.Dead; Happened?.Invoke("dead"); } break;
        }
        // It never leaves its paving for the water
        var home = Flat(Pos - leash.position); if (home.magnitude > 8.3f) planar -= home.normalized * Mathf.Max(0, Vector3.Dot(planar, home.normalized));
        Move(planar, dt); home = Flat(Pos - leash.position); if (home.magnitude > 8.5f) { cc.enabled = false; transform.position -= home.normalized * (home.magnitude - 8.5f); cc.enabled = true; }
        trail.emitting = mind == Mind.Attack && !cur.left && cur.name != "stomp" && cur.active.Length == 2 && t > cur.active[0] - .08f && t < cur.active[1] + .04f;
    }

    public void Wake() { if (mind != Mind.Work) return; awake = true; mind = Mind.Notice; Do("notice", .25f); Happened?.Invoke("awake"); }
    void Stalk(float w) { mind = Mind.Stalk; glowTo = 1; wait = w; circle = Roll() < .5f ? -1 : 1; loco = Vector2.zero; cur = null; rate = 1; anim.CrossFadeInFixedTime("Walk", .25f); }

    Vector3 Prowl(Vector3 to, float dist, float ang, float dt)
    {
        wait -= dt; float pace = phase == 2 ? 1.25f : 1; Turn(to, 125 * pace * dt);
        Vector3 dir = dist > 3.3f ? to.normalized : dist < 1.9f ? -to.normalized * .6f : Vector3.Cross(Vector3.up, to.normalized) * circle * .6f;
        var v = Mathf.Abs(ang) > 70 ? Vector3.zero : dir * 1.55f * pace; var l = transform.InverseTransformDirection(v); loco = Vector2.Lerp(loco, new Vector2(l.x, l.z), 1 - Mathf.Exp(-5 * dt));
        // Stepping in place while it turns, so the feet never skate
        float shuffle = Mathf.Abs(ang) > 25 && loco.magnitude < .5f ? .5f : 0; anim.SetFloat("X", loco.x / pace + shuffle * Mathf.Sign(ang)); anim.SetFloat("Z", loco.y / pace); anim.SetFloat("Pace", pace);
        stepT += dt * pace * (loco.magnitude > .2f || shuffle > 0 ? 1 : 0); if (stepT > .60f) { stepT = 0; Tread(); }
        if (wait <= 0) Choose(dist, ang); return transform.TransformDirection(new Vector3(loco.x, 0, loco.y));
    }

    void Tread() { Sound.At("tread", Pos, .7f, Random.Range(.92f, 1.06f)); float d = Vector3.Distance(Pos, hero.Pos); rig.Shake(Mathf.Clamp01(1 - d / 9) * .09f); FX.Puff(Pos + transform.right * Random.Range(-.4f, .4f), FX.Dust, 4, .7f); }

    void Choose(float dist, float ang)
    {
        float a = Mathf.Abs(ang); string pick;
        if (hugT > 2.0f && dist < 2.8f) { pick = "stomp"; hugT = 0; }
        else if (a > 75) return;                          // keeps turning rather than swinging at nothing
        else if (dist > 5.4f) { if (Roll() < .65f) pick = "charge"; else { wait = .8f; return; } }
        else if (dist > 4.3f) { if (Roll() < .25f) pick = "charge"; else { wait = .15f; return; } }
        else
        {
            float r = Roll(); pick = dist < 2.7f ? (r < .38f ? "jab" : r < .70f ? "sweep" : "slam") : (r < .50f ? "slam" : r < .88f ? "sweep" : "jab");
            if (pick == lastAttack && Roll() < .6f) pick = pick == "slam" ? "sweep" : pick == "sweep" ? "jab" : "slam";
        }
        Begin(pick);
    }

    void Begin(string a)
    {
        lastAttack = a; struck = false; Stats.Attack(a); glowTo = 3.2f; float speed = phase == 2 ? 1.14f : 1; push = Vector3.zero;
        if (a == "charge") { mind = Mind.Charge; chargeT = 0; chargeHit = 0; Do("charge_start", .2f, speed); Sound.At("horn", Pos, .7f, 1.25f); FX.Steam(this); }
        else { mind = Mind.Attack; Do(a, .2f, speed); Sound.At("servo", Pos, .8f, a == "jab" ? 1.3f : a == "slam" ? .85f : 1); }
    }

    protected override float MoveScale() => mind != Mind.Attack || cur.move[2] <= 0 ? 1 : Mathf.Clamp((Flat(hero.Pos - Pos).magnitude - 1.7f) / 1.6f, .15f, 1.25f);

    void Swing(Vector3 to, float dist, float dt)
    {
        // Follows you through the wind-up, then commits. That commitment is the opening.
        bool blow = cur.active.Length == 2; float commit = blow ? cur.active[0] - (cur.name == "slam" ? .20f : .14f) : 0; if (t < commit) Turn(to, (cur.name == "backhand" ? 150 : 115) * rate * dt); else glowTo = 1.2f;
        if (blow && Crossed(cur.active[0] - .04f)) Sound.At(cur.name == "jab" ? "whoosh_heavy" : "whoosh_big", Pos, .9f, cur.name == "slam" ? .9f : 1.05f);
        if (Crossed(cur.impact))
        {
            bool slam = cur.name == "slam"; var at = slam ? Along("weapon", 1.5f) : Bone("foot.R").position; at.y = .05f; Sound.At("slam", at, 1, slam ? 1 : .85f); rig.Shake(slam ? .65f : .5f); FX.Puff(at, FX.Dust, slam ? 34 : 24, slam ? 2.6f : 3.2f); FX.Chips(at, slam ? 16 : 8);
            float r = slam ? 1.55f : 2.5f; if (!struck && Flat(hero.Pos - at).magnitude < r) Deliver(slam ? 42 : 30, slam ? 55 : 0, slam, !slam, at);
        }
        if (cur.name == "sweep" && t > 1.28f && dist < 4.4f && !backhandRolled) { backhandRolled = true; if (Roll() < (phase == 2 ? .85f : .5f)) { struck = false; glowTo = 3.2f; Stats.Attack("backhand"); Do("backhand", .10f, rate); Sound.At("servo", Pos, .7f, 1.15f); return; } }
        if (blow && Crossed(cur.active[1] + .05f)) Stats.Over();
        if (t < .1f) backhandRolled = false;
        if (t >= cur.Free) Stalk(phase == 2 ? .10f + Roll() * .40f : .30f + Roll() * .65f);
    }
    bool backhandRolled;

    Vector3 Barge(Vector3 to, float dist, float dt)
    {
        if (cur.name == "charge_start") { Turn(to, 130 * dt); if (t >= cur.length) { Do("charge", .08f, 1.05f); } return Vector3.zero; }
        if (cur.name == "charge")
        {
            chargeT += dt; if (dist > 2.6f) Turn(to, 42 * dt); stepT += dt; if (stepT > .30f) { stepT = 0; Tread(); }
            if (!struck && dist < 1.75f && Vector3.Dot(transform.forward, to.normalized) > .1f) Deliver(36, 0, false, true, Pos);
            bool edge = Flat(Pos - leash.position).magnitude > 8.1f && Vector3.Dot(transform.forward, Flat(Pos - leash.position)) > 0;
            if (edge && !struck) { strain += 14; strainRest = 3; Sound.At("slam", Pos, .8f, 1.1f); rig.Shake(.5f); FX.Puff(Pos + transform.forward, FX.Dust, 24, 2.4f); CheckStrain(); if (mind != Mind.Charge) return Vector3.zero; }
            if (edge || chargeT > 1.7f || struck && chargeT > .2f && (chargeHit += dt) > .25f || Vector3.Dot(transform.forward, to) < -1.2f) { Do("charge_end", .1f); Stats.Over(); Sound.At("skid", Pos, .8f); glowTo = 1; }
            return transform.forward * 6.4f;
        }
        if (t >= cur.Free) Stalk(.3f + Roll() * .5f); return transform.forward * Mathf.Lerp(4.5f, 0, t / .4f);
    }

    void Deliver(float dmg, float weight, bool blockable, bool knock, Vector3 from)
    {
        float was = hero.health; var r = hero.TakeHit(dmg * (phase == 2 ? 1.12f : 1), from, weight, blockable, knock); Stats.Outcome(r, was - hero.health); if (r == Hero.Result.Missed || r == Hero.Result.Dodged) return; struck = true;
        int i = System.Array.IndexOf(Names, cur.name); if (r == Hero.Result.Hit && i >= 0) landed[i]++;
        freeze = .06f;
        if (r == Hero.Result.Parried) { strain += 30; strainRest = 4; freeze = .14f; CheckStrain(); if (mind == Mind.Attack && cur.name != "slam") { mind = Mind.Attack; Do("flinch", .05f, .7f); struck = true; } }
    }
    public static readonly string[] Names = { "slam", "sweep", "backhand", "jab", "stomp", "charge" };

    void LateUpdate()
    {
        if (!hero || cur == null) return; bool left = cur.left; Vector3 tip = left ? Along("hand.L", .55f) : Along("weapon", 1.35f), grip = left ? Along("forearm.L", .2f) : Along("weapon", .25f);
        if (mind == Mind.Attack && !struck && freeze <= 0 && cur.name != "stomp" && cur.Hot(t))
            for (int i = 0; i <= 4 && !struck; i++)
            {
                float k = i / 4f; Vector3 h0 = hero.Pos + Vector3.up * .3f, h1 = hero.Pos + Vector3.up * 1.45f; var p = Vector3.Lerp(lastTip, tip, k); float r = left ? .36f : .40f;
                bool head = SegmentDistance(p, p, h0, h1, out _) < r + .24f, shaft = SegmentDistance(Vector3.Lerp(lastGrip, grip, k), p, h0, h1, out _) < .12f + .24f; if (!head && !shaft) continue;
                float d = cur.name == "slam" ? 50 : cur.name == "jab" ? 23 : 34; if (!head) d *= .6f; Deliver(d, cur.name == "slam" ? 62 : cur.name == "jab" ? 30 : 46, true, cur.name == "slam" && head, Pos);
            }
        lastTip = tip; lastGrip = grip;
    }

    public bool Touch(Vector3 a, Vector3 b, float r, out Vector3 at)
    {
        at = default; if (mind == Mind.Dying || mind == Mind.Dead || mind == Mind.Opened && cur.name == "unbolted") return false; float best = 9;
        foreach (var v in Body) { var bn = Bone(v.bone); float d = SegmentDistance(a, b, bn.position + bn.up * v.a, bn.position + bn.up * v.b, out var on) - v.r; if (d < best) { best = d; at = on + ((a + b) / 2 - on).normalized * v.r; } }
        return best < r;
    }

    public void Struck(float dmg, float str, Vector3 at, bool heavy)
    {
        Wake(); bool core = phase == 2 && Vector3.Dot(transform.forward, Flat(hero.Pos - Pos).normalized) > .5f; if (core) dmg *= 1.3f; if (Loose) dmg *= 1.4f;
        bool opening = Recovering; if (opening) str *= 1.35f;
        health = Mathf.Max(phase == 1 ? maxHealth * .34f : 1, health - dmg); strain += Loose ? 0 : str; strainRest = 3.5f; Blink(new Color(.16f, .17f, .16f)); Sound.At(heavy ? "hit_heavy" : "hit", at, 1, Random.Range(.93f, 1.07f)); FX.Sparks(at, heavy ? 16 : 8); FX.Chips(at, heavy ? 6 : 3); CheckStrain();
    }

    void CheckStrain()
    {
        if (Loose || mind == Mind.Stagger || mind == Mind.Opened || mind == Mind.Dying || mind == Mind.Dead || mind == Mind.Notice) return;
        bool half = phase == 1 && !fromHalf && health <= maxHealth * .5f, last = phase == 2 && health <= 1; if (strain < StrainMax && !half && !last) return;
        finalPull = last; fromHalf |= half; strain = StrainMax; kneelT = 5.5f; mind = Mind.Stagger; glowTo = .25f; Do("stagger", .08f); Sound.At("stagger", Pos, 1); rig.Shake(.5f); FX.Steam(this); Happened?.Invoke("loose");
    }

    /// The hero has the wrench on a bolt.
    public void Unbolt()
    {
        bool end = phase == 2 && (finalPull || health <= maxHealth * .2f); health = end ? 1 : Mathf.Max(phase == 1 ? maxHealth * .30f : 1, health - maxHealth * .18f); strain = 0; Happened?.Invoke(end ? "final" : "unbolt");
        mind = end ? Mind.Dying : Mind.Opened; Do(end ? "death" : "unbolted", .12f);
    }

    void PlateOff()
    {
        Sound.At("pop", Pos, 1); FX.Steam(this); FX.Burst(Bone("chest").position + transform.forward * .7f + Vector3.up * .4f);
        if (phase == 2) return; phase = 2; if (!plate) return;
        // The plate becomes a loose object that lands and stays on the floor
        var p = new GameObject("Fallen plate"); p.transform.SetPositionAndRotation(plate.transform.position, plate.transform.rotation); Vector3 mid = default;
        foreach (var r in new[] { plate, emblem })
        {
            var m = new Mesh(); var s = (SkinnedMeshRenderer)r; s.BakeMesh(m, true); var c = new GameObject(r.name); c.transform.SetPositionAndRotation(r.transform.position, r.transform.rotation); c.transform.localScale = r.transform.lossyScale; c.AddComponent<MeshFilter>().sharedMesh = m; c.AddComponent<MeshRenderer>().sharedMaterials = r.sharedMaterials;
            if (r == plate) { mid = c.GetComponent<Renderer>().bounds.center; p.transform.position = mid; p.transform.rotation = Quaternion.LookRotation(Bone("chest").up, transform.forward); } c.transform.SetParent(p.transform, true); r.enabled = false;
        }
        p.AddComponent<FallenPlate>().Throw(Vector3.up * 4.2f + transform.right * 2.6f + transform.forward * 1.2f);
    }
}
