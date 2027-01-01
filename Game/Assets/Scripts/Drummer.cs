using UnityEngine;

/// Out of the centennial parade, still marching. Three taps and a big one send a wave out over the stones. Its front is hard as a barrel, the skins at its sides are not, and while it plays two others may attack at once.
public class Drummer : Small
{
    const float Speed = 9, Far = 7.5f; float wave = -1, lastBeat; bool spent = true; Vector3 middle, lastTip, lastGrip; int swings; TrailRenderer trail; LineRenderer ring; AnimationCurve even;
    public override string Called => "drummer";
    public override float Grip => 1.58f; public override float Aside => .17f;
    public override bool Recovering => mind == Mind.Attack && t > (cur.name == "boom" ? cur.impact + .15f : cur.active[1] + .05f) || mind == Mind.Flinch || mind == Mind.Back;
    public override float Incoming
    {
        get
        {
            float d = Flat(hero.Pos - (wave >= 0 ? middle : Pos)).magnitude; if (wave >= 0) return spent || d > Far || d < wave ? -1 : (d - wave) / Speed;
            return mind != Mind.Attack ? -1 : cur.name == "boom" ? t < cur.impact && d < Far ? cur.impact - t + d / Speed : -1 : t < cur.active[1] ? Mathf.Max(0, cur.active[0] - t) : -1;
        }
    }
    /// The wave reaches further than any arm.
    public bool Rolling => wave >= 0 && !spent || mind == Mind.Attack && cur.name == "boom" && t < cur.impact;
    // Nothing light stops the big beat once both arms are up
    protected override bool Early => cur.name == "boom" ? t < 1.0f : t < cur.active[0] - .25f;
    protected override (float far, float wide, float close) Sight => (9, 80, 3); protected override float Steps => 1.2f; protected override float Soft => 2.0f;

    static readonly (string bone, float a, float b, float r)[] body = { ("chest", .18f, .42f, .44f), ("head", .0f, .40f, .20f), ("pelvis", -.10f, .16f, .24f), ("upperarm.R", 0, .38f, .13f), ("forearm.R", 0, .38f, .11f), ("upperarm.L", 0, .38f, .13f), ("thigh.L", 0, .33f, .12f), ("thigh.R", 0, .33f, .12f) };
    protected override (string bone, float a, float b, float r)[] Body => body;
    /// The march carries the others along.
    public bool Playing => awake && !Ending && !Loose;

    void Start()
    {
        var g = new GameObject("trail"); g.transform.SetParent(Bone("weapon"), false); g.transform.position = Along("weapon", .53f); trail = g.AddComponent<TrailRenderer>(); trail.time = .15f; trail.minVertexDistance = .05f; trail.widthCurve = AnimationCurve.Linear(0, .24f, 1, 0); trail.emitting = false; trail.startColor = new Color(.82f, .74f, .62f, .30f); trail.endColor = new Color(.7f, .66f, .58f, 0); trail.sharedMaterial = FX.Soft;
        var r = new GameObject("wave"); r.transform.SetParent(transform.parent, true); r.transform.rotation = Quaternion.Euler(90, 0, 0); ring = r.AddComponent<LineRenderer>(); ring.useWorldSpace = true; ring.loop = true; ring.positionCount = 56; ring.alignment = LineAlignment.TransformZ; ring.sharedMaterial = FX.Band; ring.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; ring.enabled = false;
    }
    public override void Return() { base.Return(); wave = -1; spent = true; swings = 0; if (ring) ring.enabled = false; }
    protected override void OnDisable() { base.OnDisable(); wave = -1; if (ring) ring.enabled = false; }

    protected override void Hum(float dt)
    {
        Wave(dt); if (mind != Mind.Work && mind != Mind.Stalk || freeze > 0) return;
        // The march, in step with its feet: one strong beat, one left out, two light ones
        var s = anim.GetCurrentAnimatorStateInfo(0); float beat = mind == Mind.Work ? t * 4 : s.normalizedTime * 4; beat -= Mathf.Floor(beat / 4) * 4; int b = (int)beat; if (b == (int)lastBeat) return; lastBeat = b; if (b == 1) return; float far = Vector3.Distance(Pos, hero.Pos); if (far < 32) Sound.At("drum", Pos + Vector3.up, (b == 0 ? .34f : .17f) * (mind == Mind.Work ? .8f : 1), b == 0 ? .82f : 1.12f);
    }

    protected override Vector3 Prowl(Vector3 to, float dist, float ang, bool level, float dt)
    {
        wait -= dt; Turn(to, 125 * dt); bool mine = Mine; float keep = mine && wait < .4f ? 1.75f : 3.6f; var side = Vector3.Cross(Vector3.up, to.normalized) * circle;
        var v = Apart(dist > keep + .4f ? to.normalized * 1.25f + side * .2f : dist < keep - .7f ? -to.normalized * .95f : side * .7f);
        if (mine && wait <= 0 && Mathf.Abs(ang) < 40)
        {
            if (swings < 2 && dist < 2.4f) { swings++; Begin("swing", 1.2f); }
            else if (dist < 6.2f && (swings >= 2 || dist > 2.9f)) { swings = 0; Begin("boom", 1.0f); }
        }
        return Lean(v, dt);
    }
    protected override float MoveScale() => mind != Mind.Attack ? 1 : Mathf.Clamp((Flat(hero.Pos - Pos).magnitude - 1.1f) / 1.0f, .1f, 1.3f);

    protected override void Fight(Vector3 to, float dist, float dt)
    {
        if (cur.name == "boom")
        {
            if (t < 1.3f) Turn(to, 95 * dt); foreach (var h in cur.heaves) if (Crossed(h)) { Sound.At("drum", Pos + Vector3.up, .9f, 1 + .09f * h); glowTo = 2.2f + h; }
            if (Crossed(1.34f)) glowTo = 4; if (Crossed(cur.impact)) { Sound.At("boom", Pos, 1); rig.Shake(Mathf.Lerp(.5f, .15f, dist / 14)); FX.Puff(Pos, FX.Dust, 22, 3.2f); wave = .5f; spent = false; middle = Pos; glowTo = 1; }
            if (t >= cur.Free) Stalk(.9f + Random.value * .7f); return;
        }
        if (t < cur.active[0] - .10f) Turn(to, 170 * dt); if (Crossed(cur.active[0] - .03f)) { Sound.At("whoosh_heavy", Pos, .8f, 1.05f); glowTo = 1.2f; }
        if (cur.name == "swing" && Crossed(1.0f) && dist < 2.7f && !hero.Dead && Random.value < .6f) { Begin("back", 1.3f); return; }
        if (t >= cur.Free) Stalk(.5f + Random.value * .8f);
    }

    /// Runs out over the stones on its own, even if its drummer is already down.
    void Wave(float dt)
    {
        if (wave < 0) return; float was = wave; wave += Speed * dt; float fade = 1 - wave / Far; if (fade <= 0) { wave = -1; ring.enabled = false; return; }
        ring.enabled = true; ring.widthMultiplier = .22f + .30f * fade; var c = new Color(.92f, .88f, .74f, .15f + .55f * fade); ring.startColor = ring.endColor = c; for (int i = 0; i < ring.positionCount; i++) { float a = i * Mathf.PI * 2 / ring.positionCount; ring.SetPosition(i, middle + new Vector3(Mathf.Cos(a) * wave, .05f, Mathf.Sin(a) * wave)); }
        for (int i = 0; i < 5; i++) { float a = Random.value * Mathf.PI * 2; FX.Ripple(middle + new Vector3(Mathf.Cos(a) * wave, .06f, Mathf.Sin(a) * wave), new Vector3(Mathf.Cos(a), .5f, Mathf.Sin(a)) * 2.2f); }
        Breakable.Ring(middle, was, wave); if (spent || hero.Dead) return; var to = Flat(hero.Pos - middle); float d = to.magnitude; if (d > wave + .25f || d < was - .45f || Mathf.Abs(hero.Pos.y - middle.y) > .75f || Physics.Linecast(middle + Vector3.up * .5f, hero.Pos + Vector3.up * .5f, 1 << 6)) return;
        spent = true; if (Ending || Loose) { hero.TakeHit(20, middle, 26, true, false); if (hero.Dead) Felled(); return; } Deliver(20, 26, true, false);
    }

    public override void Struck(float dmg, float str, Vector3 at, bool heavy, string what)
    {
        // The barrel takes a lot from the front. The skins don't
        if (mind != Mind.Work && !Loose) { float a = Vector3.Angle(transform.forward, Flat(hero.Pos - Pos)); if (a < 48) { dmg *= .7f; str *= .6f; Sound.At("drum", at, .5f, .7f); } else { dmg *= 1.3f; str *= 1.7f; Sound.At("drum", at, 1, 1.25f); FX.Chips(at, 4); } } base.Struck(dmg, str, at, heavy, what);
    }

    protected override void Done(float dt) { if (trail) trail.emitting = mind == Mind.Attack && cur.active.Length == 2 && t > cur.active[0] - .05f && t < cur.active[1] + .03f; }
    void LateUpdate()
    {
        if (!hero) return; Vector3 grip = Along("weapon", .05f), tip = Along("weapon", .56f);
        if (mind == Mind.Attack && !struck && freeze <= 0 && cur.active.Length == 2 && cur.Hot(t))
            for (int i = 0; i <= 4 && !struck && mind == Mind.Attack; i++) { float k = i / 4f; if (SegmentDistance(Vector3.Lerp(lastGrip, grip, k), Vector3.Lerp(lastTip, tip, k), hero.Pos + Vector3.up * .3f, hero.Pos + Vector3.up * 1.45f, out _) > .12f + .24f) continue; Deliver(cur.name == "swing" ? 24 : 20, 28, true, false); }
        lastTip = tip; lastGrip = grip;
    }
}
