using UnityEngine;

/// A City Hall floor polisher. Glides on a brush, swings its disc, and keeps doing its rounds until someone pulls its bolt.
public class Polisher : Small
{
    float spin; Vector3 lastTip, lastGrip; TrailRenderer trail;
    public override string Called => "polisher";
    public override bool Recovering => mind == Mind.Attack && t > cur.active[1] + .05f || mind == Mind.Flinch || mind == Mind.Back;
    public override bool Unblockable => cur != null && cur.name == "whirl";
    public override float Incoming => mind == Mind.Attack && t < cur.active[1] ? Mathf.Max(0, cur.active[0] - t) : -1;
    protected override bool Early => t < cur.active[0] - .25f && cur.name != "whirl";

    static readonly (string bone, float a, float b, float r)[] body = { ("chest", .02f, .55f, .32f), ("head", .0f, .22f, .20f), ("pelvis", -.45f, .05f, .40f), ("upperarm.R", 0, .40f, .14f), ("forearm.R", 0, .44f, .13f), ("upperarm.L", 0, .38f, .14f) };
    protected override (string bone, float a, float b, float r)[] Body => body;

    void Start()
    {
        var g = new GameObject("trail"); g.transform.SetParent(Bone("weapon"), false); g.transform.position = Along("weapon", .55f); trail = g.AddComponent<TrailRenderer>(); trail.time = .14f; trail.minVertexDistance = .05f; trail.widthCurve = AnimationCurve.Linear(0, .34f, 1, 0); trail.emitting = false; trail.startColor = new Color(.80f, .82f, .74f, .26f); trail.endColor = new Color(.7f, .72f, .66f, 0);
        trail.sharedMaterial = FX.Soft; motor = Sound.Hum("brush", transform, .30f);
    }

    protected override void Hum(float dt)
    {
        bool off = Ending || Loose; spin += freeze > 0 ? 0 : dt * (off ? 0 : mind == Mind.Attack ? 1500 : 620); if (!motor) return;
        motor.volume = Mathf.MoveTowards(motor.volume, (off ? 0 : mind == Mind.Work ? .16f : .30f) * Options.Effects, dt); motor.pitch = Mathf.MoveTowards(motor.pitch, off ? .2f : mind == Mind.Attack ? (Unblockable ? 1.9f : 1.5f) : mind == Mind.Work ? .85f : 1.1f, dt * 2.4f);
    }
    protected override void Done(float dt) { if (trail) trail.emitting = mind == Mind.Attack && t > cur.active[0] - .05f && t < cur.active[1] + .03f; }

    protected override Vector3 Prowl(Vector3 to, float dist, float ang, bool level, float dt)
    {
        wait -= dt; Turn(to, 240 * dt); bool mine = Mine;
        // Waits its turn at a distance, comes in when it is next, and slides round the hero either way
        float keep = mine && wait < .3f ? 1.5f : 3.3f; var side = Vector3.Cross(Vector3.up, to.normalized) * circle; var v = Apart(dist > keep + .5f ? to.normalized * 2.7f + side * .5f : dist < keep - .6f ? -to.normalized * 2.1f + side * .6f : side * 1.3f);
        if (mine && wait <= 0 && Mathf.Abs(ang) < 35)
        {
            if (dist < 2.25f) Swing(Random.value < .58f ? "swipe" : "slap"); else if (dist > 3 && dist < 5.6f && Random.value < .45f * dt) Swing("whirl");
        }
        return Lean(v, dt);
    }
    void Swing(string a) { Begin(a, a == "swipe" ? 1.9f : a == "slap" ? 1.5f : 1.2f); if (a == "whirl") Sound.At("horn", Pos, .3f, 2.4f); }
    protected override float MoveScale() => mind != Mind.Attack || cur.name == "whirl" ? 1 : Mathf.Clamp((Flat(hero.Pos - Pos).magnitude - .95f) / 1.0f, .1f, 1.3f);

    protected override void Fight(Vector3 to, float dist, float dt)
    {
        if (t < cur.active[0] - .10f) Turn(to, 210 * dt); else if (cur.name == "whirl" && t < cur.active[1]) Turn(to, 40 * dt); if (Crossed(cur.active[0] - .03f)) { Sound.At(cur.name == "whirl" ? "whoosh_big" : "whoosh_heavy", Pos, .7f, 1.25f); glowTo = 1.2f; }
        if (cur.name == "whirl" && cur.Hot(t) && !struck && dist < 1.25f) Deliver(24, 0, false, true);
        if (mind != Mind.Attack) return;
        if (Crossed(cur.impact)) { var at = Along("weapon", .55f); at.y = Pos.y + .04f; Sound.At("slam", at, .45f, 1.7f); FX.Puff(at, FX.Dust, 12, 1.6f); FX.Chips(at, 5); rig.Shake(.15f); }
        if (t >= cur.Free) Stalk(.5f + Random.value * .9f);
    }

    void LateUpdate()
    {
        if (!hero) return;
        // The brush under it and the disc in its hand turn by themselves
        var w = Bone("weapon"); var b = Bone("foot.L"); var disc = Quaternion.AngleAxis(spin, Vector3.up); var brush = Quaternion.AngleAxis(-spin * .6f, Vector3.forward); Vector3 grip = Along("weapon", .10f), tip = Along("weapon", .58f); w.rotation *= disc; b.rotation *= brush;
        if (mind == Mind.Attack && !struck && freeze <= 0 && cur.name != "whirl" && cur.Hot(t))
            for (int i = 0; i <= 4 && !struck && mind == Mind.Attack; i++)
            {
                float k = i / 4f; Vector3 h0 = hero.Pos + Vector3.up * .3f, h1 = hero.Pos + Vector3.up * 1.45f; if (SegmentDistance(Vector3.Lerp(lastGrip, grip, k), Vector3.Lerp(lastTip, tip, k), h0, h1, out _) > .22f + .24f) continue;
                Deliver(cur.name == "slap" ? 30 : 22, cur.name == "slap" ? 38 : 26, true, false);
            }
        lastTip = tip; lastGrip = grip;
    }
}
