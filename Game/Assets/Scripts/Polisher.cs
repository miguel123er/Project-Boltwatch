using UnityEngine;

/// A City Hall floor polisher. Glides on a brush, swings its disc, and keeps doing its rounds until someone pulls its bolt.
public class Polisher : Foe
{
    enum Mind { Work, Notice, Stalk, Attack, Flinch, Stagger, Kneel, Back, Dying, Dead }
    Mind mind; float wait, kneelT, circle = 1, strainRest, round, spin, glow = 1, glowTo = 1, far; bool struck; Vector2 glide; Vector3 home, lastTip, lastGrip; float homeYaw; Quaternion disc = Quaternion.identity, brush = Quaternion.identity; Material eyes; TrailRenderer trail; AudioSource motor;
    /// Only one of them swings at a time. The others wait their turn.
    static Polisher turn; static float turnRest;

    public override bool Loose => mind == Mind.Kneel || mind == Mind.Stagger && t > .45f;
    public override bool Ending => mind == Mind.Dying || mind == Mind.Dead;
    public override bool Gone => mind == Mind.Dead;
    public override bool Attacking => mind == Mind.Attack;
    public override bool Recovering => mind == Mind.Attack && t > cur.active[1] + .05f || mind == Mind.Flinch || mind == Mind.Back;
    public override bool Unblockable => cur != null && cur.name == "whirl";
    public override float Incoming => mind == Mind.Attack && t < cur.active[1] ? Mathf.Max(0, cur.active[0] - t) : -1;
    public override float Bulk => .95f; public override float Grip => 1.55f; public override float Lying => 0; public override bool FeetFree => true;
    public bool Pulled { get; private set; }

    static readonly (string bone, float a, float b, float r)[] Body = { ("chest", .02f, .55f, .32f), ("head", .0f, .22f, .20f), ("pelvis", -.45f, .05f, .40f), ("upperarm.R", 0, .40f, .14f), ("forearm.R", 0, .44f, .13f), ("upperarm.L", 0, .38f, .14f) };

    protected override void Awake()
    {
        base.Awake(); home = Pos; homeYaw = transform.eulerAngles.y; round = Random.value * 6;
        foreach (var r in anim.GetComponentsInChildren<Renderer>()) { var ms = r.sharedMaterials; bool mine = false; for (int i = 0; i < ms.Length; i++) if (ms[i] && ms[i].name == "eye") { ms[i] = eyes = new Material(ms[i]); mine = true; } if (mine) r.sharedMaterials = ms; }
        anim.Play("work"); cur = clips["work"]; t = Random.value * cur.length; prevT = t;
        var g = new GameObject("trail"); g.transform.SetParent(Bone("weapon"), false); g.transform.position = Along("weapon", .55f); trail = g.AddComponent<TrailRenderer>(); trail.time = .14f; trail.minVertexDistance = .05f; trail.widthCurve = AnimationCurve.Linear(0, .34f, 1, 0); trail.emitting = false; trail.startColor = new Color(.80f, .82f, .74f, .26f); trail.endColor = new Color(.7f, .72f, .66f, 0);
    }
    void Start() { trail.sharedMaterial = FX.Soft; motor = Sound.Hum("brush", transform, .30f); }

    /// Back at its post, as good as new.
    public void Return()
    {
        cc.enabled = false; transform.SetPositionAndRotation(home, Quaternion.Euler(0, homeYaw, 0)); cc.enabled = true; health = maxHealth; strain = 0; awake = false; Pulled = false; mind = Mind.Work; glow = glowTo = 1; freeze = 0; push = Vector3.zero; if (turn == this) turn = null; Do("work", 0); gameObject.SetActive(true);
    }

    public override void Tick(float dt)
    {
        turnRest -= turn == null ? dt * .25f : 0;
        glow = Mathf.MoveTowards(glow, glowTo, dt * (glowTo > glow ? 9 : 4)); if (eyes) eyes.SetColor("_Emission", new Color(.005f, 1, .045f) * (mind == Mind.Dead ? 0 : glow * 1.25f));
        if (motor) { bool off = Ending || Loose; motor.volume = Mathf.MoveTowards(motor.volume, off ? 0 : mind == Mind.Work ? .16f : .30f, dt); motor.pitch = Mathf.MoveTowards(motor.pitch, off ? .2f : mind == Mind.Attack ? (Unblockable ? 1.9f : 1.5f) : mind == Mind.Work ? .85f : 1.1f, dt * 2.4f); }
        dt = Step(dt); if (dt <= 0) return; strainRest -= dt; if (strainRest <= 0 && !Loose) strain = Mathf.Max(0, strain - 12 * dt);
        var to = Flat(hero.Pos - Pos); float dist = to.magnitude, ang = Vector3.SignedAngle(transform.forward, to, Vector3.up); bool level = Mathf.Abs(hero.Pos.y - Pos.y) < 1.5f; Vector3 planar = Vector3.zero; spin += dt * (Ending || Loose ? 0 : mind == Mind.Attack ? 1500 : 620);

        switch (mind)
        {
            case Mind.Work:
                if (t >= cur.length) { t -= cur.length; prevT = t - .001f; }
                // Its rounds: a slow loop over the same few stones
                round += dt * .32f; var spot = home + new Vector3(Mathf.Sin(round) * 1.1f, 0, Mathf.Sin(round * 2) * .6f); var way = Flat(spot - Pos); if (way.magnitude > .05f) { Turn(way, 60 * dt); planar = Vector3.ClampMagnitude(way, 1) * .7f; }
                if (!hero.Dead && level && Sees(dist, ang)) Wake(); break;
            case Mind.Notice: Turn(to, 260 * dt); if (Crossed(.20f)) { Sound.At("horn", Pos, .35f, 2.1f); glowTo = 2.4f; } if (t >= cur.Free) Stalk(.2f + Random.value * .5f); break;
            case Mind.Stalk: planar = Prowl(to, dist, ang, level, dt); break;
            case Mind.Attack: Swing(to, dist, dt); break;
            case Mind.Flinch: if (t >= cur.Free) Stalk(.25f); break;
            case Mind.Stagger: if (Crossed(.42f)) { Sound.At("kneel", Pos, .7f, 1.4f); FX.Puff(Pos, FX.Dust, 10, 1.4f); } if (t >= cur.length) { mind = Mind.Kneel; Do("kneel", .12f); } break;
            case Mind.Kneel: if (t >= cur.length) { t -= cur.length; prevT = t - .001f; } kneelT -= dt; if (kneelT <= 0) { strain = 0; mind = Mind.Back; Do("recover", .1f); Sound.At("servo", Pos, .5f, 1.6f); } break;
            case Mind.Back: if (t >= cur.Free) Stalk(.2f); break;
            case Mind.Dying:
                if (Crossed(cur.pop)) { Sound.At("pop", Pos, .9f, 1.15f); FX.Burst(Bone("chest").position + transform.forward * .35f + Vector3.up * .3f); rig.Shake(.3f); glowTo = 0; }
                if (Crossed(cur.impact)) { Sound.At("slam", Pos, .5f, 1.5f); Sound.At("powerdown", Pos, .5f, 1.7f); FX.Puff(Pos, FX.Dust, 18, 1.8f); glowTo = 0; }
                if (t >= cur.length) { mind = Mind.Dead; cc.enabled = false; } break;
        }
        if (cc.enabled) Move(planar, dt);
        trail.emitting = mind == Mind.Attack && t > cur.active[0] - .05f && t < cur.active[1] + .03f;
    }

    bool Sees(float dist, float ang)
    {
        if (dist > 7.5f || dist > 2.6f && Mathf.Abs(ang) > 75 && !(hero.Sprinting && dist < 5)) return false; return !Physics.Linecast(Pos + Vector3.up * 1.3f, hero.Pos + Vector3.up * 1.3f, 1 << 6);
    }
    public void Wake(bool call = true)
    {
        if (mind != Mind.Work) return; awake = true; mind = Mind.Notice; Do("notice", .15f); Happened?.Invoke("seen");
        if (call) foreach (var f in All) if (f is Polisher p && p != this && Vector3.Distance(p.Pos, Pos) < 4.5f) p.Wake(false);
    }
    void Stalk(float w) { Release(); mind = Mind.Stalk; glowTo = 1; wait = w; cur = null; rate = 1; circle = Random.value < .5f ? -1 : 1; anim.CrossFadeInFixedTime("Walk", .18f); }
    void Release() { if (turn == this) { turn = null; turnRest = .25f; } }

    Vector3 Prowl(Vector3 to, float dist, float ang, bool level, float dt)
    {
        far = dist > 13 || !level || hero.Dead ? far + dt : 0;
        if (far > 2)
        {
            // Lost them: back to its rounds
            var back = Flat(home - Pos); if (back.magnitude < .6f) { far = 0; awake = false; mind = Mind.Work; Do("work", .4f); return Vector3.zero; } Turn(back, 200 * dt); return Lean(back.normalized * 1.8f, dt);
        }
        wait -= dt; Turn(to, 240 * dt); bool mine = turn == this || turn == null && turnRest <= 0;
        // Waits its turn at a distance, comes in when it is next, and slides round the hero either way
        float keep = mine && wait < .3f ? 1.5f : 3.3f; var side = Vector3.Cross(Vector3.up, to.normalized) * circle; var v = dist > keep + .5f ? to.normalized * 2.7f + side * .5f : dist < keep - .6f ? -to.normalized * 2.1f + side * .6f : side * 1.3f;
        foreach (var f in All) if (f != this && !f.Gone && f is Polisher) { var gap = Flat(Pos - f.Pos); if (gap.magnitude < 1.7f) v += gap.normalized * 1.6f * (1.7f - gap.magnitude); }
        if (Physics.Raycast(Pos + Vector3.up * .6f, v.normalized, .9f, 1 << 6)) circle = -circle;
        if (mine && wait <= 0 && Mathf.Abs(ang) < 35)
        {
            if (dist < 2.25f) { turn = this; Begin(Random.value < .58f ? "swipe" : "slap"); }
            else if (dist > 3 && dist < 5.6f && Random.value < .45f * dt) { turn = this; Begin("whirl"); }
        }
        return Lean(v, dt);
    }
    Vector3 Lean(Vector3 v, float dt) { var l = transform.InverseTransformDirection(v); glide = Vector2.Lerp(glide, new Vector2(l.x, l.z), 1 - Mathf.Exp(-4.5f * dt)); anim.SetFloat("X", glide.x); anim.SetFloat("Z", glide.y); return transform.TransformDirection(new Vector3(glide.x, 0, glide.y)); }

    void Begin(string a) { mind = Mind.Attack; struck = false; glowTo = 3.2f; Do(a, .12f); push = Vector3.zero; Sound.At("servo", Pos, .55f, a == "swipe" ? 1.9f : a == "slap" ? 1.5f : 1.2f); if (a == "whirl") Sound.At("horn", Pos, .3f, 2.4f); }
    protected override float MoveScale() => mind != Mind.Attack || cur.name == "whirl" ? 1 : Mathf.Clamp((Flat(hero.Pos - Pos).magnitude - .95f) / 1.0f, .1f, 1.3f);

    void Swing(Vector3 to, float dist, float dt)
    {
        if (t < cur.active[0] - .10f) Turn(to, 210 * dt); else if (cur.name == "whirl" && t < cur.active[1]) Turn(to, 40 * dt); if (Crossed(cur.active[0] - .03f)) { Sound.At(cur.name == "whirl" ? "whoosh_big" : "whoosh_heavy", Pos, .7f, 1.25f); glowTo = 1.2f; }
        if (cur.name == "whirl" && cur.Hot(t) && !struck && dist < 1.25f) Deliver(24, 0, false, true);
        if (Crossed(cur.impact)) { var at = Along("weapon", .55f); at.y = Pos.y + .04f; Sound.At("slam", at, .45f, 1.7f); FX.Puff(at, FX.Dust, 12, 1.6f); FX.Chips(at, 5); rig.Shake(.15f); }
        if (t >= cur.Free) Stalk(.5f + Random.value * .9f);
    }

    void Deliver(float dmg, float weight, bool blockable, bool knock)
    {
        var r = hero.TakeHit(dmg, Pos, weight, blockable, knock); if (r == Hero.Result.Missed || r == Hero.Result.Dodged) return; struck = true; freeze = .05f; Sound.At("skid", Pos, .3f, 1.5f); if (hero.Dead) Happened?.Invoke("felled");
        if (r == Hero.Result.Parried) { freeze = .12f; strain += 55; strainRest = 3; if (!Check()) Flinch(); }
    }

    void LateUpdate()
    {
        if (!hero) return;
        // The brush under it and the disc in its hand turn by themselves
        var w = Bone("weapon"); var b = Bone("foot.L"); disc = Quaternion.AngleAxis(spin, Vector3.up); brush = Quaternion.AngleAxis(-spin * .6f, Vector3.forward); Vector3 grip = Along("weapon", .10f), tip = Along("weapon", .58f); w.rotation *= disc; b.rotation *= brush;
        if (mind == Mind.Attack && !struck && freeze <= 0 && cur.name != "whirl" && cur.Hot(t))
            for (int i = 0; i <= 4 && !struck; i++)
            {
                float k = i / 4f; Vector3 h0 = hero.Pos + Vector3.up * .3f, h1 = hero.Pos + Vector3.up * 1.45f; if (SegmentDistance(Vector3.Lerp(lastGrip, grip, k), Vector3.Lerp(lastTip, tip, k), h0, h1, out _) > .22f + .24f) continue;
                Deliver(cur.name == "slap" ? 30 : 22, cur.name == "slap" ? 38 : 26, true, false);
            }
        lastTip = tip; lastGrip = grip;
    }

    public override bool Touch(Vector3 a, Vector3 b, float r, out Vector3 at, out string what)
    {
        at = default; what = "joint"; if (Ending) return false; float best = 9;
        foreach (var v in Body) { var bn = Bone(v.bone); float d = SegmentDistance(a, b, bn.position + bn.up * v.a, bn.position + bn.up * v.b, out var on) - v.r; if (d < best) { best = d; what = v.bone == "chest" || v.bone == "pelvis" ? "plate" : "joint"; at = on + ((a + b) / 2 - on).normalized * v.r; } }
        return best < r;
    }

    public override void Struck(float dmg, float str, Vector3 at, bool heavy, string what)
    {
        bool sleeping = mind == Mind.Work; awake = true; if (sleeping) { dmg *= 1.5f; str *= 2; mind = Mind.Stalk; Happened?.Invoke("seen"); foreach (var f in All) if (f is Polisher p && p != this && Vector3.Distance(p.Pos, Pos) < 4.5f) p.Wake(false); }
        if (Loose) dmg *= 1.5f; health -= dmg; strain += Loose ? 0 : str * 3.1f; strainRest = 2.5f; Blink(new Color(.18f, .19f, .18f)); push = Flat(Pos - hero.Pos).normalized * (heavy ? 4.5f : 2.2f);
        Sound.At(what == "plate" ? "hit_plate" : "hit", at, heavy ? .9f : .75f, Random.Range(1.15f, 1.3f)); if (heavy) Sound.At("hit_heavy", at, .7f, 1.2f); FX.Sparks(at, heavy ? 16 : 8); FX.Chips(at, heavy ? 5 : 2);
        if (health <= 0) { Fall("fall"); return; } if (Check() || Loose) return;
        // A light tap doesn't stop a swing that is already coming; a heavy one does
        if (heavy || mind != Mind.Attack || t < cur.active[0] - .25f && cur.name != "whirl") Flinch();
    }
    public override void Shocked(float dmg, float str) { if (Ending) return; if (mind == Mind.Work) Wake(); FX.Arc(Bone("chest").position + Vector3.up * .3f, 16); health -= dmg; Blink(new Color(.10f, .22f, .20f)); if (health <= 0) { Fall("fall"); return; } if (Loose) return; strain += str * 2.4f; strainRest = 3; if (!Check()) Flinch(); }

    void Flinch() { Release(); mind = Mind.Flinch; glowTo = 1; Do("flinch", .04f); }
    bool Check()
    {
        if (strain < StrainMax || Loose || Ending) return false; Release(); strain = StrainMax; kneelT = 4.2f; mind = Mind.Stagger; glowTo = .25f; Do("stagger", .06f); Sound.At("stagger", Pos, .6f, 1.5f); Happened?.Invoke("buckled"); return true;
    }
    void Fall(string how) { Release(); health = 0; strain = 0; mind = Mind.Dying; Do(how, .08f); Happened?.Invoke(how == "fall" ? "broken" : "pulled"); }
    public override void Unbolt() { Pulled = true; Fall("unbolted"); }
}
