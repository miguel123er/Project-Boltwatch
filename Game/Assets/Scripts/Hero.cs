using UnityEngine;

public class Hero : Actor
{
    public const float LightCost = 15, HeavyCost = 28, RollCost = 20, SprintCost = 13, Regen = 36;
    public float stamina = 100; public int flasks = 3; public bool locked;
    public int parries, hitsTaken, lightsLanded, heaviesLanded, rolls;
    [HideInInspector] public Pad pad;
    [HideInInspector] public Mason foe; [HideInInspector] public Rig rig; [HideInInspector] public Transform view;

    enum Act { Move, Attack, Charge, Roll, Block, Hurt, Heal, Unbolt, Dead }
    Act act; enum Want { None, Light, Heavy, Roll, Heal, Use } Want want; float wantT;
    float rest, blockT, charge, stepPhase, blend; Vector3 vel, rollDir; bool landed, healed; int combo; Vector3 lastA, lastB; TrailRenderer trail;
    Vector2 blendDir;

    public bool Busy => act != Act.Move && act != Act.Block;
    public bool Unbolting => act == Act.Unbolt;
    public void Shove(Vector3 v) { if (!Dead) push = v; }
    public bool Blocking => act == Act.Block; public bool Sprinting { get; private set; }
    public bool Safe => act == Act.Unbolt || act == Act.Dead || cur != null && Busy && cur.Safe(t);
    public bool CanUnbolt => act == Act.Move && foe.Loose && Flat(foe.Pos - Pos).magnitude < 3.1f && Vector3.Dot(foe.transform.forward, Flat(Pos - foe.Pos).normalized) > .25f;
    static Vector3 Flat(Vector3 v) { v.y = 0; return v; }

    void Start()
    {
        var g = new GameObject("trail"); g.transform.SetParent(Bone("weapon"), false); g.transform.position = Along("weapon", .74f); trail = g.AddComponent<TrailRenderer>();
        trail.time = .16f; trail.minVertexDistance = .04f; trail.widthCurve = AnimationCurve.Linear(0, .24f, 1, 0); trail.sharedMaterial = FX.Soft; trail.startColor = new Color(.85f, .93f, .90f, .42f); trail.endColor = new Color(.6f, .8f, .78f, 0); trail.emitting = false;
        anim.Play("Move");
    }

    public void Tick(float dt)
    {
        if (pad.light) Queue(Want.Light); if (pad.heavy) Queue(Want.Heavy); if (pad.roll) Queue(Want.Roll); if (pad.heal) Queue(Want.Heal); if (pad.use) Queue(Want.Use);
        wantT -= dt; if (wantT <= 0) want = Want.None;
        dt = Step(dt); if (dt <= 0) return; Sprinting = false;
        rest -= dt; if (rest <= 0 && act != Act.Dead) stamina = Mathf.Min(100, stamina + Regen * (act == Act.Block ? .4f : 1) * dt);
        Vector3 wish = Wish(), planar = Vector3.zero; if (locked && foe.Dead) locked = false;

        switch (act)
        {
            case Act.Move: planar = Walk(wish, dt); if (!TryAct(wish) && pad.block) StartBlock(); break;
            case Act.Block:
                blockT += dt; if (cur.name != "block" && t >= cur.Free) Do("block", .1f);
                planar = cur.name == "block" ? wish * 1.5f : Vector3.zero; if (cur.name == "block") Face(wish, 420 * dt);
                if (!TryAct(wish) && !pad.block && blockT > .18f && (cur.name == "block" || t >= cur.Free)) Free();
                break;
            case Act.Charge:
                Face(wish, 300 * dt); charge += dt; if (cur.name == "heavy_charge" && t >= cur.length) Do("heavy_hold", .05f);
                if (want == Want.Roll && Spend(RollCost)) { Roll(wish); break; }
                if (charge > .38f && !pad.heavyHeld || charge > 1.5f) { Do("heavy", .04f); Stats.Swung("heavy"); act = Act.Attack; landed = false; combo = 0; Sound.At("whoosh_heavy", Pos, .8f, 1, .22f); }
                break;
            case Act.Attack:
                if (t < (cur.active.Length > 0 ? cur.active[0] : 0) - .04f) Face(wish, 260 * dt);
                if (t >= cur.cancel && TryAct(wish)) break;
                if (t >= cur.Free && (wish.sqrMagnitude > .01f || pad.block)) Free(); else if (t >= cur.length) Free();
                break;
            case Act.Roll: if (t >= cur.Free && TryAct(wish)) break; if (t >= cur.Free && wish.sqrMagnitude > .01f || t >= cur.length) Free(); break;
            case Act.Hurt: if (t >= cur.Free && !TryAct(wish)) Free(); break;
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

    void Queue(Want w) { want = w; wantT = .28f; }
    bool Spend(float c) { if (stamina <= 1) { Stats.Tired(); return false; } stamina = Mathf.Max(0, stamina - c); rest = stamina <= 0 ? 1.1f : .55f; return true; }
    Vector3 Wish() { var f = Flat(view.forward).normalized; var r = new Vector3(f.z, 0, -f.x); return Vector3.ClampMagnitude(f * pad.move.y + r * pad.move.x, 1); }
    void Face(Vector3 wish, float deg) { if (locked) Turn(foe.Pos - Pos, deg * 1.4f); else Turn(wish, deg); }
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
                if (CanUnbolt) { want = Want.Use; return TryAct(wish); }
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
        if (wish.sqrMagnitude > .04f) { Turn(wish, 360); Do("roll", .04f); } else Do("backstep", .04f);
        Sound.At("roll", Pos, .5f); FX.Puff(Pos, FX.Dust, 6, .8f);
    }

    void StartBlock() { act = Act.Block; blockT = 0; vel = Vector3.zero; Do("block", .06f); Sound.At("guard", Pos, .25f); }

    void Steps(float dt)
    {
        float s = act == Act.Move ? new Vector2(cc.velocity.x, cc.velocity.z).magnitude : 0; if (s < .4f) { stepPhase = .3f; return; }
        stepPhase += dt * Mathf.Lerp(1.9f, 3.7f, s / 6); if (stepPhase >= 1) { stepPhase -= 1; bool wet = Pos.y < -.12f; Sound.At(wet ? "splash" : "step", Pos, .16f + s * .03f, Random.Range(.92f, 1.08f)); if (wet) FX.Puff(Pos + Vector3.up * .25f, FX.Foam, 5, .6f); }
    }

    /// Runs after animation, when the wrench is where the player sees it.
    void LateUpdate()
    {
        Vector3 a = Along("weapon", .30f), b = Along("weapon", .86f);
        if (act == Act.Attack && !landed && freeze <= 0 && cur.Hot(t))
            for (int i = 0; i <= 3 && !landed; i++)
            {
                float k = i / 3f; if (!foe.Touch(Vector3.Lerp(lastA, a, k), Vector3.Lerp(lastB, b, k), .17f, out var at)) continue;
                landed = true; bool heavy = cur.name == "heavy"; float full = heavy ? Mathf.InverseLerp(.38f, 1.1f, charge) : 0;
                if (heavy) heaviesLanded++; else lightsLanded++;
                float dmg = heavy ? Mathf.Lerp(24, 38, full) : cur.name == "light3" ? 15 : 10, strain = heavy ? Mathf.Lerp(20, 32, full) : cur.name == "light3" ? 11 : 7;
                float was = foe.health; foe.Struck(dmg, strain, at, heavy); Stats.Landed(cur.name, was - foe.health); float stop = heavy ? Mathf.Lerp(.10f, .15f, full) : .06f; freeze = stop; foe.freeze = Mathf.Max(foe.freeze, stop * .7f); rig.Shake(heavy ? .34f : .13f); if (heavy) rig.Punch(3);
            }
        lastA = a; lastB = b;
    }

    public enum Result { Missed, Dodged, Blocked, Parried, Broken, Hit }

    /// A blow reaches the hero. Returns what came of it.
    public Result TakeHit(float dmg, Vector3 from, float weight, bool blockable, bool knock)
    {
        if (act == Act.Dead) return Result.Missed; if (Safe) return Result.Dodged;
        var dir = Flat(from - Pos).normalized; bool front = Vector3.Dot(transform.forward, dir) > .1f;
        if (act == Act.Block && front && blockable)
        {
            if (blockT < .20f && cur.name == "block")
            {
                parries++; stamina = Mathf.Min(100, stamina + 12); Do("parry", .03f); act = Act.Hurt; freeze = .12f; Blink(new Color(.16f, .19f, .18f)); rig.Shake(.25f); rig.Punch(5);
                Sound.At("parry", Pos, 1); FX.Sparks(Along("weapon", .5f), 22); return Result.Parried;
            }
            stamina -= weight; rest = .8f; health -= dmg * .12f; FX.Sparks(Along("weapon", .3f), 8); Sound.At("clank", Pos, .9f, Random.Range(.9f, 1.05f)); rig.Shake(.22f); freeze = .07f;
            if (health <= 0) { Die(); return Result.Broken; }
            if (stamina > 0) { Do("block_hit", .03f); return Result.Blocked; }
            stamina = 0; rest = 1.3f; act = Act.Hurt; Do("guard_break", .04f); Sound.At("break", Pos, .9f); return Result.Broken;
        }
        hitsTaken++; health -= dmg; Blink(new Color(.24f, .03f, .025f)); rig.Shake(knock ? .7f : .4f); freeze = .09f; Sound.At("hurt", Pos, .9f, Random.Range(.95f, 1.05f)); FX.Puff(Pos + Vector3.up, FX.Dust, 8, 1.2f); vel = Vector3.zero;
        if (health <= 0) { Die(); return Result.Hit; }
        transform.rotation = Quaternion.LookRotation(dir); act = Act.Hurt; Do(knock ? "knockdown" : "hit", .04f); return Result.Hit;
    }

    void Die() { health = 0; act = Act.Dead; locked = false; Do("death", .08f); }
}
