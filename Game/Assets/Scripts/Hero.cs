using System.Collections.Generic;
using UnityEngine;

public class Hero : Actor
{
    public const float LightCost = 15, HeavyCost = 28, SprintCost = 13, Regen = 36;
    public float stamina = 100, coil; public int flasks = 3; public bool locked;
    public int parries, hitsTaken, lightsLanded, heaviesLanded, rolls, counters;
    [HideInInspector] public Pad pad;
    [HideInInspector] public Foe foe; [HideInInspector] public Rig rig; [HideInInspector] public Transform view;

    enum Act { Move, Attack, Charge, Roll, Block, Hurt, Heal, Unbolt, Jolt, Dead, Shoot }
    Act act; enum Want { None, Light, Heavy, Roll, Heal, Use, Jolt, Off } Want want; float wantT;
    float rest, blockT, charge, stepPhase, blend; Vector3 vel, rollDir; bool landed, healed; int combo; float counterT; Vector3 lastA, lastB; Smear trail; Jar jar; int effort;
    Vector2 blendDir;
    /// What the hero is doing by its plain name. Sticks, shield and gun have movements of their own for some of it: "block" may really be "tro_block".
    public string Kind { get; private set; } = "";
    new void Do(string name, float fade = .1f, float speed = 1, float from = 0) { Kind = name; base.Do(Own(name), fade, speed, from); }
    string Own(string n) { if (Offs.InHand && clips.Has(Offs.Now.moves + "_" + n)) return Offs.Now.moves + "_" + n; var m = Arms.Now.moves; return m != "" && clips.Has(m + "_" + n) ? m + "_" + n : n; }

    public override bool FeetFree => act == Act.Roll || act == Act.Dead || cur != null && (Kind == "knockdown" || Kind == "backstep" && t > .04f && t < .30f);
    public bool Busy => act != Act.Move && act != Act.Block;
    public bool Unbolting => act == Act.Unbolt; public bool Drinking => act == Act.Heal && !healed; public bool CounterReady => counterT > 0;
    /// Where its feet are taking it, for anything that has to aim ahead.
    public Vector3 Going => act == Act.Move ? cc.velocity : Vector3.zero; public bool Swinging => act == Act.Attack && freeze <= 0 && cur.Hot(t);
    /// The two heroes share every movement, the wrench and the tonic. Only the body and the voice differ.
    public static string Voice = "a"; bool woman; public Outfit outfit;
    public void Be(bool w) { woman = w; Voice = w ? "b" : "a"; Dress(); }
    /// Shows what is worn now.
    public void Dress() => outfit.Show(woman, Gear.Worn);
    /// A swing that meets a canister sends it back.
    public void Batted(Vector3 at) { counters++; freeze = .09f; Charge(15); rig.Shake(.25f); rig.Punch(3); Sound.At("parry", at, .9f, 1.2f); FX.Sparks(at, 16); }
    public void Shove(Vector3 v) { if (!Dead) push = v; }
    public bool Blocking => act == Act.Block; public bool Sprinting { get; private set; }
    public bool Safe => act == Act.Unbolt || act == Act.Dead || cur != null && Busy && cur.Safe(t);
    public bool CanUnbolt => act != Act.Hurt && act != Act.Unbolt && act != Act.Dead && act != Act.Heal && act != Act.Charge && foe.Loose && Flat(foe.Pos - Pos).magnitude < foe.Grip + .95f && Vector3.Dot(foe.transform.forward, Flat(Pos - foe.Pos).normalized) > .25f;
    static Vector3 Flat(Vector3 v) { v.y = 0; return v; }

    Smear trail2; static readonly Color Steel = new Color(.85f, .93f, .90f, .42f), Answer = new Color(.62f, .98f, .90f, .62f);
    /// A short sound of effort with the big swings.
    void Heave(float loud) => Sound.At("grunt_" + Voice + effort++ % 3, Pos + Vector3.up * 1.3f, loud, .92f + .03f * (effort % 4));
    void Start()
    {
        trail2 = Smear.On(this, "offhand", .1f, .62f, .14f, Steel); trail = Smear.On(this, "weapon", .2f, .86f, .15f, Steel); jar = Jar.On(this);
        anim.Play("Move"); gameObject.AddComponent<Tail>().Init(this, 4); gameObject.AddComponent<Feet>().Init(this, .12f, 1, .15f);
        // Drawn last and marked, so the part of the hero behind the Mason can show through as a quiet outline
        var bare = anim.GetComponentsInChildren<SkinnedMeshRenderer>(); outfit.Init();
        foreach (var r in bare)
        {
            if (r.name == "Flask") { flask = r; flask.enabled = false; continue; } if (r.transform.parent.name == "Outfit") continue;
            foreach (var m in r.materials) { m.renderQueue = 2460; m.SetFloat("_Mark", 7); }
            var c = new GameObject("behind").AddComponent<SkinnedMeshRenderer>(); c.transform.SetParent(r.transform, false); c.sharedMesh = r.sharedMesh; c.bones = r.bones; c.rootBone = r.rootBone; c.updateWhenOffscreen = true; c.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var all = new Material[r.sharedMaterials.Length]; for (int i = 0; i < all.Length; i++) all[i] = FX.Behind; c.sharedMaterials = all;
        }
        // Every weapon hangs in the same hand, and only one of them shows
        held = new Renderer[Arms.All.Length][]; for (int i = 0; i < held.Length; i++) held[i] = System.Array.Find(bare, r => r.name == Arms.All[i].key).GetComponentsInChildren<Renderer>(true); lefts = new Renderer[Arms.All.Length + Offs.All.Length][]; for (int i = 0; i < lefts.Length; i++) { string k = i < Arms.All.Length ? Arms.All[i].key + "_left" : Offs.All[i - Arms.All.Length].key; var l = System.Array.Find(bare, r => r.name == k); lefts[i] = l ? l.GetComponentsInChildren<Renderer>(true) : new Renderer[0]; } Wield(Arms.Held);
        Be(woman);
    }
    Renderer[][] held, lefts; int shown = -1, shownLeft = -2; float leftArm; string leftRest = "";
    /// The left hand: the second stick, the shield or the gun, or nothing while it is needed for a bottle or a bolt. Its arm is laid over the walking and the wrench's swings.
    void Left()
    {
        bool two = Arms.Now.both && Arms.Now.moves != "", busy = act == Act.Unbolt || act == Act.Heal || act == Act.Jolt; int n = busy ? -1 : two ? Arms.Held : Offs.InHand ? Arms.All.Length + Offs.Held : -1;
        if (n != shownLeft) { shownLeft = n; for (int i = 0; i < lefts.Length; i++) foreach (var r in lefts[i]) r.enabled = i == n; trail2.Clear(); }
        string m = two ? Arms.Now.moves : Offs.InHand ? Offs.Now.moves : ""; bool own = cur != null && m != "" && cur.name.StartsWith(m + "_"); float to = n >= 0 && !own && (act == Act.Move || act == Act.Attack || act == Act.Charge || act == Act.Block || act == Act.Roll && !two && t > .42f) ? 1 : 0; // Out of a roll the shield comes up, not upside down at the floor
        if (anim.layerCount < 2) return; if (m != "" && m != leftRest) { leftRest = m; anim.CrossFadeInFixedTime(m + "_rest", leftArm > .1f ? .12f : 0, 1); } leftArm = Mathf.MoveTowards(leftArm, to, Time.deltaTime * 10); anim.SetLayerWeight(1, leftArm);
    }
    void Wield(int n) { if (held == null || n == shown) return; shown = n; for (int i = 0; i < held.Length; i++) foreach (var r in held[i]) r.enabled = i == n; var w = Arms.All[n]; trail.Reach(w.root * .7f, w.tip + .04f); trail2.Reach(w.root * .7f, w.tip + .04f); trail.Clear(); }
    /// Takes the next weapon in hand.
    public bool Swap() { int n = Arms.Next; if (n == Arms.Held || act != Act.Move && act != Act.Block) return false; if (act == Act.Block) Free(); Arms.Hold(n); rest = Mathf.Max(rest, .3f); Sound.At("clank", Pos, .45f, Arms.Now.pitch); FX.Glint(Along("weapon", Arms.Now.trail)); return true; }

    /// The next thing for the left hand, or nothing there.
    public bool SwapOff() { int n = Offs.Next; if (n == Offs.Held || Arms.Now.both || act != Act.Move && act != Act.Block) return false; if (act == Act.Block) Free(); Offs.Hold(n); rest = Mathf.Max(rest, .3f); Sound.At("clank", Pos, .4f, n == Offs.Trowel ? .75f : 1.25f); if (n > 0) FX.Glint(Along("offhand", .2f)); return true; }
    /// Rivets in the gun. Every hit with the weapon in the right hand brings some back.
    public float load = Offs.None; void Load(float by) { if (!Offs.Has(Offs.Riveter)) return; int was = (int)(load + .01f); load = Mathf.Min(Offs.Full, load + by); if ((int)(load + .01f) > was && Offs.Gun) Sound.At("rivet_load", Pos + Vector3.up, .45f, .95f + .06f * was); }

    public void Tick(float dt)
    {
        if (pad.light) Queue(Want.Light); if (pad.off || pad.heavy && Offs.InHand && act == Act.Block) Queue(Want.Off); else if (pad.heavy) Queue(Want.Heavy); if (pad.roll) Queue(Want.Roll); if (pad.heal) Queue(Want.Heal); if (pad.use) Queue(Want.Use); if (pad.jolt) Queue(Want.Jolt);
        if ((pad.light || pad.heavy) && act == Act.Attack && cur != null) { taps++; tapT = t; } if (act != Act.Attack && act != Act.Charge) Tempo = 0;
        wantT -= dt; if (wantT <= 0) want = Want.None; Dud -= dt; Dry -= dt; if (Traits.Jolt && act != Act.Dead && !Mason && coil < 100) Coil(Traits.JoltFill * dt);
        dt = Step(dt); if (dt <= 0) return; Sprinting = false;
        Net(); counterT -= dt; guardRest = act == Act.Block ? .32f : guardRest - dt; rest -= dt; if (rest <= 0 && act != Act.Dead) stamina = Mathf.Min(Traits.Stamina, stamina + Regen * (act == Act.Block ? .4f : 1) * dt);
        Vector3 wish = Wish(), planar = Vector3.zero; if (locked && foe.Dead) locked = false;

        switch (act)
        {
            case Act.Move: planar = Walk(wish, dt); if (!TryAct(wish) && pad.block) StartBlock(); break;
            case Act.Block:
                blockT += dt; if (Kind != "block" && t >= cur.Free) Do("block", .1f);
                planar = Kind == "block" ? wish * 1.5f : Vector3.zero; if (Kind == "block") Face(wish, 420 * dt);
                if (Kind == "block_hit" && t < .18f) break;
                if (!TryAct(wish) && !pad.block && blockT > .18f && (Kind == "block" || t >= cur.Free)) Free();
                break;
            case Act.Charge:
                Face(wish, 300 * dt); charge += dt * Arms.Pace; if (Kind == "heavy_charge" && t >= cur.length) Do("heavy_hold", .05f, Arms.Pace);
                if (want == Want.Roll) { want = Want.None; if (Spend(Traits.RollCost)) { Roll(wish); break; } }
                if (charge > .38f && !pad.heavyHeld || charge > 1.5f) { stepFrom = Flat(foe.Pos - Pos).magnitude; Eye(); Do("heavy", .04f, Arms.Pace); Stats.Swung(Arms.Tag("heavy")); act = Act.Attack; landed = false; struck.Clear(); combo = 0; Sound.At("whoosh_heavy", Pos, .8f, Arms.Now.pitch, .22f / Arms.Pace); Heave(.42f); }
                break;
            case Act.Attack:
                if (t < (cur.active.Length > 0 ? cur.active[0] : 0) - .02f) Aim(wish, dt);
                // Several blows in one movement: each may land on the same robot again
                if (cur.hits.Length > 0) for (int i = 0; i < cur.hits.Length; i++) if (Crossed(cur.hits[i])) { struck.Clear(); landed = false; Sound.At("whoosh", Pos, .45f, 1.15f + .04f * i); }
                if (Arms.Now.timed && cur.cancel > 0 && Kind.StartsWith("light") && Crossed(cur.cancel - .06f)) { Sound.At("drum", Pos + Vector3.up, .32f, 1.5f + .12f * Tempo); FX.Glint(Along("weapon", Arms.Now.trail)); }
                if (Arms.Now.quake > 0 && Kind == "heavy" && Crossed(cur.active[1])) Quake();
                // A roll can break off a wind-up, or follow straight after the blow
                if ((t >= cur.cancel || want == Want.Roll && (t < cur.active[0] - .03f || t > cur.active[1] + .02f)) && TryAct(wish)) break;
                if (t >= cur.Free && (wish.sqrMagnitude > .01f || pad.block)) Free(); else if (t >= cur.length) Free();
                break;
            case Act.Roll: if ((t >= cur.Free || counterT > 0 && want == Want.Light && t > .46f) && TryAct(wish)) break; if (t >= cur.Free && wish.sqrMagnitude > .01f || t >= cur.length) Free(); break;
            case Act.Shoot:
                if (t < cur.impact) Turn(Target() - Pos, 900 * dt); if (Crossed(cur.impact)) Fire();
                if (t >= cur.cancel && TryAct(wish)) break; if (t >= cur.Free && (wish.sqrMagnitude > .01f || pad.block) || t >= cur.length) Free(); break;
            case Act.Hurt: if (t >= cur.Free && !TryAct(wish)) Free(); break;
            case Act.Heal:
                planar = wish * .7f;
                if (!healed && t >= cur.heal) { healed = true; flasks--; Stats.Healed(health); health = Mathf.Min(maxHealth, health + 55); Sound.At("drink", Pos, .7f); FX.Puff(Pos + Vector3.up * 1.2f, new Color(.72f, .86f, .82f), 10, .9f); }
                if (t >= cur.Free) Free(); break;
            case Act.Unbolt:
                // Settle into place in front of the robot, then heave
                var beside = job ? Vector3.zero : foe.transform.right * foe.Aside; var spot = job ? job.position : foe.Pos + beside + foe.transform.forward * foe.Grip; if (t < .3f) { var d = Flat(spot - Pos); cc.Move(d * Mathf.Min(1, dt * 12)); Turn(job ? job.forward : foe.Pos + beside - Pos, 720 * dt); }
                foreach (var h in cur.heaves) if (Crossed(h)) { Sound.At("ratchet", Pos + transform.forward, .9f, .9f + h * .2f); rig.Shake(.12f); FX.Sparks(Along("weapon", .8f), 5); }
                if (Crossed(cur.pop)) { rig.Shake(.5f); rig.Punch(6); if (job) { var done = Pulled; Pulled = null; done?.Invoke(); } }
                if (t >= cur.Free) { job = null; Free(); } break;
            case Act.Jolt:
                // The coil builds up overhead, then the wrench goes into the ground and lets go of all of it
                if (t < cur.impact) { Arcs.Build(this, t / cur.impact); if (foe.awake && !foe.Ending && Flat(foe.Pos - Pos).magnitude < 5) Turn(foe.Pos - Pos, 320 * dt); }
                if (Crossed(cur.impact))
                {
                    var head = Along("weapon", .84f); head.y = Pos.y; shocked.Clear(); for (int i = Foe.All.Count - 1; i >= 0; i--) { var f = Foe.All[i]; if (!f.Ending && Mathf.Abs(f.Pos.y - Pos.y) < 2 && Flat(f.Pos - Pos).magnitude < Traits.JoltReach + f.Bulk * .5f) shocked.Add(f); }
                    Sound.At("jolt", head, 1, Random.Range(.96f, 1.04f)); Sound.At("zap", head, .6f, .7f); rig.Shake(.75f); rig.Punch(9); Arcs.Blast(this, head, Traits.JoltReach, shocked); Breakable.Burst(Pos + Vector3.up * .5f, Traits.JoltReach, 3.4f, b => b.Stuff != "wood" && b.Stuff != "fruit"); freeze = .06f;
                    foreach (var f in shocked) { f.Shocked(Traits.JoltDamage, Traits.JoltStrain); f.open = Gear.Four(Gear.Polisher); f.freeze = Mathf.Max(f.freeze, .12f); }
                }
                if (t >= cur.Free) Free(); break;
        }
        Move(planar, dt); Steps(dt);
        if (foe.awake && act != Act.Unbolt && Mathf.Abs(foe.Pos.y - Pos.y) < 1.5f)
        {
            // Keep clear of its chest when it leans over, and of the whole body once it has fallen
            var f = foe.transform.forward; var from = Flat(Pos - foe.Pos); float along = Vector3.Dot(from, f); bool down = foe.Ending && foe.t > 1.6f;
            if (down) { var off = from - f * Mathf.Clamp(along, 0, foe.Lying); if (foe.Lying > 0 && off.magnitude < 1.25f) cc.Move((off.sqrMagnitude > .01f ? off.normalized : foe.transform.right) * Mathf.Min(1.25f - off.magnitude, 2.6f * dt)); }
            else if (!foe.Ending && along > 0 && from.magnitude < foe.Bulk) cc.Move(from.normalized * Mathf.Min(foe.Bulk - from.magnitude, 3.2f * dt));
        }
        if (foe.Arena > 0 && foe.awake && !foe.Ending && act != Act.Unbolt) { var o = Flat(Pos - foe.Middle); if (o.magnitude > foe.Arena) cc.Move(o.normalized * Mathf.Max(foe.Arena - o.magnitude, -6 * dt)); }      // the deep edge is out of bounds while it fights
        trail.emitting = act == Act.Attack && cur.active.Length == 2 && t > cur.active[0] - .05f && t < cur.active[1] + .03f; trail2.emitting = trail.emitting && Arms.Now.both && Arms.Now.moves != "" && Kind != "bash"; if (Kind == "bash") trail.emitting = false; trail.tint = trail2.tint = Kind == "counter" ? Answer : Steel; trail.bold = trail2.bold = Kind == "heavy" ? 1.1f : Kind == "light3" || Kind == "counter" ? 1.15f : .9f;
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
        return Mathf.Clamp((stepFrom - foe.Bulk) / cur.move[2], .12f, 1.8f);
    }
    float stepFrom;
    void Free() { act = Act.Move; cur = null; rate = 1; combo = 0; anim.CrossFadeInFixedTime(locked ? "Strafe" : "Move", .14f); wasLocked = locked; }
    bool wasLocked;

    Vector3 Walk(Vector3 wish, float dt)
    {
        cur = null; bool run = pad.sprint && wish.sqrMagnitude > .3f && stamina > 1; bool strafe = locked && !run;
        Sprinting = run; if (run) { stamina -= SprintCost * dt; rest = Mathf.Max(rest, .25f); }
        float top = run ? Traits.Sprint : strafe ? 3.04f : 3.8f; vel = Vector3.MoveTowards(vel, wish * top, (wish == Vector3.zero ? 22 : 17) * dt);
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
            case Want.Use: if (CanUnbolt) { job = null; act = Act.Unbolt; Do("unbolt", .12f); foe.Unbolt(); if (!(foe is Mason)) Charge(10); locked = true; return true; } break;
            case Want.Roll: if (Spend(Traits.RollCost)) { Roll(wish); return true; } break;
            case Want.Light:
                if (CanUnbolt) { want = Want.Use; return TryAct(wish); } stepFrom = Flat(foe.Pos - Pos).magnitude;
                if (counterT > 0 && Spend(LightCost * Arms.Now.cost)) { counterT = 0; combo = 0; act = Act.Attack; landed = false; struck.Clear(); vel = Vector3.zero; Turn(foe.Pos - Pos, 180); Do("counter", .05f, Arms.Pace); Stats.Swung(Arms.Tag("counter")); Sound.At("whoosh_heavy", Pos, .8f, 1.15f * Arms.Now.pitch, .12f / Arms.Pace); Heave(.34f); return true; }
                if (!Spend(LightCost * Arms.Now.cost)) break; Keep(); int next = act == Act.Attack && Kind.StartsWith("light") ? combo % 3 + 1 : 1; combo = next; act = Act.Attack; landed = false; struck.Clear(); vel = Vector3.zero;
                if (wish.sqrMagnitude > .1f && !locked) Turn(wish, 90); Eye(); Do("light" + next, next == 1 ? .07f : .05f, Arms.Pace); Stats.Swung(Arms.Tag("light" + next)); Sound.At(next == 3 || Arms.Now.quake > 0 ? "whoosh_heavy" : "whoosh", Pos, .55f, (.95f + next * .05f) * Arms.Now.pitch, (next == 3 ? .42f : .30f) / Arms.Pace); if (next == 3) Heave(.26f); return true;
            case Want.Heavy: if (!Spend(HeavyCost * Arms.Now.cost)) break; Keep(); act = Act.Charge; charge = 0; vel = Vector3.zero; Do("heavy_charge", .08f, Arms.Pace); return true;
            case Want.Off:
                if (Offs.Shield)
                {
                    if (!Spend(Offs.BashCost)) break; act = Act.Attack; combo = 0; landed = false; struck.Clear(); vel = Vector3.zero; stoop = 0; prey = null; stepFrom = Flat(foe.Pos - Pos).magnitude; if (wish.sqrMagnitude > .1f && !locked) Turn(wish, 90); Do("bash", .05f); Stats.Swung("trowel"); Sound.At("whoosh_heavy", Pos, .6f, .9f, .05f); return true;
                }
                if (Offs.Gun)
                {
                    if (load < .99f) { if (Dry <= 0) { Dry = .4f; Sound.At("clank", Pos, .3f, 1.8f); } break; }
                    act = Act.Shoot; combo = 0; vel = Vector3.zero; Do("shoot", .06f); Stats.Swung("riveter"); return true;
                }
                break;
            case Want.Jolt: if (!Traits.Jolt) break; if (coil < 100) { if (Dud <= 0) { Dud = .4f; Sound.At("clank", Pos, .3f, .6f); } break; } coil = 0; Jolted?.Invoke(); act = Act.Jolt; vel = Vector3.zero; Do("jolt", .07f); Sound.At("jolt_up", Pos + Vector3.up, .8f); return true;
            case Want.Heal: if (flasks > 0 && health < maxHealth) { act = Act.Heal; healed = false; vel = Vector3.zero; Do("heal", .1f); return true; } break;
        }
        return false;
    }

    /// Swings in time in a row. The mace asks for the next one just as the last is done, pressed once: hammering on the button is never in time.
    public int Tempo { get; private set; } int taps, note; float tapT;
    void Keep()
    {
        bool kept = Arms.Now.timed && act == Act.Attack && Kind.StartsWith("light") && taps == 1 && tapT > cur.cancel - Arms.Early && tapT < cur.cancel + Arms.Late; taps = 0; if (!kept) { Tempo = 0; return; }
        Tempo = Mathf.Min(Arms.Row, Tempo + 1); Sound.Beat("march" + Tempo + "_" + (note++ & 7), .6f); Stats.Swung("in time");
    }

    void Roll(Vector3 wish)
    {
        rolls++; act = Act.Roll; vel = Vector3.zero;
        if (wish.sqrMagnitude <= .04f) wish = rollWish; if (wish.sqrMagnitude > .04f) { Turn(wish, 360); Do("roll", .04f); } else Do("backstep", .04f);
        // The same three efforts in turn, so the fights of the test bot stay as they were
        bool tumbles = Kind == "roll"; Sound.At("tumble", Pos, tumbles ? .75f : .35f, .94f + .04f * (rolls * 2 % 4), tumbles ? .05f : 0); Sound.At("grunt_" + Voice + rolls % 3, Pos + Vector3.up * 1.3f, tumbles ? .55f : .35f, .97f + .02f * (rolls * 3 % 4)); FX.Puff(Pos, FX.Dust, 6, .8f);
    }

    void StartBlock() { act = Act.Block; blockT = guardRest > 0 ? .2f : 0; vel = Vector3.zero; Do("block", .06f); Sound.At("guard", Pos, .25f); }

    void Steps(float dt)
    {
        float s = act == Act.Move ? new Vector2(cc.velocity.x, cc.velocity.z).magnitude : 0; if (s < .4f) { stepPhase = .3f; return; }
        stepPhase += dt * Mathf.Lerp(1.9f, 3.7f, s / 6); if (stepPhase >= 1) { stepPhase -= 1; bool wet = Wet; Sound.At(wet ? "splash" : "step", Pos, .16f + s * .03f, Random.Range(.92f, 1.08f)); if (wet) FX.Puff(Pos + Vector3.up * .25f, FX.Foam, 5, .6f); }
    }

    SkinnedMeshRenderer flask;
    /// Runs after animation, when the wrench is where the player sees it.
    void LateUpdate()
    {
        if (freeze <= 0) lean = Mathf.Lerp(lean, act == Act.Attack && t < cur.Free ? stoop : 0, 1 - Mathf.Exp(-Time.deltaTime * (act == Act.Attack ? 22 : 9))); Bend();
        if (flask) flask.enabled = act == Act.Heal && cur != null && t > .20f && t < 1.16f;
        Left(); Wield(act == Act.Unbolt || act == Act.Jolt && Arms.Now.both && Arms.Now.moves != "" ? 0 : Arms.Held); var arm = Arms.Now; bool bash = Kind == "bash", twin = arm.both && arm.moves != "";
        Vector3 a = Along("weapon", arm.root), b = Along("weapon", arm.tip);
        // Which hand strikes now: sticks take turns, and come down together at the end of a row
        int blow = 0, blows = 1; bool right = !bash, left = bash; if (act == Act.Attack) { blows = cur.hits.Length + 1; foreach (float x in cur.hits) if (t >= x) blow++; if (twin && !bash) { bool end = blow == blows - 1 && Kind != "light1" && Kind != "light2"; left = end || (blow % 2 == 1) != cur.left; right = end || !left; } }
        Vector3 la = Along("offhand", bash ? Offs.Now.root : arm.root), lb = Along("offhand", bash ? Offs.Now.tip : arm.tip); bool hot = act == Act.Attack && freeze <= 0 && cur.Hot(t);
        if (hot && right) Cut(a, b, lastA, lastB, arm, blow, blows); if (hot && left) Cut(la, lb, lastC, lastD, arm, blow, blows);
        if (hot) { bool broke = right && Breakable.Sweep(lastA, lastB, a, b, Mathf.Max(.16f, arm.thick - .05f), Pos, Kind == "heavy" ? 3.4f : 2.4f) > 0; broke |= left && Breakable.Sweep(lastC, lastD, la, lb, bash ? .24f : Mathf.Max(.16f, arm.thick - .05f), Pos, Kind == "heavy" || bash ? 3.4f : 2.4f) > 0; if (broke) rig.Shake(.07f); if (!bash) Ring(right ? b : lb, right ? lastB : lastD); }
        if (act == Act.Roll && t < .5f) Breakable.Sweep(Pos + Vector3.up * .15f, Pos + Vector3.up * .7f, Pos + transform.forward * .3f + Vector3.up * .15f, Pos + transform.forward * .3f + Vector3.up * .7f, .30f, Pos - transform.forward, 2.2f); if (act != Act.Attack) rang = false;
        lastA = a; lastB = b; lastC = la; lastD = lb;
    }
    Vector3 lastC, lastD;

    /// One blow of one hand, from where it was a frame ago to where it is now.
    void Cut(Vector3 a, Vector3 b, Vector3 lastA, Vector3 lastB, Arm arm, int blow, int blows)
    {
            bool bash = Kind == "bash", last = blow == blows - 1; float thick = bash ? Offs.Now.thick : arm.thick;
            // A row of blows shares what one swing does. In a heavy one the last counts double
            float part = blows == 1 ? 1 : Kind == "heavy" ? (last ? 2f : 1f) / (blows + 1) : 1f / blows;
            for (int n = Foe.All.Count - 1; n >= 0; n--)
            for (int i = 0; i <= 8; i++)
            {
                // Each swing can land once on every robot in its way
                var foe = Foe.All[n]; if (struck.Contains(foe) || (foe.Pos - Pos).sqrMagnitude > 49) break; float k = i / 8f; if (!foe.Touch(Vector3.Lerp(lastA, a, k), Vector3.Lerp(lastB, b, k), thick, out var at, out var what)) continue;
                struck.Add(foe); bool first = !landed; landed = true; bool heavy = Kind == "heavy", counter = Kind == "counter", hard = (heavy || counter) && last || bash; float full = heavy ? Mathf.InverseLerp(.38f, 1.1f, charge) : 0;
                if (first) { Charge((heavy ? 18 : counter ? 25 : Kind == "light3" ? 13 : 9) * part); if (!bash) Load((heavy || counter ? Offs.Big : Offs.Small) * part); } if (heavy) heaviesLanded++; else if (counter) counters++; else lightsLanded++;
                float dmg = heavy ? Mathf.Lerp(24, 38, full) : counter ? 28 : Kind == "light3" ? 15 : 10; dmg *= Traits.Damage * arm.damage * (1 + Arms.InTime * Tempo); float strain = heavy ? Mathf.Lerp(20, 32, full) : counter ? 26 : Kind == "light3" ? 11 : 7; strain *= Traits.Strain * arm.strain * (1 + Arms.InTimeStrain * Tempo);
                if (Offs.InHand) { dmg *= Offs.OneHand; strain *= Offs.OneHand; } dmg *= part; strain *= part; if (bash) { dmg = Offs.BashHarm * Traits.Damage; strain = Offs.BashStrain * Traits.Strain; }
                if (foe.open) { foe.open = false; dmg *= Gear.Open; FX.Arc(at, 14); } float was = foe.health; foe.Struck(dmg, strain, at, hard, what); Stats.Landed(bash ? "trowel" : Arms.Tag(Kind), was - foe.health); float stop = heavy ? Mathf.Lerp(.13f, .18f, full) : counter ? .14f : Kind == "light3" ? .11f : .08f; stop = bash ? .11f : stop * arm.stop * (last ? 1 : .6f); if (bash) Sound.At("bash", at, .85f, Random.Range(.95f, 1.05f)); else if (arm.both && arm.moves != "") Sound.At("stick", at, last ? .75f : .5f, .95f + .05f * blow); if (arm.quake > 0 && !bash) Sound.At("knock_stone", at, .7f, .7f); freeze = stop; foe.freeze = Mathf.Max(foe.freeze, stop * .7f); rig.Shake(hard ? .36f : .17f); rig.Punch(hard ? 4 : 1.2f);
                // The blow goes through both bodies, the camera and the air
                var way = b - lastB; way = way.sqrMagnitude > 1e-6f ? way.normalized : transform.forward; float bite = (hard ? 1 : Kind == "light3" ? .7f : .45f) * Mathf.Lerp(.6f, 1, part); foe.Rock(way, bite, at); jar.Kick(-way, 5 * bite); rig.Nudge(way * bite); FX.Bite(at, way, bite);
            }
    }

    /// A heavy weapon's heavy swing ends in the ground: whoever stands close and wasn't hit by it is shaken.
    void Quake()
    {
        var arm = Arms.Now; var at = Along("weapon", arm.tip - arm.thick * .5f); if (at.y > Pos.y + .9f) return; at.y = Pos.y + .05f; float full = Mathf.InverseLerp(.38f, 1.1f, charge);
        Sound.At("slam", at, .75f, 1.15f); rig.Shake(.5f); rig.Punch(4); FX.Puff(at, FX.Dust, 24, 2.6f); FX.Chips(at, 9); Breakable.Burst(at + Vector3.up * .3f, arm.quake * .7f, 3.4f);
        for (int i = Foe.All.Count - 1; i >= 0; i--) { var f = Foe.All[i]; if (f.Ending || struck.Contains(f) || Mathf.Abs(f.Pos.y - Pos.y) > 1.2f || Flat(f.Pos - at).magnitude > arm.quake + f.Bulk * .4f) continue; struck.Add(f); f.Struck(Mathf.Lerp(8, 13, full) * Traits.Damage, Mathf.Lerp(14, 24, full) * Traits.Strain, f.Pos + Vector3.up * .4f, true, "plate"); }
    }

    float stoop, lean; Breakable prey; bool Hunted { get { foreach (var f in Foe.All) if (f.awake && !f.Ending && Flat(f.Pos - Pos).sqrMagnitude < 49) return true; return false; } }
    /// With nobody around to fight, a swing goes for the nearest small thing in front: the hero turns to it and bends down as far as it needs.
    void Eye()
    {
        stoop = 0; prey = null; if (Hunted) return; Breakable best = null; float near = 1e9f; foreach (var b in Breakable.All)
        {
            if (b.Broken || !b.isActiveAndEnabled || b.Foot.y > Pos.y + 1.7f || b.Foot.y < Pos.y - .6f) continue; var d = Flat(b.Foot - Pos); float m = d.magnitude; if (m > 2.1f) continue; float a = Vector3.Angle(transform.forward, d); if (a > 65 && m > .5f) continue; float k = m + a * .012f; if (k < near) { near = k; best = b; }
        }
        if (!best) return; prey = best; var to = Flat(best.Foot - Pos); if (to.magnitude > .3f) Turn(to, 65); float high = best.Foot.y + best.Tall * .5f - Pos.y; stoop = Mathf.Clamp(Mathf.Asin(Mathf.Clamp((SwingHeight - high) / 1.3f, -.3f, .78f)) * Mathf.Rad2Deg, -12, 50);
    }
    const float SwingHeight = 1.15f;
    void Bend() { if (Mathf.Abs(lean) < .5f) return; var x = transform.right; Bone("spine").Rotate(x, lean * .55f, Space.World); Bone("chest").Rotate(x, lean * .45f, Space.World); Bone("head").Rotate(x, -lean * .35f, Space.World); }

    bool rang; string rung; public int knocks; public string knocked = "";
    /// The wrench meets something solid: sparks and a ring, and with nobody around to fight it bounces back.
    void Ring(Vector3 tip, Vector3 lastB)
    {
        if (rung != Kind) { rung = Kind; rang = false; } if (prevT < cur.active[0]) rang = false; if (rang) return; var chest = Pos + Vector3.up * 1.15f;
        // What the swing was meant for breaks, even if a wall or a shelf behind it would have caught the wrench first
        if (prey && !prey.Broken && Open(chest, prey.Foot + Vector3.up * prey.Tall * .5f)) { if (t > (cur.active[0] + cur.active[1]) * .5f) { prey.Break(Pos, Kind == "heavy" ? 3.4f : 2.4f); rig.Shake(.07f); } return; }
        if (!Solid(chest, tip, out var hit) && !Solid(lastB, tip, out hit)) return; rang = true; knocks++; knocked = hit.collider.name;
        bool fight = landed || Hunted || prey; Breakable.Burst(hit.point, .42f, 1.6f); string n = hit.collider.name; bool heavy = Kind == "heavy"; var was = Random.state;
        // The Mason's rammer goes through the stacks of stone it was made for
        if (n == "Stack edge" && Arms.Now.key == "rammer") { var stack = Stack.Near(hit.collider.transform.position, .5f); if (stack) { stack.Break(transform.forward); rig.Shake(.35f); return; } }
        // A bell rings, whoever strikes it: the small one high and short
        if (n.Contains("bell")) { bool small = n.Contains("smallbell"); Sound.At("bell_hit", hit.point, heavy ? 1 : .8f, small ? 1.9f : .8f); Sound.At("bell_toll", hit.point, heavy ? .8f : .55f, small ? 2.6f : 1.25f); }
        if (n.Contains("wood")) { Sound.At("knock_wood", hit.point, heavy ? 1 : .8f, Random.Range(.92f, 1.08f)); FX.Bits(hit.point, new Color(.42f, .33f, .23f), heavy ? 9 : 5, 2, .035f); } else if (n.Contains("metal")) { Sound.At("knock_metal", hit.point, heavy ? 1 : .8f, Random.Range(.92f, 1.08f)); FX.Sparks(hit.point, heavy ? 20 : 12); } else { Sound.At("knock_stone", hit.point, heavy ? 1 : .8f, Random.Range(.92f, 1.08f)); FX.Sparks(hit.point, heavy ? 12 : 7); FX.Chips(hit.point, heavy ? 8 : 4); FX.Puff(hit.point, FX.Dust, 3, .5f); }
        if (!fight)
        {
            // Back to the moment before it touched, so neither wrench nor arm stands inside the thing
            anim.Play(cur.name, 0, Mathf.Max(0, prevT - .02f) / cur.length); anim.Update(0); Bend();
            freeze = heavy ? .09f : .06f; rig.Shake(heavy ? .25f : .12f); act = Act.Hurt; Do("block_hit", .05f);
        } Random.state = was;
    }
    /// Nothing but what it stands on or in lies between the hero and a small thing.
    bool Open(Vector3 chest, Vector3 at) => Flat(at - Pos).magnitude < 2.2f && (!Physics.Linecast(chest, at, out var h, 1 << 6, QueryTriggerInteraction.Ignore) || Flat(at - h.point).magnitude < .55f);
    /// Floors don't count: a swing may brush over the ground.
    bool Solid(Vector3 a, Vector3 b, out RaycastHit hit) => Physics.Linecast(a, b, out hit, 1 << 6, QueryTriggerInteraction.Ignore) && !(hit.normal.y > .7f && hit.point.y < Pos.y + .3f);

    public enum Result { Missed, Dodged, Blocked, Parried, Broken, Hit }

    /// A blow reaches the hero. Returns what came of it.
    public Result TakeHit(float dmg, Vector3 from, float weight, bool blockable, bool knock)
    {
        if (act == Act.Dead) return Result.Missed; if (Safe) { if (act == Act.Roll) { if (counterT <= 0 && Gear.Four(Gear.Courier)) stamina = Mathf.Min(Traits.Stamina, stamina + Traits.RollCost); Ready(.95f); } return Result.Dodged; } dmg *= Gear.Take;
        // Nothing stops the jolt once the wrench is up, but standing there costs half of every blow
        if (act == Act.Jolt && t < cur.impact + .08f) { hitsTaken++; health -= dmg * .5f; Blink(new Color(.24f, .03f, .025f)); rig.Shake(.25f); Sound.At("hurt", Pos, .6f); if (health <= 0) Die(); return Result.Hit; }
        // In the Mason's whole armor a small robot's blow hurts, but doesn't stop a heavy swing
        if (Gear.Four(Gear.Mason) && !Mason && !(foe is Marshal) && (act == Act.Charge || act == Act.Attack && Kind == "heavy") && health > dmg) { hitsTaken++; health -= dmg; Blink(new Color(.24f, .03f, .025f)); rig.Shake(.3f); Sound.At("hurt", Pos, .6f); Sound.At("knock_stone", Pos + Vector3.up, .6f); FX.Chips(Pos + Vector3.up * 1.2f, 5); return Result.Hit; }
        var dir = Flat(from - Pos).normalized; bool front = Vector3.Dot(transform.forward, dir) > (Offs.Shield ? -.15f : .1f);
        if (act == Act.Block && front && blockable)
        {
            if (blockT < (Offs.Shield ? Offs.Window : .20f) && Kind == "block")
            {
                parries++; Ready(1.2f); stamina = Mathf.Min(Traits.Stamina, stamina + (Gear.Four(Gear.Drummer) ? Gear.Parry : 12)); Charge(12); Do("parry", .03f); act = Act.Hurt; freeze = .12f; Blink(new Color(.16f, .19f, .18f)); rig.Shake(.25f); rig.Punch(5); rig.Nudge(-dir * .6f); jar.Kick(-dir, 4); FX.Bite(Offs.Shield ? Along("offhand", 0) : Along("weapon", .5f), Vector3.up, .8f);
                Sound.At("parry", Pos, 1); FX.Sparks(Offs.Shield ? Along("offhand", 0) : Along("weapon", .5f), 22); return Result.Parried;
            }
            stamina -= weight * Traits.Guard * (Offs.Shield ? Offs.Guard : 1); rest = .8f; health -= Offs.Shield ? 0 : dmg * .12f; FX.Sparks(Offs.Shield ? Along("offhand", 0) : Along("weapon", .3f), 8); Sound.At(Offs.Shield ? "bash" : "clank", Pos, .9f, Random.Range(.9f, 1.05f)); rig.Shake(.22f); rig.Nudge(-dir * .5f); jar.Kick(-dir, 8); freeze = .07f;
            if (health <= 0) { stamina = Mathf.Max(0, stamina); Die(); return Result.Broken; }
            if (stamina > 0) { Do("block_hit", .03f); return Result.Blocked; }
            stamina = 0; rest = 1.3f; act = Act.Hurt; Do("guard_break", .04f); Sound.At("break", Pos, .9f); return Result.Broken;
        }
        hitsTaken++; health -= dmg; Blink(new Color(.24f, .03f, .025f)); rig.Shake(knock ? .7f : .4f); freeze = .09f; Sound.At("hurt", Pos, .9f, Random.Range(.95f, 1.05f)); FX.Puff(Pos + Vector3.up, FX.Dust, 8, 1.2f); vel = Vector3.zero;
        if (health <= 0) { Die(); return Result.Hit; }
        transform.rotation = Quaternion.LookRotation(dir); act = Act.Hurt; Do(knock ? "knockdown" : "hit", .04f); rig.Nudge(-dir * (knock ? 1 : .7f)); if (!knock) jar.Kick(-dir, 11, Random.Range(-6f, 6f)); return Result.Hit;
    }

    readonly HashSet<Foe> struck = new HashSet<Foe>(); readonly List<Foe> shocked = new List<Foe>(); Transform job; System.Action Pulled; public bool Wet;
    /// Puts the wrench on a bolt that isn't on a robot. Stand is where the hero plants their feet.
    public bool Pull(Transform stand, System.Action done) { if (Dead || act != Act.Move && act != Act.Block) return false; job = stand; Pulled = done; locked = false; act = Act.Unbolt; vel = Vector3.zero; Do("unbolt", .12f); return true; }
    public bool Free2 => act == Act.Move;
    /// Should there ever be a hole in the floor: back to where the hero last stood, instead of falling for ever.
    Vector3 stood; bool has; void Net() { if (cc.isGrounded && act == Act.Move) { stood = Pos; has = true; } else if (has && Pos.y < stood.y - 18) { Place(stood + Vector3.up * .05f, transform.eulerAngles.y); rig.Snap(); Free(); } }
    /// Puts the hero down somewhere, standing still.
    /// Something below the feet moves and takes the hero along.
    public void Carry(Vector3 d) => cc.Move(d);
    public void Place(Vector3 at, float yaw) { cc.enabled = false; transform.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0)); cc.enabled = true; vel = push = Vector3.zero; }
    /// Lying on the floor, then getting up.
    public void GetUp() { act = Act.Hurt; Do("knockdown", 0, .6f, .62f); }
    /// Where a shot goes: at the robot the hero faces or looks at, else wherever the camera points.
    Vector3 Target()
    {
        var eye = view.forward; if (foe && !foe.Ending) { var to = foe.Pos - Pos; if (to.magnitude < 20 && (locked || Vector3.Angle(Flat(eye), Flat(to)) < 24) && Mathf.Abs(to.y) < 6) return foe.Bone("chest").position; }
        return Physics.Raycast(view.position, eye, out var hit, 40, 1 << 6, QueryTriggerInteraction.Ignore) && Vector3.Dot(hit.point - Pos, transform.forward) > 1 ? hit.point : view.position + eye * 40;
    }
    void Fire()
    {
        load = Mathf.Max(0, load - 1); var at = Along("offhand", Offs.Now.tip) + Bone("offhand").forward * .08f; var from = Pos + Vector3.up * 1.2f; if (Physics.Linecast(from, at, out var wall, 1 << 6, QueryTriggerInteraction.Ignore)) at = wall.point - (at - from).normalized * .05f; var way = Target() - at; if (Vector3.Angle(way, transform.forward) > 50) way = transform.forward;
        Rivet.Shoot(this, at, way); Sound.At("rivet", at, .8f, Random.Range(.96f, 1.04f)); FX.Sparks(at, 8); FX.Puff(at, FX.Dust, 5, .9f); rig.Shake(.16f); rig.Punch(2);
    }
    /// Seconds the line on screen still shows that the gun is empty.
    public float Dry { get; private set; }
    /// Seconds the ring on screen still shakes after a jolt on an empty coil.
    public float Dud { get; private set; }
    public System.Action Jolted;
    bool Mason => foe is Mason m && m.awake && !m.Ending;
    /// Against the Mason the coil fills as it always did. Anywhere else it takes about half the hits.
    void Charge(float by) => Coil(by * (Mason ? 1 : 1.9f));
    void Coil(float by) { bool was = coil >= 100; coil = Mathf.Min(100, coil + by); if (!was && coil >= 100 && Traits.Jolt) { Sound.At("zap", Pos, .35f, 1.9f); Sound.At("glint", Pos, .5f, .8f); FX.Glint(Along("weapon", .8f)); } }
    public void Rest() { maxHealth = Traits.Health; health = maxHealth; stamina = Traits.Stamina; flasks = 3; load = Offs.Full; }

    /// A well-timed roll or block opens a short window for the counter swing.
    void Ready(float time) { if (counterT <= 0) { Sound.At("glint", Pos, .7f); FX.Glint(Along("weapon", .8f)); } counterT = time * Traits.Window; }
    void Die() { health = 0; act = Act.Dead; locked = false; Do("death", .08f); }
}
