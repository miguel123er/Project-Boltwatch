using UnityEngine;

/// Everything City Hall's smaller robots have in common: a round to do, noticing the hero, taking turns, buckling, being pulled and coming back. What they do in a fight is their own.
public abstract class Small : Foe
{
    protected enum Mind { Work, Notice, Stalk, Attack, Flinch, Stagger, Kneel, Back, Dying, Dead }
    protected Mind mind; protected float wait, circle = 1, strainRest, glow = 1, glowTo = 1; protected bool struck; bool off; float kneelT, round, far; Vector2 glide; Vector3 home, post; float homeYaw; Material eyes; protected AudioSource motor;
    /// Only one of them attacks at a time. The others wait their turn. To the beat of a drummer it is two.
    static readonly System.Collections.Generic.List<Small> turns = new System.Collections.Generic.List<Small>(); static float turnRest; static int rested; static int Slots { get { foreach (var f in All) if (f is Drummer d && d.Playing && Flat(d.Pos - d.hero.Pos).sqrMagnitude < 256) return 2; return 1; } }
    /// How far it may go from its post, for those who hold one. 0: anywhere.
    public float hold;
    /// Told to stand by: it goes on with its work and takes no notice until it is hit or released. The Grand Marshal's band, and the square while the Marshal fights.
    public bool waits;
    /// Its conductor is down.
    public void Quit() { if (!Ending) Fall("fall"); }

    public abstract string Called { get; }
    protected abstract (string bone, float a, float b, float r)[] Body { get; }
    /// How far it sees, how wide in front, and how close it notices anything.
    protected virtual (float far, float wide, float close) Sight => (7.5f, 75, 2.6f);
    protected virtual float Steps => 1.5f;             // how much higher or lower the hero may stand
    protected virtual float Soft => 3.1f;              // how fast it buckles

    public override bool Loose => mind == Mind.Kneel || mind == Mind.Stagger && t > .45f;
    public override bool Ending => mind == Mind.Dying || mind == Mind.Dead;
    public override bool Gone => mind == Mind.Dead;
    public override bool Attacking => mind == Mind.Attack;
    public override float Bulk => .95f; public override float Grip => 1.55f; public override float Aside => .14f; public override float Lying => 0; public override bool FeetFree => true;
    public bool Pulled { get; private set; }

    protected override void Awake()
    {
        base.Awake(); home = post = Pos; homeYaw = transform.eulerAngles.y; round = Random.value * 6;
        foreach (var r in anim.GetComponentsInChildren<Renderer>()) { var ms = r.sharedMaterials; bool mine = false; for (int i = 0; i < ms.Length; i++) if (ms[i] && ms[i].name == "eye") { ms[i] = eyes = new Material(ms[i]); mine = true; } if (mine) r.sharedMaterials = ms; }
        anim.Play("work"); cur = clips["work"]; t = Random.value * cur.length; prevT = t;
    }

    /// Back at its post, as good as new.
    public virtual void Return()
    {
        cc.enabled = false; transform.SetPositionAndRotation(home, Quaternion.Euler(0, homeYaw, 0)); cc.enabled = true; health = maxHealth; strain = 0; awake = false; Pulled = false; mind = Mind.Work; glow = glowTo = 1; freeze = 0; push = Vector3.zero; turns.Remove(this); off = false; post = home; Do("work", 0); gameObject.SetActive(true);
    }

    protected abstract Vector3 Prowl(Vector3 to, float dist, float ang, bool level, float dt);
    protected abstract void Fight(Vector3 to, float dist, float dt);
    /// Motors, brushes and whatever else runs on its own, frozen or not.
    protected virtual void Hum(float dt) { }

    public override void Tick(float dt)
    {
        if (rested != Time.frameCount) { rested = Time.frameCount; turnRest -= dt; }
        glow = Mathf.MoveTowards(glow, glowTo, dt * (glowTo > glow ? 9 : 4)); if (eyes) eyes.SetColor("_Emission", new Color(.005f, 1, .045f) * (mind == Mind.Dead ? 0 : glow * 1.25f)); Hum(dt);
        dt = Step(dt); if (dt <= 0) return; strainRest -= dt; if (strainRest <= 0 && !Loose) strain = Mathf.Max(0, strain - 12 * dt);
        var to = Flat(hero.Pos - Pos); float dist = to.magnitude, ang = Vector3.SignedAngle(transform.forward, to, Vector3.up); bool level = Mathf.Abs(hero.Pos.y - Pos.y) < Steps; Vector3 planar = Vector3.zero;

        switch (mind)
        {
            case Mind.Work:
                if (t >= cur.length) { t -= cur.length; prevT = t - .001f; }
                // Its rounds: a slow loop over the same few stones
                round += dt * .32f; var spot = post + new Vector3(Mathf.Sin(round) * 1.1f, 0, Mathf.Sin(round * 2) * .6f); var way = Flat(spot - Pos); if (way.magnitude > .05f) { Turn(way, 60 * dt); planar = Vector3.ClampMagnitude(way, 1) * .7f; }
                if (!waits && !hero.Dead && level && !Haven && Sees(dist, ang)) Wake(); break;
            case Mind.Notice: Turn(to, 260 * dt); if (Crossed(.20f)) { Alarm(); glowTo = 2.4f; } if (t >= cur.Free) Stalk(.2f + Random.value * .5f); break;
            case Mind.Stalk: planar = Lost(dist, level, dt, out bool back) ? Home(dt) : back ? Vector3.zero : Prowl(to, dist, ang, level, dt); break;
            case Mind.Attack: if (cur.Hot(t)) Breakable.Burst(Pos + transform.forward * .9f + Vector3.up * .7f, .75f, 2.8f); Fight(to, dist, dt); break;
            case Mind.Flinch: if (t >= cur.Free) Stalk(.25f); break;
            case Mind.Stagger: if (Crossed(.42f)) { Sound.At("kneel", Pos, .7f, 1.4f); FX.Puff(Pos, FX.Dust, 10, 1.4f); } if (t >= cur.length) { mind = Mind.Kneel; Do("kneel", .12f); } break;
            case Mind.Kneel: if (t >= cur.length) { t -= cur.length; prevT = t - .001f; } kneelT -= dt; if (kneelT <= 0) { strain = 0; mind = Mind.Back; Do("recover", .1f); Sound.At("servo", Pos, .5f, 1.6f); } break;
            case Mind.Back: if (t >= cur.Free) Stalk(.2f); break;
            case Mind.Dying:
                if (Crossed(cur.pop)) { Sound.At("pop", Pos, .9f, 1.15f); FX.Burst(Bone("chest").position + transform.forward * .35f + Vector3.up * .3f); rig.Shake(.3f); glowTo = 0; }
                if (Crossed(cur.impact)) { Sound.At("slam", Pos, .5f, 1.5f); Sound.At("powerdown", Pos, .5f, 1.7f); FX.Puff(Pos, FX.Dust, 18, 1.8f); glowTo = 0; }
                if (t >= cur.length) { mind = Mind.Dead; cc.enabled = false; } break;
        }
        if (hold > 0 && !off && mind != Mind.Work) { if (Mathf.Abs(Pos.y - post.y) > .5f) { off = true; post = Pos; } else if (Flat(Pos + planar * .15f - post).magnitude > hold) planar = Flat(post - Pos) * .8f; }
        if (cc.enabled) Move(planar, dt); Done(dt);
    }
    protected virtual void Done(float dt) { }
    /// What it lets everybody hear when it has seen the hero.
    protected virtual void Alarm() => Sound.At("horn", Pos, .35f, 2.1f);
    /// Another post, for tests.
    public void Shift(Vector3 at, float yaw) { cc.enabled = false; transform.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0)); cc.enabled = true; post = at; }
    /// Robots that are after somebody don't walk around a crate.
    void OnControllerColliderHit(ControllerColliderHit hit) { if (awake && !Ending && hit.normal.y < .5f && hit.collider.TryGetComponent<Breakable>(out var thing)) thing.Break(Pos + Vector3.up * .5f, 2.4f); }

    /// The rooms with a punch clock are quiet: nobody at work takes notice of who is in there.
    public static bool Haven;
    bool Sees(float dist, float ang)
    {
        var s = Sight; if (dist > s.far || dist > s.close && Mathf.Abs(ang) > s.wide && !(hero.Sprinting && dist < 5)) return false; return !Physics.Linecast(Pos + Vector3.up * 1.3f, hero.Pos + Vector3.up * 1.3f, 1 << 6);
    }
    public void Wake(bool call = true)
    {
        if (mind != Mind.Work || waits) return; awake = true; mind = Mind.Notice; Do("notice", .15f); Happened?.Invoke("seen"); if (call) Call();
    }
    void Call() { foreach (var f in All) if (f is Small p && p != this && Vector3.Distance(p.Pos, Pos) < 4.5f) p.Wake(false); }
    protected void Stalk(float w) { Release(); mind = Mind.Stalk; glowTo = 1; wait = w; cur = null; rate = 1; circle = Random.value < .5f ? -1 : 1; anim.CrossFadeInFixedTime("Walk", .18f); }
    protected void Release() { if (turns.Remove(this)) turnRest = .25f; }

    /// Out of reach for two seconds: back to its rounds.
    bool Lost(float dist, bool level, float dt, out bool there)
    {
        there = false; far = dist > Mathf.Max(13, Sight.far + 3) || !level || hero.Dead ? far + dt : 0; if (far <= 2) return false; if (Flat(post - Pos).magnitude >= .6f) return true; far = 0; awake = false; mind = Mind.Work; Do("work", .4f); there = true; return false;
    }
    Vector3 Home(float dt) { var back = Flat(post - Pos); Turn(back, 200 * dt); return Lean(back.normalized * 1.8f, dt); }
    /// Room for the others, and a change of side at a wall.
    protected Vector3 Apart(Vector3 v)
    {
        foreach (var f in All) if (f != this && !f.Gone && f is Small) { var gap = Flat(Pos - f.Pos); if (gap.magnitude < 1.7f) v += gap.normalized * 1.6f * (1.7f - gap.magnitude); }
        if (Physics.Raycast(Pos + Vector3.up * .6f, v.normalized, .9f, 1 << 6)) circle = -circle; return v;
    }
    /// Somebody else has the hero busy at close range.
    protected bool Busy { get { foreach (var f in All) if (f != this && f is Small p && !(f is Courier) && p.awake && !p.Ending && !p.Loose && Flat(p.Pos - hero.Pos).sqrMagnitude < 16) return true; return false; } }
    /// Nobody at all is attacking right now.
    protected bool Quiet { get { turns.RemoveAll(x => !x || x.Ending || !x.isActiveAndEnabled); return turns.Count == 0; } }
    protected bool Mine { get { turns.RemoveAll(x => !x || x.Ending || !x.isActiveAndEnabled); return turns.Contains(this) || turns.Count < Slots && turnRest <= 0; } }
    protected Vector3 Lean(Vector3 v, float dt) { var l = transform.InverseTransformDirection(v); glide = Vector2.Lerp(glide, new Vector2(l.x, l.z), 1 - Mathf.Exp(-4.5f * dt)); anim.SetFloat("X", glide.x); anim.SetFloat("Z", glide.y); return transform.TransformDirection(new Vector3(glide.x, 0, glide.y)); }

    protected void Begin(string a, float servo) { if (!turns.Contains(this)) turns.Add(this); mind = Mind.Attack; struck = false; glowTo = 3.2f; Do(a, .12f); push = Vector3.zero; Sound.At("servo", Pos, .55f, servo); }

    protected Hero.Result Deliver(float dmg, float weight, bool blockable, bool knock)
    {
        var r = hero.TakeHit(dmg, Pos, weight, blockable, knock); if (r == Hero.Result.Missed || r == Hero.Result.Dodged) return r; struck = true; freeze = .05f; Sound.At("skid", Pos, .3f, 1.5f); Happened?.Invoke(r.ToString().ToLowerInvariant() + " " + (cur != null ? cur.name : "wave")); if (hero.Dead) Felled();
        if (r == Hero.Result.Parried) { freeze = .12f; strain += 55; strainRest = 3; if (!Check()) Flinch(); } return r;
    }
    public void Felled() => Happened?.Invoke("felled");

    public override bool Touch(Vector3 a, Vector3 b, float r, out Vector3 at, out string what)
    {
        at = default; what = "joint"; if (Ending) return false; float best = 9;
        foreach (var v in Body) { var bn = Bone(v.bone); float d = SegmentDistance(a, b, bn.position + bn.up * v.a, bn.position + bn.up * v.b, out var on) - v.r; if (d < best) { best = d; what = v.bone == "chest" || v.bone == "pelvis" ? "plate" : "joint"; at = on + ((a + b) / 2 - on).normalized * v.r; } }
        return best < r;
    }

    public override void Struck(float dmg, float str, Vector3 at, bool heavy, string what)
    {
        bool sleeping = mind == Mind.Work; awake = true; waits = false; if (sleeping) { dmg *= 1.5f; str *= 2; mind = Mind.Stalk; Happened?.Invoke("seen"); Call(); }
        if (Loose) dmg *= 1.5f; health -= dmg; strain += Loose ? 0 : str * Soft; strainRest = 2.5f; Blink(new Color(.18f, .19f, .18f)); push = Flat(Pos - hero.Pos).normalized * (heavy ? 4.5f : 2.2f);
        Sound.At(what == "plate" ? "hit_plate" : "hit", at, heavy ? .9f : .75f, Random.Range(1.15f, 1.3f)); if (heavy) Sound.At("hit_heavy", at, .7f, 1.2f); FX.Sparks(at, heavy ? 16 : 8); FX.Chips(at, heavy ? 5 : 2);
        if (health <= 0) { Fall("fall"); return; } if (Check() || Loose) return;
        // A light tap doesn't stop an attack that is already coming; a heavy one does
        if (heavy || mind != Mind.Attack || Early) Flinch();
    }
    /// Somebody else's canister. Nobody in its way is spared, asleep or not.
    public void Mailed(Vector3 at, Vector3 way, bool byHero)
    {
        if (Ending) return; if (mind == Mind.Work) Wake(); Happened?.Invoke(byHero ? "canister sent on" : "canister from a friend"); Sound.At("hit_heavy", at, .8f, 1.25f); FX.Sparks(at, 16); FX.Chips(at, 5); rig.Shake(.12f); health -= 20 * (byHero ? Traits.Damage : 1); Blink(new Color(.18f, .19f, .18f)); push = Flat(way).normalized * 3;
        if (health <= 0) { Fall("fall"); return; } if (Loose) return; strain += 45; strainRest = 3; if (!Check()) Flinch();
    }
    /// Early enough in an attack that even a light hit breaks it off.
    protected abstract bool Early { get; }
    public override void Shocked(float dmg, float str) { if (Ending) return; if (mind == Mind.Work) Wake(); FX.Arc(Bone("chest").position + Vector3.up * .3f, 16); health -= dmg; Blink(new Color(.10f, .22f, .20f)); if (health <= 0) { Fall("fall"); return; } if (Loose) return; strain += str * 2.4f; strainRest = 3; if (!Check()) Flinch(); }

    protected void Flinch() { Release(); mind = Mind.Flinch; glowTo = 1; Do("flinch", .04f); }
    protected virtual bool Check()
    {
        if (strain < StrainMax || Loose || Ending) return false; Release(); strain = StrainMax; kneelT = 4.2f; mind = Mind.Stagger; glowTo = .25f; Do("stagger", .06f); Sound.At("stagger", Pos, .6f, 1.5f); Happened?.Invoke("buckled"); return true;
    }
    protected void Fall(string how) { Release(); health = 0; strain = 0; mind = Mind.Dying; Do(how, .08f); Happened?.Invoke(how == "fall" ? "broken" : "pulled"); }
    public override void Unbolt() { Pulled = true; Fall("unbolted"); }
}
