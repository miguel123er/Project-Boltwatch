using UnityEngine;
using UnityEngine.UI;

/// The Grand Marshal, who led the centennial parade and still conducts it in front of the bandstand.
/// It fights in time. Every attack starts on a beat: the mace goes up on one and lands on two. A run of attacks ends in the finale, which counts one, two, three over its head and lands on four.
/// Block the finale at the last moment and it is thrown out of time and buckles; roll through it and hit back while it is spent, and it buckles nearly as fast. Plain hits always count, so nobody is stuck.
/// Three stages, each ended by a bolt: a slow march, a faster one with its two drummers, and a broken one that now and then loses a beat, with sparks as the warning.
public class Marshal : Small
{
    const float B0 = .70f;                                  // one beat as the movements are written (marshal.py)
    static readonly float[] Beat = { .68f, .56f, .56f };    // seconds to the beat in each stage
    static readonly float[] Floor = { .66f, .33f, 0 };      // each stage ends at this share of its health, and a bolt ends it sooner
    const float Tip = 1.62f, Reach = 13.2f;
    public int stage = 1;
    float clock, beat0, holdT, hugT, down, lean, leanV, sparkT, overT = -1; int lastBeat = -1, left, phrases; bool skip, skipped, spent, forced, last, saved, backRolled; string pending; Vector3 centre, homeAt, leanDir, lastTip, lastGrip; Quaternion homeTurn;
    Renderer gorget, shako, epaulette; Material eyeMat, core; TrailRenderer trail; LineRenderer ring; float wave = -1, waveFar; Vector3 waveAt; readonly System.Collections.Generic.List<Drummer> band = new System.Collections.Generic.List<Drummer>(); System.Random dice = new System.Random();
    GameObject bar; Image hp, lag, st; Image[] pip; Text over; float shown = 1;

    public override string Called => "marshal";
    float Len => Beat[stage - 1]; float Rate => B0 / Len; float Mult => stage == 1 ? 1 : stage == 2 ? 1.1f : 1.2f; float Least => Mathf.Max(1, maxHealth * Floor[stage - 1]);
    float Roll() => (float)dice.NextDouble(); public void Seed(int s) => dice = new System.Random(s);
    public override bool Loose => mind == Mind.Kneel || mind == Mind.Stagger && t > .75f;
    public override bool Recovering => mind == Mind.Attack && cur != null && cur.active.Length == 2 && t > cur.active[1] + .05f;
    public override bool Unblockable => mind == Mind.Attack && cur != null && cur.name == "stamp";
    public override float Incoming => mind == Mind.Attack && cur != null && cur.active.Length == 2 && t < cur.active[1] ? Mathf.Max(0, cur.active[0] - t) / Rate + Mathf.Max(0, holdT) : -1;
    public override float Bulk => 1.25f; public override float Grip => 1.75f; public override float Aside => 0; public override float Lying => 1.7f; public override bool FeetFree => Ending; public override Vector3 Middle => centre; public override float Arena => awake ? Reach + .6f : 0;
    protected override bool Early => false;
    protected override (float far, float wide, float close) Sight => (8.5f, 180, 8.5f);
    static readonly (string bone, float a, float b, float r)[] body =
    {
        ("chest", .05f, .60f, .46f), ("pelvis", -.30f, .16f, .42f), ("head", .0f, .55f, .24f), ("thigh.L", 0, .54f, .17f), ("thigh.R", 0, .54f, .17f), ("shin.L", 0, .52f, .16f), ("shin.R", 0, .52f, .16f),
        ("upperarm.L", 0, .62f, .15f), ("upperarm.R", 0, .62f, .15f), ("forearm.L", 0, .62f, .15f), ("forearm.R", 0, .62f, .15f)
    };
    protected override (string bone, float a, float b, float r)[] Body => body;

    protected override void Awake()
    {
        base.Awake(); homeAt = transform.position; homeTurn = transform.rotation; centre = homeAt + transform.forward * 10.2f; t = prevT = 0; anim.Play("work", 0, 0);
        foreach (var r in anim.GetComponentsInChildren<Renderer>())
        {
            if (r.name == "Gorget") gorget = r; if (r.name == "Shako") shako = r; if (r.name == "Epaulette") epaulette = r;
            var ms = r.sharedMaterials; bool mine = false; for (int i = 0; i < ms.Length; i++) { if (!ms[i]) continue; if (ms[i].name.StartsWith("eye") && !ms[i].name.StartsWith("eyewhite")) eyeMat = ms[i]; if (ms[i].name == "core") { ms[i] = core = new Material(ms[i]); mine = true; } } if (mine) r.sharedMaterials = ms;
        }
    }

    void Start()
    {
        var g = new GameObject("trail"); g.transform.SetParent(Bone("weapon"), false); g.transform.position = Along("weapon", Tip); trail = g.AddComponent<TrailRenderer>(); trail.time = .2f; trail.minVertexDistance = .07f; trail.widthCurve = AnimationCurve.Linear(0, .42f, 1, 0); trail.sharedMaterial = FX.Soft; trail.startColor = new Color(.80f, .82f, .74f, .28f); trail.endColor = new Color(.7f, .72f, .66f, 0); trail.emitting = false;
        var w = new GameObject("marshal wave"); w.transform.SetParent(transform.parent, true); w.transform.rotation = Quaternion.Euler(90, 0, 0); ring = w.AddComponent<LineRenderer>(); ring.useWorldSpace = true; ring.loop = true; ring.positionCount = 56; ring.alignment = LineAlignment.TransformZ; ring.sharedMaterial = FX.Band; ring.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; ring.enabled = false;
        // Its band: the drummers that stand beside it. They play its time and keep out of the fight until the second tune.
        foreach (var f in All) if (f is Drummer d && Flat(d.Pos - homeAt).magnitude < 5.5f && band.Count < 2) { band.Add(d); d.waits = true; }
    }

    /// Back in front of the bandstand with every part on, for a new try.
    public override void Return()
    {
        if (mind == Mind.Dead && saved) return; base.Return(); stage = 1; left = 0; phrases = 0; pending = null; holdT = 0; skip = spent = forced = last = false; clock = 0; lastBeat = -1; wave = -1; if (ring) ring.enabled = false; t = prevT = 0; anim.Play("work", 0, 0);
        foreach (var r in new[] { gorget, shako, epaulette }) if (r) r.enabled = true; foreach (var d in band) if (d && !d.Ending) d.waits = true; foreach (var f in All) if (f is Small s && s != this && !band.Contains(s as Drummer)) s.waits = false; if (bar) bar.SetActive(false);
    }

    /// Beaten on an earlier day: it lies where the parade ended.
    void Lie() { saved = true; cc.enabled = false; transform.SetPositionAndRotation(centre + Vector3.up * .03f, homeTurn); cc.enabled = true; Do("death", 0, 1, clips["death"].length - .02f); mind = Mind.Dead; awake = false; health = 0; glow = glowTo = 0; foreach (var r in new[] { gorget, shako }) if (r) r.enabled = false; foreach (var d in band) if (d) d.waits = false; }

    public override void Tick(float dt)
    {
        if (!saved && mind == Mind.Work && Save.Now != null && Save.Now.Has("Marshal")) Lie();
        glow = Mathf.MoveTowards(glow, glowTo, dt * (glowTo > glow ? 9 : 4)); if (eyeMat) eyeMat.SetColor("_Emission", new Color(.005f, 1, .045f) * (mind == Mind.Dead || holdT > 0 ? 0 : glow * 1.25f));
        if (core) core.SetColor("_Emission", new Color(.85f, .07f, .05f) * (stage >= 2 && !Ending ? .5f + 1.1f * Mathf.Exp(-6 * (clock - Mathf.Floor(clock))) : .05f));
        Wave(dt); float real = dt; dt = Step(dt); Show(real); if (dt <= 0) return;
        if (!Ending && health < Least) health = Least;       // nothing from outside ends a stage early
        strainRest -= dt; if (strainRest <= 0 && !Loose) strain = Mathf.Max(0, strain - 5 * dt);
        var to = Flat(hero.Pos - Pos); float dist = to.magnitude, ang = Vector3.SignedAngle(transform.forward, to, Vector3.up); Vector3 planar = Vector3.zero;
        hugT = dist < 2.0f || Mathf.Abs(ang) > 110 && dist < 2.8f ? hugT + dt : Mathf.Max(0, hugT - dt * 2);
        if (stage == 3 && !Ending && (sparkT -= dt) < 0) { sparkT = Random.Range(.3f, 1.5f); FX.Arc(Bone("head").position + Vector3.up * .3f, 8); if (Random.value < .4f) Sound.At("zap", Pos, .22f, Random.Range(.9f, 1.3f)); }

        switch (mind)
        {
            case Mind.Work:
                if (t >= cur.length) { t -= cur.length; prevT = t - .001f; } rate = Rate; clock = t / B0;
                // the band plays the conductor's time: strong on one, two light ones on two
                foreach (var d in band) if (d && d.isActiveAndEnabled && !d.awake && !d.Ending && d.cur != null && d.cur.name == "work") { d.rate = 1 / (2 * Len); d.t = clock % 4 / 2; }
                if (!hero.Dead && !Haven && dist < 8.5f && Mathf.Abs(hero.Pos.y - Pos.y) < 1.5f && !Physics.Linecast(Pos + Vector3.up * 1.6f, hero.Pos + Vector3.up * 1.3f, 1 << 6)) Rouse(); break;
            case Mind.Notice:
                clock = t / B0; Turn(to, 200 * dt); if (Crossed(B0)) { Sound.At("horn", Pos, .9f, .9f); glow = 4; }
                if (Crossed(cur.impact)) { Rap(1); rig.Shake(.25f); } if (t >= cur.Free) Roam(Len); break;
            case Mind.Stalk: clock += dt / Len; planar = Prowl(to, dist, ang, true, dt); break;
            case Mind.Attack: Swing(to, dist, ang, dt); break;
            case Mind.Flinch: clock += dt / Len; if (t >= cur.Free) Roam(.2f); break;
            case Mind.Stagger: if (Crossed(.78f)) { Sound.At("kneel", Pos, 1); rig.Shake(.35f); FX.Puff(Pos + transform.forward * .4f, FX.Dust, 18, 2); } if (t >= cur.length) { mind = Mind.Kneel; Do("kneel", .15f); down = 5; } break;
            case Mind.Kneel:
                if (t >= cur.length) { t -= cur.length; prevT = t - .001f; } down -= dt;
                if (down <= 0 && !last) { strain = 0; forced = true; phrases = 0; Happened?.Invoke("recovered"); Sound.Duck(false); mind = Mind.Back; Do("enrage", .3f, Rate); } break;
            case Mind.Back:
                if (cur.name == "unbolted") { if (Crossed(cur.pop)) PartOff(); if (t >= cur.length) Do("enrage", .15f, Rate); break; }
                Turn(to, 100 * dt); if (Crossed(cur.impact)) { Sound.At("horn", Pos, 1, stage == 1 ? 1 : stage == 2 ? .85f : .7f); glow = 4; rig.Shake(.25f); if (dist < 3.2f) hero.Shove(to.normalized * 7); }
                if (cur.heaves != null) foreach (var h in cur.heaves) if (Crossed(h)) { Rap(.8f); clock = Mathf.Round(clock) + 1; OnBeat(); }
                if (t >= cur.length) { clock = Mathf.Ceil(clock); Roam(Len); } break;
            case Mind.Dying:
                if (Crossed(cur.pop)) { Sound.At("pop", Pos, 1); Sound.At("powerdown", Pos, 1, .8f); glowTo = 0; FX.Burst(Bone("chest").position + transform.forward * .45f + Vector3.up * .4f); rig.Shake(.5f); if (epaulette && epaulette.enabled) Throw(epaulette, transform.right * 2.4f + Vector3.up * 3.4f); }
                if (Crossed(cur.impact)) { Sound.At("slam", Pos, 1, .9f); rig.Shake(.7f); FX.Puff(Pos + transform.forward * 1.1f, FX.Dust, 36, 3); }
                if (t >= cur.length) { mind = Mind.Dead; health = 0; saved = true; if (Save.Now != null) { Save.Now.Add("Marshal"); Save.Write(); } overT = 0; if (cur.name == "death") Happened?.Invoke("broken"); Sound.At("release", hero.Pos, .8f); foreach (var f in All) if (f is Small s && s != this) s.waits = false; }
                break;
        }
        if (mind != Mind.Attack && mind != Mind.Work) Beats();
        // It keeps to the round of flagstones
        var home = Flat(Pos - centre); if (awake && home.magnitude > Reach - .4f) planar -= home.normalized * Mathf.Max(0, Vector3.Dot(planar, home.normalized));
        if (cc.enabled) Move(planar, dt);
        if (trail) trail.emitting = mind == Mind.Attack && cur.name != "stamp" && cur.active.Length == 2 && t > cur.active[0] - .08f && t < cur.active[1] + .04f;
    }

    void Rouse()
    {
        if (mind != Mind.Work) return; awake = true; mind = Mind.Notice; Do("notice", .2f, Rate); Happened?.Invoke("seen"); lastBeat = -1;
        // The parade stops to watch: whoever in the square has not seen the hero yet stays out of it
        foreach (var f in All) if (f is Small s && s != this && !s.awake && Flat(s.Pos - centre).magnitude < 24) s.waits = true;
    }

    void Beats() { int b = Mathf.FloorToInt(clock); if (b == lastBeat) return; lastBeat = b; OnBeat(); }
    /// What the player hears and sees on every beat, whatever else is going on: a drum or a tick, a blink of its eyes, a light on the bar.
    void OnBeat()
    {
        int b = Mathf.FloorToInt(clock + .01f); lastBeat = b; bool one = (b & 3) == 0; glow = Mathf.Max(glow, one ? 2.6f : 1.9f);
        bool played = false; foreach (var d in band) if (d && !d.awake && !d.Ending && mind == Mind.Work) played = true; if (played || Ending || mind == Mind.Dead) return;
        if (Loose || mind == Mind.Stagger) return;            // out of time: silence
        if (mind == Mind.Work) { Sound.At("drum", Pos + Vector3.up * 1.5f, one ? .55f : .28f, one ? .8f : 1.15f); return; }
        // The march (march.py): one short sound for each beat of two bars, so the tune stops, waits and loses a beat exactly as the Marshal does
        Sound.Beat("march" + stage + "_" + (b & 7), .7f);
    }
    void Rap(float vol) { var at = Along("weapon", -.5f); at.y = Pos.y + .05f; Sound.At("tamp", at, vol, 1.25f); FX.Puff(at, FX.Dust, 5, .8f); FX.Chips(at, 2); }

    /// Every way back into the fight goes through here: at the end of a stage's health it buckles again until somebody pulls the bolt.
    void Roam(float w) { if (forced && health <= Least + .5f && phrases > 0) { Buckle(); return; } Stalk(w); rate = 1; pending = null; anim.SetFloat("Pace", Rate); }

    protected override Vector3 Prowl(Vector3 to, float dist, float ang, bool level, float dt)
    {
        if (hero.Dead)
        {
            var back = Flat(homeAt - Pos); if (back.magnitude < .4f) { transform.rotation = Quaternion.RotateTowards(transform.rotation, homeTurn, 200 * dt); if (Quaternion.Angle(transform.rotation, homeTurn) < 2) { awake = false; mind = Mind.Work; Do("work", .5f, Rate); if (bar) bar.SetActive(false); } return Lean(Vector3.zero, dt); }
            Turn(back, 140 * dt); return Lean(back.normalized * 1.4f * Rate, dt);
        }
        wait -= dt; Turn(to, 150 * Rate * dt); float keep = 2.7f; var side = Vector3.Cross(Vector3.up, to.normalized) * circle;
        var v = Mathf.Abs(ang) > 75 ? Vector3.zero : dist > keep + .5f ? to.normalized * 1.45f + side * .15f : dist < keep - .9f ? -to.normalized * .8f : side * .65f;
        if (Time.frameCount % 90 == 0 && Roll() < .3f) circle = -circle;
        if (wait <= 0 && pending == null && Mathf.Abs(ang) < 70) { if (left <= 0 && phrases >= 0) left = (stage == 1 ? 2 : 3) + (Roll() < .4f ? 1 : 0); pending = Pick(dist); }
        // starts on the beat, never between two
        if (pending != null && Mathf.FloorToInt(clock) != Mathf.FloorToInt(clock - dt / Len)) { Open(pending); return Vector3.zero; }
        return Lean(v * Rate, dt);
    }
    protected override void Fight(Vector3 to, float dist, float dt) { }
    protected override float MoveScale() => mind != Mind.Attack || cur.move.Length < 3 || cur.move[2] <= 0 ? 1 : Mathf.Clamp((Flat(hero.Pos - Pos).magnitude - 2.0f) / (cur.name == "lunge" ? 3.4f : 1.6f), .1f, cur.name == "lunge" ? 2.2f : 1.25f);

    /// Each distance has its own answer, each with its own first beat: knee up (stamp), pointing hand (thrust), levelled mace (lunge), mace high (cut).
    string Pick(float dist)
    {
        if (left <= 0) return dist > 5.2f ? "lunge" : "finale";
        if (hugT > 1.1f && dist < 2.3f) { hugT = 0; return "stamp"; }
        if (dist > 5.2f) return "lunge"; if (dist > 3.3f) return Roll() < .7f ? "thrust" : "lunge"; return Roll() < (stage == 1 ? .78f : .68f) ? "cut" : "thrust";
    }

    void Open(string a)
    {
        if (a != "lunge" || left > 0) left--; bool fin = a == "finale"; if (fin) left = 0; pending = null; mind = Mind.Attack; struck = false; spent = false; backRolled = false; holdT = 0; skipped = false; push = Vector3.zero; glowTo = fin ? 4.2f : 3.2f;
        skip = stage == 3 && Roll() < (fin ? .5f : .36f); beat0 = Mathf.Round(clock); Do(a, .2f, Rate); Sound.At("servo", Pos, .8f, fin ? .75f : a == "thrust" ? 1.25f : 1); Happened?.Invoke("begins " + a); if (fin) Sound.At("horn", Pos, .6f, 1.4f);
    }

    void Swing(Vector3 to, float dist, float ang, float dt)
    {
        bool fin = cur.name == "finale", back = cur.name == "back"; float land = back ? B0 : fin ? 4 * B0 : 2 * B0;
        // The lost beat of the broken stage: everything stops for exactly one beat, eyes dark, sparks from its head. The blow then lands on the next beat.
        if (skip && !skipped && !back && t >= land - B0 + .30f) { skipped = true; holdT = Len; rate = .02f; glow = 0; Sound.At("zap", Pos, .7f, .8f); FX.Arc(Bone("head").position + Vector3.up * .3f, 26); Happened?.Invoke("lost beat"); }
        if (holdT > 0) { holdT -= dt; if (holdT <= 0) { rate = Rate; glow = 4; Sound.At("servo", Pos, .6f, 1.4f); lastBeat = Mathf.FloorToInt(beat0 + t / B0 + 1); } }
        clock = beat0 + t / B0 + (skipped && holdT <= 0 ? 1 : 0); if (holdT <= 0) Beats();
        if (t < land - (fin ? .24f : .18f)) Turn(to, (fin ? 110 : cur.name == "lunge" ? 170 : 135) * Rate * dt); else if (glowTo > 1.5f) glowTo = 1.2f;
        if (!back && Crossed(B0)) { glow = 5; FX.Twinkle(Along("weapon", Tip), .5f); }
        if (fin) foreach (var h in cur.heaves) if (Crossed(h) && h > B0) { glow = 5; FX.Twinkle(Along("weapon", Tip), .4f + .2f * h); Sound.At("drum", Pos + Vector3.up * 2, .7f, .9f + .12f * h); }
        if (Crossed(cur.active[0] - .04f)) Sound.At(fin || cur.name == "cut" ? "whoosh_big" : "whoosh_heavy", Pos, .9f, fin ? .85f : 1.05f);
        if (cur.Hot(t)) Breakable.Burst(Along("weapon", Tip), .8f, 3);
        if (Crossed(cur.impact))
        {
            if (cur.name == "stamp") { var at = Bone("foot.R").position; at.y = Pos.y + .05f; Sound.At("slam", at, 1, .9f); rig.Shake(.45f); FX.Puff(at, FX.Dust, 24, 3.2f); FX.Chips(at, 8); Ring(at, 2.7f); if (!struck && Flat(hero.Pos - at).magnitude < 2.7f && Mathf.Abs(hero.Pos.y - Pos.y) < 1) Land(26, 0, false, true, at); }
            else { var at = Along("weapon", Tip); at.y = Pos.y + .05f; Sound.At("slam", at, fin ? 1 : .6f, fin ? .95f : 1.2f); rig.Shake(fin ? .7f : .3f); FX.Puff(at, FX.Dust, fin ? 34 : 12, fin ? 2.8f : 1.6f); FX.Chips(at, fin ? 16 : 5); if (fin) { Ring(at, 2.1f); Sound.At("boom", at, .8f, .8f); if (!struck && Flat(hero.Pos - at).magnitude < 2.1f) Land(34, 50, true, true, at); spent = true; glowTo = .4f; } }
        }
        if (mind != Mind.Attack) return;
        // out of the cut and straight back, one beat later: the second and third stage only
        if (cur.name == "cut" && stage >= 2 && !backRolled && t > 2 * B0 + .10f) { backRolled = true; if (!hero.Dead && dist < 3.8f && Roll() < (stage == 3 ? .8f : .6f)) { struck = false; glowTo = 3.2f; beat0 = Mathf.Round(beat0 + 2 + (skipped ? 1 : 0)); skip = skipped = false; Do("back", .10f, Rate, .10f); Sound.At("servo", Pos, .7f, 1.15f); Happened?.Invoke("begins back"); return; } }
        if (t < cur.length) return;
        // the run goes on, on the beat, until the finale is played
        clock = Mathf.Round(clock); if (fin) { phrases++; spent = false; Roam(Len * (stage == 1 ? 3 : 2)); return; }
        if (hero.Dead) { Roam(.3f); return; } Open(Pick(dist));
    }

    void Land(float dmg, float weight, bool blockable, bool knock, Vector3 from)
    {
        string what = cur != null ? cur.name : "wave"; var r = hero.TakeHit(dmg * Mult, from, weight, blockable, knock); if (r == Hero.Result.Missed) return; Happened?.Invoke(r.ToString().ToLowerInvariant() + " " + what); if (r == Hero.Result.Dodged) return;
        struck = true; freeze = .06f; if (hero.Dead) { Felled(); return; }
        if (r != Hero.Result.Parried) return; freeze = .14f; strainRest = 4;
        // A perfect block on the finale throws it out of time at once. On anything else it only shakes it
        if (what == "finale") { Happened?.Invoke("out of time"); Buckle(); } else { strain += 26; Check2(); }
    }

    void LateUpdate()
    {
        if (!hero || cur == null) return; Vector3 tip = Along("weapon", Tip), grip = Along("weapon", .15f);
        if (mind == Mind.Attack && !struck && freeze <= 0 && cur.name != "stamp" && cur.Hot(t))
            for (int i = 0; i <= 4 && !struck && mind == Mind.Attack; i++)
            {
                float k = i / 4f; Vector3 h0 = hero.Pos + Vector3.up * .3f, h1 = hero.Pos + Vector3.up * 1.45f; var p = Vector3.Lerp(lastTip, tip, k);
                bool head = SegmentDistance(p, p, h0, h1, out _) < .30f + .24f, shaft = SegmentDistance(Vector3.Lerp(lastGrip, grip, k), p, h0, h1, out _) < .10f + .24f; if (!head && !shaft) continue;
                float d = cur.name == "finale" ? 48 : cur.name == "lunge" ? 28 : cur.name == "cut" ? 26 : cur.name == "thrust" ? 24 : 22; if (!head) d *= .8f; Land(d, cur.name == "finale" ? 62 : 34, true, cur.name == "finale" && head, Pos);
            }
        lastTip = tip; lastGrip = grip;
        leanV += (-lean * 190 - leanV * 15) * Time.deltaTime; lean += leanV * Time.deltaTime; if (Mathf.Abs(lean) > .05f && freeze <= 0) { var c = Bone("chest"); c.rotation = Quaternion.AngleAxis(lean, Vector3.Cross(Vector3.up, leanDir)) * c.rotation; }
    }

    public override bool Touch(Vector3 a, Vector3 b, float r, out Vector3 at, out string what)
    {
        if (mind == Mind.Back && cur != null && cur.name == "unbolted") { at = default; what = "joint"; return false; }
        bool hit = base.Touch(a, b, r, out at, out what); if (hit && what == "plate" && stage >= 2 && Vector3.Dot(transform.forward, Flat(hero.Pos - Pos).normalized) > .5f) what = "core"; return hit;
    }

    public override void Struck(float dmg, float str, Vector3 at, bool heavy, string what)
    {
        if (Ending) return; if (mind == Mind.Work) Rouse(); if (what == "core") dmg *= 1.25f; if (Loose) dmg *= 1.4f;
        // Spent after the finale: this is where a roll through it pays
        if (spent || Recovering) str *= spent ? hero.CounterReady ? 3.2f : 2.3f : 1.35f;
        health = Mathf.Max(Least, health - dmg); strain += Loose ? 0 : str; strainRest = 3.5f; Blink(new Color(.16f, .17f, .16f)); leanDir = Flat(Pos - hero.Pos).normalized; leanV += heavy ? 110 : 56;
        Sound.At(what == "plate" ? "hit_plate" : what == "core" ? "hit_core" : "hit", at, heavy ? .9f : .8f, Random.Range(.98f, 1.1f)); if (heavy) Sound.At("hit_heavy", at, .9f); FX.Sparks(at, heavy ? 18 : 9); if (what == "core") FX.Arc(at, heavy ? 22 : 12); FX.Chips(at, heavy ? 6 : 3); Check2();
    }

    public override void Shocked(float dmg, float str)
    {
        if (Ending || Loose) return; if (mind == Mind.Work) Rouse(); health = Mathf.Max(Least, health - dmg); strain += str; strainRest = 3.5f; Blink(new Color(.10f, .20f, .18f)); FX.Arc(Bone("chest").position, 20); Check2();
    }

    void Check2()
    {
        if (Loose || Ending || mind == Mind.Stagger || mind == Mind.Back || mind == Mind.Notice || mind == Mind.Work) return;
        bool end = health <= Least + .5f && !forced; if (strain < StrainMax && !end) return; forced |= end; Buckle();
    }
    void Buckle()
    {
        if (Loose || Ending || mind == Mind.Stagger) return; last = stage == 3 && health <= Least + .5f; strain = StrainMax; holdT = 0; rate = 1; spent = false; pending = null; mind = Mind.Stagger; glowTo = .25f; Do("stagger", .08f); Sound.At("stagger", Pos, 1, .9f); Sound.Duck(true); rig.Shake(.5f); FX.Burst(Bone("chest").position + Vector3.up * .5f - transform.forward * .4f); Happened?.Invoke("buckled");
    }

    /// The hero has the wrench on a bolt. The first two each tear a part off and change the tune; in the last stage every pull costs it dearly and the last one ends it.
    public override void Unbolt()
    {
        strain = 0; forced = false; phrases = 0; left = 0; Sound.Duck(false);
        if (stage == 3) { health -= maxHealth * .14f; if (last || health <= maxHealth * .05f) { health = 1; mind = Mind.Dying; Do("death", .12f); Happened?.Invoke("final"); foreach (var d in band) if (d) d.Quit(); return; } Happened?.Invoke("pulled again"); mind = Mind.Back; Do("unbolted", .12f); return; }
        health = Mathf.Min(health, maxHealth * Floor[stage - 1]); Happened?.Invoke("stage " + (stage + 1)); mind = Mind.Back; Do("unbolted", .12f);
    }

    void PartOff()
    {
        Sound.At("pop", Pos, 1); Sound.At("plate", Pos, .9f); FX.Burst(Bone("chest").position + transform.forward * .45f + Vector3.up * .45f);
        if (stage == 1) { stage = 2; Throw(gorget, Vector3.up * 4 + transform.right * 2.4f + transform.forward * 1.4f); foreach (var d in band) if (d && !d.Ending) { d.waits = false; d.rate = 1; d.Wake(false); } }      // the works lie open, and the band joins in
        else if (stage == 2) { stage = 3; Throw(shako, Vector3.up * 4.6f - transform.right * 1.8f - transform.forward * 1.2f); FX.Arc(Bone("head").position + Vector3.up * .3f, 30); }
        else if (epaulette && epaulette.enabled) Throw(epaulette, transform.right * 2.6f + Vector3.up * 3.6f);
    }
    /// A part becomes a loose thing that lands and stays on the stones.
    void Throw(Renderer part, Vector3 v)
    {
        if (!part || !part.enabled) return; var m = new Mesh(); ((SkinnedMeshRenderer)part).BakeMesh(m, true); var c = new GameObject(part.name); c.transform.SetPositionAndRotation(part.transform.position, part.transform.rotation); c.transform.localScale = part.transform.lossyScale; c.AddComponent<MeshFilter>().sharedMesh = m; c.AddComponent<MeshRenderer>().sharedMaterials = part.sharedMaterials;
        var p = new GameObject("Fallen " + part.name); p.transform.position = c.GetComponent<Renderer>().bounds.center; c.transform.SetParent(p.transform, true); part.enabled = false; p.AddComponent<FallenPart>().Throw(v, Pos.y);
    }

    void Ring(Vector3 at, float far) { wave = .3f; waveFar = far; waveAt = at; Breakable.Burst(at, far, 3); }
    void Wave(float dt)
    {
        if (wave < 0 || !ring) return; wave += 9 * dt; float fade = 1 - wave / waveFar; if (fade <= 0) { wave = -1; ring.enabled = false; return; }
        ring.enabled = true; ring.widthMultiplier = .18f + .26f * fade; var c = new Color(.92f, .88f, .74f, .15f + .55f * fade); ring.startColor = ring.endColor = c; for (int i = 0; i < ring.positionCount; i++) { float a = i * Mathf.PI * 2 / ring.positionCount; ring.SetPosition(i, waveAt + new Vector3(Mathf.Cos(a) * wave, .05f, Mathf.Sin(a) * wave)); }
    }

    // Its own line at the foot of the screen: name, health, strain, and four lights that count the bar, so the beat can be read without sound
    void Show(float dt)
    {
        bool on = awake && !Ending && !hero.Dead || overT >= 0 && overT < 6; if (!on) { if (bar) bar.SetActive(false); return; } if (!bar) Make(); bar.SetActive(true); if (overT >= 0) overT += dt;
        bool fight = overT < 0; hp.transform.parent.gameObject.SetActive(fight); over.color = new Color(.90f, .87f, .78f, fight ? 0 : Mathf.Clamp01(overT) * Mathf.Clamp01(6 - overT)); if (!fight) return;
        float f = health <= 1.01f ? 0 : health / maxHealth; shown = Mathf.Max(f, Mathf.MoveTowards(shown, f, dt * .25f)); hp.fillAmount = f; lag.fillAmount = shown; st.fillAmount = strain / StrainMax;
        int b = Mathf.FloorToInt(clock) & 3; float since = clock - Mathf.Floor(clock); bool mute = Loose || mind == Mind.Stagger || holdT > 0;
        for (int i = 0; i < 4; i++) pip[i].color = mute ? new Color(.20f, .21f, .20f, .8f) : i == b ? Color.Lerp(i == 0 ? new Color(.95f, .80f, .45f) : new Color(.80f, .95f, .88f), new Color(.34f, .37f, .36f), Mathf.Clamp01(since * 1.6f)) : new Color(.26f, .28f, .27f, .9f);
    }
    void Make()
    {
        var hud = FindFirstObjectByType<Hud>(); bar = new GameObject("Marshal bar", typeof(RectTransform)); bar.transform.SetParent(hud.transform, false); bar.transform.SetAsFirstSibling(); /* behind notes and cards, and gone with the rest when the game is paused */ var all = (RectTransform)bar.transform; all.anchorMin = Vector2.zero; all.anchorMax = Vector2.one; all.offsetMin = all.offsetMax = Vector2.zero;
        var row = new GameObject("row", typeof(RectTransform)); row.transform.SetParent(bar.transform, false); var rt = (RectTransform)row.transform; rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.offsetMin = rt.offsetMax = Vector2.zero;
        Image Box(Transform p, float x, float y, float w, float h, Color col, bool fill = false) { var g = new GameObject("box", typeof(RectTransform)); g.transform.SetParent(p, false); var r = (RectTransform)g.transform; r.anchorMin = r.anchorMax = new Vector2(.5f, 0); r.pivot = new Vector2(0, 0); r.anchoredPosition = new Vector2(x, y); r.sizeDelta = new Vector2(w, h); var im = g.AddComponent<Image>(); im.color = col; im.raycastTarget = false; if (fill) { im.sprite = Sprite.Create(Texture2D.whiteTexture, new Rect(0, 0, 4, 4), Vector2.one * .5f); im.type = Image.Type.Filled; im.fillMethod = Image.FillMethod.Horizontal; } return im; }
        Text Words(Transform p, string words, float y, int size) { var g = new GameObject("text", typeof(RectTransform)); g.transform.SetParent(p, false); var r = (RectTransform)g.transform; r.anchorMin = r.anchorMax = new Vector2(.5f, 0); r.pivot = new Vector2(.5f, .5f); r.anchoredPosition = new Vector2(0, y); r.sizeDelta = new Vector2(1400, size * 1.4f); var x = g.AddComponent<Text>(); x.font = hud ? hud.font : Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf"); x.fontSize = size; x.alignment = TextAnchor.MiddleCenter; x.color = new Color(.90f, .87f, .78f); x.text = words; x.raycastTarget = false; g.AddComponent<Shadow>().effectColor = new Color(0, 0, 0, .85f); return x; }
        var ink = new Color(.035f, .04f, .04f, .82f); Box(row.transform, -424, 100, 848, 26, ink); lag = Box(row.transform, -420, 104, 840, 18, new Color(.78f, .74f, .62f), true); hp = Box(row.transform, -420, 104, 840, 18, new Color(.55f, .11f, .09f), true); Box(row.transform, -424, 78, 848, 12, ink); st = Box(row.transform, -420, 80, 840, 8, new Color(.62f, .70f, .70f), true);
        Box(row.transform, -190, 141, 380, 44, ink); Words(row.transform, "The Grand Marshal", 163, 36); pip = new Image[4]; for (int i = 0; i < 4; i++) { Box(row.transform, 436 + i * 30, 100, 26, 26, ink); pip[i] = Box(row.transform, 440 + i * 30, 104, 18, 18, Color.gray); }
        over = Words(bar.transform, "The parade is over", 560, 84); over.color = Color.clear;
    }
    protected override void OnDisable() { base.OnDisable(); if (bar) bar.SetActive(false); if (ring) ring.enabled = false; }
}

/// A torn-off part: flies, bounces three times on the stones of wherever it fell, and stays there.
public class FallenPart : MonoBehaviour
{
    Vector3 v, spin; int bounces; float floor, settle = -1; Quaternion flat, from;
    public void Throw(Vector3 velocity, float ground) { v = velocity; floor = ground + .16f; spin = new Vector3(260, 90, 150); }
    void Update()
    {
        float dt = Time.deltaTime;
        if (settle >= 0) { settle += dt * 4; transform.rotation = Quaternion.Slerp(from, flat, Mathf.SmoothStep(0, 1, settle)); var q = transform.position; q.y = Mathf.Lerp(q.y, floor - .06f, dt * 14); transform.position = q; if (settle > 2) enabled = false; return; }
        v += Vector3.down * 14 * dt; transform.position += v * dt; transform.Rotate(spin * dt, Space.World); if (transform.position.y >= floor || v.y >= 0) return;
        var p = transform.position; p.y = floor; transform.position = p; Sound.At("plate", p, .9f - bounces * .25f, 1 + bounces * .1f); FX.Puff(p, FX.Dust, 10, 1.2f); v = new Vector3(v.x * .5f, -v.y * .35f, v.z * .5f); spin *= .5f;
        if (++bounces >= 3) { from = transform.rotation; var f = transform.forward; f.y = 0; if (f.sqrMagnitude < .01f) f = Vector3.forward; flat = Quaternion.LookRotation(f, transform.up.y >= 0 ? Vector3.up : Vector3.down); settle = 0; }
    }
}
