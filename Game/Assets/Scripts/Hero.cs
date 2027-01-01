using UnityEngine;

public class Hero : Actor
{
    public const float LightCost = 15, HeavyCost = 28, RollCost = 20, SprintCost = 13, Regen = 36;
    public float stamina = 100; public int flasks = 3; public bool locked;
    public int parries, hitsTaken, lightsLanded, heaviesLanded, rolls, counters;
    [HideInInspector] public Pad pad;
    [HideInInspector] public Mason foe; [HideInInspector] public Rig rig; [HideInInspector] public Transform view;

    enum Act { Move, Attack, Charge, Roll, Block, Hurt, Heal, Unbolt, Dead }
    Act act; enum Want { None, Light, Heavy, Roll, Heal, Use } Want want; float wantT;
    float rest, blockT, charge, stepPhase, blend; Vector3 vel, rollDir; bool landed, healed; int combo; float counterT; Vector3 lastA, lastB; TrailRenderer trail;
    Vector2 blendDir;

    public override bool FeetFree => act == Act.Roll || act == Act.Dead || cur != null && cur.name == "knockdown";
    public bool Busy => act != Act.Move && act != Act.Block;
    public bool Unbolting => act == Act.Unbolt; public bool Drinking => act == Act.Heal && !healed; public bool CounterReady => counterT > 0;
    public void Shove(Vector3 v) { if (!Dead) push = v; }
    public bool Blocking => act == Act.Block; public bool Sprinting { get; private set; }
    public bool Safe => act == Act.Unbolt || act == Act.Dead || cur != null && Busy && cur.Safe(t);
    public bool CanUnbolt => act != Act.Hurt && act != Act.Unbolt && act != Act.Dead && act != Act.Heal && act != Act.Charge && foe.Loose && Flat(foe.Pos - Pos).magnitude < 3.1f && Vector3.Dot(foe.transform.forward, Flat(Pos - foe.Pos).normalized) > .25f;
    static Vector3 Flat(Vector3 v) { v.y = 0; return v; }

    void Start()
    {
        var g = new GameObject("trail"); g.transform.SetParent(Bone("weapon"), false); g.transform.position = Along("weapon", .74f); trail = g.AddComponent<TrailRenderer>();
        trail.time = .16f; trail.minVertexDistance = .04f; trail.widthCurve = AnimationCurve.Linear(0, .24f, 1, 0); trail.sharedMaterial = FX.Soft; trail.startColor = new Color(.85f, .93f, .90f, .42f); trail.endColor = new Color(.6f, .8f, .78f, 0); trail.emitting = false;
        anim.Play("Move"); gameObject.AddComponent<Tail>().Init(this, 4); gameObject.AddComponent<Feet>().Init(this, .12f, 1, .15f);
        // Drawn last and marked, so the part of the hero behind the Mason can show through as a quiet outline
        foreach (var r in anim.GetComponentsInChildren<SkinnedMeshRenderer>())
        {
            if (r.name == "Flask") { flask = r; flask.enabled = false; continue; }
            foreach (var m in r.materials) { m.renderQueue = 2460; m.SetFloat("_Mark", 7); }
            var c = new GameObject("behind").AddComponent<SkinnedMeshRenderer>(); c.transform.SetParent(r.transform, false); c.sharedMesh = r.sharedMesh; c.bones = r.bones; c.rootBone = r.rootBone; c.updateWhenOffscreen = true; c.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var all = new Material[r.sharedMaterials.Length]; for (int i = 0; i < all.Length; i++) all[i] = FX.Behind; c.sharedMaterials = all;
        }
    }

    public void Tick(float dt)
    {
        if (pad.light) Queue(Want.Light); if (pad.heavy) Queue(Want.Heavy); if (pad.roll) Queue(Want.Roll); if (pad.heal) Queue(Want.Heal); if (pad.use) Queue(Want.Use);
        wantT -= dt; if (wantT <= 0) want = Want.None;
        dt = Step(dt); if (dt <= 0) return; Sprinting = false;
        counterT -= dt; guardRest = act == Act.Block ? .32f : guardRest - dt; rest -= dt; if (rest <= 0 && act != Act.Dead) stamina = Mathf.Min(100, stamina + Regen * (act == Act.Block ? .4f : 1) * dt);
        Vector3 wish = Wish(), planar = Vector3.zero; if (locked && foe.Dead) locked = false;

        switch (act)
        {
            case Act.Move: planar = Walk(wish, dt); if (!TryAct(wish) && pad.block) StartBlock(); break;
            case Act.Block:
                blockT += dt; if (cur.name != "block" && t >= cur.Free) Do("block", .1f);
                planar = cur.name == "block" ? wish * 1.5f : Vector3.zero; if (cur.name == "block") Face(wish, 420 * dt);
                if (cur.name == "block_hit" && t < .18f) break;
                if (!TryAct(wish) && !pad.block && blockT > .18f && (cur.name == "block" || t >= cur.Free)) Free();
                break;
            case Act.Charge:
                Face(wish, 300 * dt); charge += dt; if (cur.name == "heavy_charge" && t >= cur.length) Do("heavy_hold", .05f);
                if (want == Want.Roll) { want = Want.None; if (Spend(RollCost)) { Roll(wish); break; } }
                if (charge > .38f && !pad.heavyHeld || charge > 1.5f) { stepFrom = Flat(foe.Pos - Pos).magnitude; Do("heavy", .04f); Stats.Swung("heavy"); act = Act.Attack; landed = false; combo = 0; Sound.At("whoosh_heavy", Pos, .8f, 1, .22f); }
                break;
            case Act.Attack:
                if (t < (cur.active.Length > 0 ? cur.active[0] : 0) - .02f) Aim(wish, dt);
                // A roll can break off a wind-up, or follow straight after the blow
                if ((t >= cur.cancel || want == Want.Roll && (t < cur.active[0] - .03f || t > cur.active[1] + .02f)) && TryAct(wish)) break;
                if (t >= cur.Free && (wish.sqrMagnitude > .01f || pad.block)) Free(); else if (t >= cur.length) Free();
                break;
            case Act.Roll: if ((t >= cur.Free || counterT > 0 && want == Want.Light && t > .46f) && TryAct(wish)) break; if (t >= cur.Free && wish.sqrMagnitude > .01f || t >= cur.length) Free(); break;
            case Act.Hurt:
                // Back on your feet after a broken guard, with enough breath for one roll
                if (cur.name == "guard_break" && Crossed(cur.Free - .05f)) stamina = Mathf.Max(stamina, 30);
                if (t >= cur.Free && !TryAct(wish)) Free(); break;
            case Act.Heal:
                planar = wish * .7f;
                if (!healed && t >= cur.heal) { healed = true; flasks--; Stats.Healed(health); health = Mathf.Min(maxHealth, health + 55); Sound.At("drink", Pos, .7f); FX.Puff(Pos + Vector3.up * 1.2f, new Color(.72f, .86f, .82f), 10, .9f); }
                if (t >= cur.Free) Free(); break;
            case Act.Unbolt:
                // Settle into place in front of the robot, then heave
                var spot = foe.Pos + foe.transform.forward * 2.15f; if (t < .3f) { var d = Flat(spot - Pos); cc.Move(d * Mathf.Min(1, dt * 12)); Turn(foe.Pos - Pos, 720 * dt); }
                foreach (var h in cur.heaves) if (Crossed(h)) { Sound.At("ratchet", Pos + transform.forward, .9f, .9f + h * .2f); rig.Shake(.12f); FX.Sparks(Along("weapon", .8f), 5); }
                if (Crossed(cur.pop)) { rig.Shake(.5f); rig.Punch(6); }
                if (t >= cur.Free) Free(); break;
        }
        Move(planar, dt); Steps(dt);
        if (foe.awake && act != Act.Unbolt)
        {
            // Keep clear of its chest when it leans over, and of the whole body once it has fallen
            var f = foe.transform.forward; var from = Flat(Pos - foe.Pos); float along = Vector3.Dot(from, f); bool down = foe.Ending && foe.t > 1.6f;
            if (down) { var off = from - f * Mathf.Clamp(along, 0, 1.9f); if (off.magnitude < 1.25f) cc.Move((off.sqrMagnitude > .01f ? off.normalized : foe.transform.right) * Mathf.Min(1.25f - off.magnitude, 2.6f * dt)); }
            else if (!foe.Ending && along > 0 && from.magnitude < 1.85f) cc.Move(from.normalized * Mathf.Min(1.85f - from.magnitude, 3.2f * dt));
        }
        if (foe.awake && !foe.Ending && act != Act.Unbolt) { var o = Flat(Pos - foe.leash.position); if (o.magnitude > 9.8f) cc.Move(o.normalized * Mathf.Max(9.8f - o.magnitude, -6 * dt)); }      // the deep edge is out of bounds while it fights
        trail.emitting = act == Act.Attack && cur.active.Length == 2 && t > cur.active[0] - .05f && t < cur.active[1] + .03f;
    }

    void Queue(Want w) { want = w; wantT = w == Want.Use ? .6f : .28f; if (w == Want.Roll) rollWish = Wish(); }
    Vector3 rollWish; float guardRest;
    bool Spend(float c) { if (stamina <= 1) { Stats.Tired(); return false; } stamina = Mathf.Max(0, stamina - c); rest = stamina <= 0 ? 1.1f : .55f; return true; }
    Vector3 Wish() { var f = Flat(view.forward).normalized; var r = new Vector3(f.z, 0, -f.x); return Vector3.ClampMagnitude(f * pad.move.y + r * pad.move.x, 1); }
    void Face(Vector3 wish, float deg) { if (locked) Turn(foe.Pos - Pos, deg * 1.4f); else Turn(wish, deg); }
    /// Steers a swing onto the robot: when locked on, or when it is roughly where the player points.
    void Aim(Vector3 wish, float dt)
    {
        var to = Flat(foe.Pos - Pos); bool near = foe.awake && !foe.Ending && to.magnitude < 4.2f && Vector3.Angle(wish.sqrMagnitude > .04f ? wish : transform.forward, to) < 60; if (locked || near) Turn(to, 620 * dt); else Turn(wish, 260 * dt);
    }
    /// Steps in as far as the blow needs, so a swing that looks in reach is in reach.
    protected override float MoveScale()
    {
        if (act != Act.Attack || cur.move.Length != 3 || !foe.awake || foe.Ending) return 1; var to = Flat(foe.Pos - Pos); if (to.magnitude > 4.2f || Vector3.Angle(transform.forward, to) > 50) return 1;
        return Mathf.Clamp((stepFrom - 1.85f) / cur.move[2], .12f, 1.8f);
    }
    float stepFrom;
    void Free() { act = Act.Move; cur = null; rate = 1; combo = 0; anim.CrossFadeInFixedTime(locked ? "Strafe" : "Move", .14f); wasLocked = locked; }
    bool wasLocked;

    Vector3 Walk(Vector3 wish, float dt)
    {
        cur = null; bool run = pad.sprint && wish.sqrMagnitude > .3f && stamina > 1; bool strafe = locked && !run;
        Sprinting = run; if (run) { stamina -= SprintCost * dt; rest = Mathf.Max(rest, .25f); }
        float top = run ? 6.0f : strafe ? 3.2f : 4.0f; vel = Vector3.MoveTowards(vel, wish * top, (wish == Vector3.zero ? 22 : 17) * dt);
        if (strafe != wasLocked) { wasLocked = strafe; anim.CrossFadeInFixedTime(strafe ? "Strafe" : "Move", .15f); }
        if (strafe) { Turn(foe.Pos - Pos, 540 * dt); var l = transform.InverseTransformDirection(vel); blendDir = Vector2.Lerp(blendDir, new Vector2(l.x, l.z), 1 - Mathf.Exp(-14 * dt)); anim.SetFloat("X", blendDir.x); anim.SetFloat("Z", blendDir.y); }
        else { Turn(wish, (run ? 480 : 620) * dt); blend = Mathf.Lerp(blend, vel.magnitude, 1 - Mathf.Exp(-14 * dt)); anim.SetFloat("Speed", blend); blendDir = new Vector2(0, blend); }
        // Steps never fall behind the ground: beyond the fastest gait, the legs turn over quicker
        float fast = strafe ? clips["jog"].speed : clips["sprint"].speed; anim.SetFloat("Pace", Mathf.Clamp(vel.magnitude / fast, 1, 1.25f));
        return vel;
    }

    bool TryAct(Vector3 wish)
    {
        var w = want; if (w == Want.None) return false; want = Want.None;
        switch (w)
        {
            case Want.Use: if (CanUnbolt) { act = Act.Unbolt; Do("unbolt", .12f); foe.Unbolt(); locked = true; return true; } break;
            case Want.Roll: if (Spend(RollCost)) { Roll(wish); return true; } break;
            case Want.Light:
                if (CanUnbolt) { want = Want.Use; return TryAct(wish); } stepFrom = Flat(foe.Pos - Pos).magnitude;
                if (counterT > 0 && Spend(LightCost)) { counterT = 0; combo = 0; act = Act.Attack; landed = false; vel = Vector3.zero; Turn(foe.Pos - Pos, 180); Do("counter", .05f); Stats.Swung("counter"); Sound.At("whoosh_heavy", Pos, .8f, 1.15f, .12f); return true; }
                if (!Spend(LightCost)) break; int next = act == Act.Attack && cur.name.StartsWith("light") ? combo % 3 + 1 : 1; combo = next; act = Act.Attack; landed = false; vel = Vector3.zero;
                if (wish.sqrMagnitude > .1f && !locked) Turn(wish, 90); Do("light" + next, next == 1 ? .07f : .05f); Stats.Swung("light" + next); Sound.At(next == 3 ? "whoosh_heavy" : "whoosh", Pos, .55f, .95f + next * .05f, next == 3 ? .42f : .30f); return true;
            case Want.Heavy: if (!Spend(HeavyCost)) break; act = Act.Charge; charge = 0; vel = Vector3.zero; Do("heavy_charge", .08f); return true;
            case Want.Heal: if (flasks > 0 && health < maxHealth) { act = Act.Heal; healed = false; vel = Vector3.zero; Do("heal", .1f); return true; } break;
        }
        return false;
    }

    void Roll(Vector3 wish)
    {
        rolls++; act = Act.Roll; vel = Vector3.zero;
        if (wish.sqrMagnitude <= .04f) wish = rollWish; if (wish.sqrMagnitude > .04f) { Turn(wish, 360); Do("roll", .04f); } else Do("backstep", .04f);
        Sound.At("roll", Pos, .5f); FX.Puff(Pos, FX.Dust, 6, .8f);
    }

    void StartBlock() { act = Act.Block; blockT = guardRest > 0 ? .2f : 0; vel = Vector3.zero; Do("block", .06f); Sound.At("guard", Pos, .25f); }

    void Steps(float dt)
    {
        float s = act == Act.Move ? new Vector2(cc.velocity.x, cc.velocity.z).magnitude : 0; if (s < .4f) { stepPhase = .3f; return; }
        stepPhase += dt * Mathf.Lerp(1.9f, 3.7f, s / 6); if (stepPhase >= 1) { stepPhase -= 1; bool wet = Pos.y < -.12f; Sound.At(wet ? "splash" : "step", Pos, .16f + s * .03f, Random.Range(.92f, 1.08f)); if (wet) FX.Puff(Pos + Vector3.up * .25f, FX.Foam, 5, .6f); }
    }

    SkinnedMeshRenderer flask;
    /// Runs after animation, when the wrench is where the player sees it.
    void LateUpdate()
    {
        if (flask) flask.enabled = act == Act.Heal && cur != null && t > .20f && t < 1.16f;
        Vector3 a = Along("weapon", .30f), b = Along("weapon", .86f);
        if (act == Act.Attack && !landed && freeze <= 0 && cur.Hot(t))
            for (int i = 0; i <= 3 && !landed; i++)
            {
                float k = i / 3f; if (!foe.Touch(Vector3.Lerp(lastA, a, k), Vector3.Lerp(lastB, b, k), .19f, out var at, out var what)) continue;
                landed = true; bool heavy = cur.name == "heavy", counter = cur.name == "counter"; float full = heavy ? Mathf.InverseLerp(.38f, 1.1f, charge) : 0;
                if (heavy) heaviesLanded++; else if (counter) counters++; else lightsLanded++;
                float dmg = heavy ? Mathf.Lerp(24, 38, full) : counter ? 28 : cur.name == "light3" ? 15 : 10, strain = heavy ? Mathf.Lerp(20, 32, full) : counter ? 26 : cur.name == "light3" ? 11 : 7;
                float was = foe.health; foe.Struck(dmg, strain, at, heavy || counter, what); Stats.Landed(cur.name, was - foe.health); float stop = heavy ? Mathf.Lerp(.13f, .18f, full) : counter ? .14f : cur.name == "light3" ? .11f : .08f; freeze = stop; foe.freeze = Mathf.Max(foe.freeze, stop * .7f); rig.Shake(heavy || counter ? .36f : .17f); rig.Punch(heavy || counter ? 4 : 1.2f);
            }
        lastA = a; lastB = b;
    }

    public enum Result { Missed, Dodged, Blocked, Parried, Broken, Hit }

    /// A blow reaches the hero. Returns what came of it.
    public Result TakeHit(float dmg, Vector3 from, float weight, bool blockable, bool knock)
    {
        if (act == Act.Dead) return Result.Missed; if (Safe) { if (act == Act.Roll) Ready(.95f); return Result.Dodged; }
        var dir = Flat(from - Pos).normalized; bool front = Vector3.Dot(transform.forward, dir) > .1f;
        if (act == Act.Block && front && blockable)
        {
            if (blockT < .20f && cur.name == "block")
            {
                parries++; Ready(1.2f); stamina = Mathf.Min(100, stamina + 12); Do("parry", .03f); act = Act.Hurt; freeze = .12f; Blink(new Color(.16f, .19f, .18f)); rig.Shake(.25f); rig.Punch(5);
                Sound.At("parry", Pos, 1); FX.Sparks(Along("weapon", .5f), 22); return Result.Parried;
            }
            stamina -= weight; rest = .8f; health -= dmg * .12f; FX.Sparks(Along("weapon", .3f), 8); Sound.At("clank", Pos, .9f, Random.Range(.9f, 1.05f)); rig.Shake(.22f); freeze = .07f;
            if (health <= 0) { stamina = Mathf.Max(0, stamina); Die(); return Result.Broken; }
            if (stamina > 0) { Do("block_hit", .03f); return Result.Blocked; }
            stamina = 0; rest = 1.3f; act = Act.Hurt; Do("guard_break", .04f); Sound.At("break", Pos, .9f); return Result.Broken;
        }
        hitsTaken++; health -= dmg; Blink(new Color(.24f, .03f, .025f)); rig.Shake(knock ? .7f : .4f); freeze = .09f; Sound.At("hurt", Pos, .9f, Random.Range(.95f, 1.05f)); FX.Puff(Pos + Vector3.up, FX.Dust, 8, 1.2f); vel = Vector3.zero;
        if (health <= 0) { Die(); return Result.Hit; }
        transform.rotation = Quaternion.LookRotation(dir); act = Act.Hurt; Do(knock ? "knockdown" : "hit", .04f); return Result.Hit;
    }

    /// A well-timed roll or block opens a short window for the counter swing.
    void Ready(float time) { if (counterT <= 0) { Sound.At("glint", Pos, .7f); FX.Glint(Along("weapon", .8f)); } counterT = time; }
    void Die() { health = 0; act = Act.Dead; locked = false; Do("death", .08f); }
}
