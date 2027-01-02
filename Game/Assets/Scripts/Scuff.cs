using System.Collections.Generic;
using UnityEngine;

/// A shoeshine box on four legs that runs in packs. One or two hits break it. They rush in together, spread round the hero and jump one after another, never more than two at once.
public class Scuff : Small
{
    static readonly List<Scuff> jumping = new List<Scuff>(); static float nextJump;
    Material lamp; float lit = 1, reach = 1, speed; Vector3 last; const float Run = 4.1f, Ring = 2.5f;
    public override string Called => "scuff";
    public override float Bulk => .7f;
    public override bool Recovering => mind == Mind.Attack && t > cur.active[1] + .05f || mind == Mind.Flinch;
    public override float Incoming => mind == Mind.Attack && t < cur.active[1] ? Mathf.Max(0, cur.active[0] - t) : -1;
    // Too light to keep going through any hit
    protected override bool Early => true;
    protected override (float far, float wide, float close) Sight => (8.5f, 110, 3.5f);

    // Low, so the part the wrench can find reaches higher than the box itself
    static readonly (string bone, float a, float b, float r)[] body = { ("pelvis", -.10f, .55f, .36f), ("head", -.05f, .30f, .28f) };
    protected override (string bone, float a, float b, float r)[] Body => body;

    protected override void Awake()
    {
        base.Awake(); last = Pos;
        foreach (var r in anim.GetComponentsInChildren<Renderer>()) { var ms = r.sharedMaterials; bool mine = false; for (int i = 0; i < ms.Length; i++) if (ms[i] && ms[i].name == "lamp_warm") { ms[i] = lamp = new Material(ms[i]); mine = true; } if (mine) r.sharedMaterials = ms; }
    }
    void Start() => motor = Sound.Hum("scuttle", transform, 0);
    public override void Return() { base.Return(); jumping.Remove(this); last = Pos; lit = 1; }

    protected override void Hum(float dt)
    {
        if (dt > 0) { float now = Flat(Pos - last).magnitude / dt; last = Pos; speed = Mathf.Lerp(speed, Mathf.Min(now, 6), 1 - Mathf.Exp(-12 * dt)); }
        if (motor) { bool still = Ending || mind == Mind.Attack || speed < .4f; motor.volume = Mathf.MoveTowards(motor.volume, still ? 0 : .34f * Mathf.Clamp01(speed / 3) * Options.Effects, dt * 3); motor.pitch = Mathf.Clamp(speed / 3.4f, .7f, 1.35f); }
        // The lamp burns higher before a jump and goes out with its owner
        float to = Ending ? 0 : mind == Mind.Attack && t < cur.active[0] ? 2.6f : awake ? 1.5f : 1; if (mind == Mind.Dying && Random.value < .3f) to = 1.5f; lit = Mathf.MoveTowards(lit, to, dt * 9); if (lamp) lamp.SetColor("_Emission", new Color(1f, .66f, .32f) * 1.1f * lit);
    }
    /// The whole pack answers, each a little higher or lower than the next.
    protected override void Alarm() => Sound.At("scuff_call", Pos, .5f, Random.Range(.88f, 1.22f));
    /// It never buckles: what is too much for it breaks it.
    protected override bool Check() { strain = 0; return false; }
    public override void Shocked(float dmg, float str) => base.Shocked(maxHealth + dmg, 0);

    /// Two in the air at most, and only one while another kind of robot is attacking.
    bool MayJump
    {
        get
        {
            jumping.RemoveAll(x => !x || !x.isActiveAndEnabled || x.mind != Mind.Attack || x.t > x.cur.active[1]); if (Time.time < nextJump && nextJump < Time.time + 9) return false;
            int room = 2; foreach (var f in All) if (f is Small && !(f is Scuff) && f.Attacking && Flat(f.Pos - hero.Pos).sqrMagnitude < 100) { room = 1; break; } return jumping.Count < room;
        }
    }
    /// Its place on the ring round the hero: the pack shares out the side it comes from.
    Vector3 Place(Vector3 to)
    {
        int n = 0, mine = 0; var middle = Vector3.zero; foreach (var f in All) if (f is Scuff s && s.awake && !s.Ending && Flat(s.Pos - hero.Pos).sqrMagnitude < 144) { if (s == this) mine = n; n++; middle += Flat(s.Pos - hero.Pos).normalized; }
        if (middle.sqrMagnitude < .04f) middle = -to; float a = (mine - (n - 1) * .5f) * 52; return hero.Pos + Quaternion.Euler(0, a, 0) * middle.normalized * Ring;
    }

    protected override Vector3 Prowl(Vector3 to, float dist, float ang, bool level, float dt)
    {
        wait -= dt; Turn(to, 420 * dt); Vector3 v;
        // From afar straight at the hero, near by to its own place on the ring. Gives way when the hero comes at it, but slower than they run
        if (dist > 5) v = to.normalized * Run; else { var way = Flat(Place(to) - Pos); v = Vector3.ClampMagnitude(way * 2.5f, dist < 1.6f ? 1.9f : 3.2f); }
        v = Vector3.ClampMagnitude(Apart(v), Run);
        if (wait <= 0 && level && Mathf.Abs(ang) < 22 && dist < 3.1f && MayJump && !Physics.Linecast(Pos + Vector3.up * .5f, hero.Pos + Vector3.up * .5f, 1 << 6)) Jump(dist < 1.45f ? "clap" : "leap", dist);
        return mind == Mind.Attack ? Vector3.zero : Lean(v, dt);
    }
    void Jump(string a, float dist)
    {
        // Not through Begin: the pack keeps its own count and doesn't take a turn from the bigger robots
        jumping.Add(this); nextJump = Time.time + .6f; mind = Mind.Attack; struck = false; glowTo = 3.2f; Do(a, .08f); push = Vector3.zero; reach = 1; Sound.At("servo", Pos, .35f, 2.3f);
    }
    protected override float MoveScale() => mind == Mind.Attack ? reach : 1;

    protected override void Fight(Vector3 to, float dist, float dt)
    {
        bool leap = cur.name == "leap"; if (t < cur.move[0] - .06f) Turn(to, 300 * dt);
        // How far it goes is settled when it takes off. Whoever steps aside is missed
        if (Crossed(cur.move[0])) { reach = Mathf.Clamp((dist - .55f) / cur.move[2], .1f, 1.2f); Sound.At(leap ? "scuff_leap" : "whoosh", Pos, .6f, Random.Range(.92f, 1.12f)); glowTo = 1.2f; if (leap) FX.Puff(Pos, FX.Dust, 5, 1.1f); }
        if (Crossed(leap ? .64f : cur.impact)) Sound.At("scuff_clap", Pos, .6f, Random.Range(.92f, 1.1f)); if (leap && Crossed(cur.impact)) FX.Puff(Pos, FX.Dust, 7, 1.3f);
        if (cur.Hot(t) && !struck && dist < (leap ? .95f : 1.15f) && Vector3.Angle(transform.forward, to) < 70 && Mathf.Abs(hero.Pos.y - Pos.y) < 1)
        {
            var r = Deliver(leap ? 9 : 7, leap ? 13 : 10, true, false);
            if (r == Hero.Result.Parried) { health = 0; push = -transform.forward * 7; Fall("fall"); return; }
            // One bite at a time: whoever has just been hit gets a moment before the next one comes
            if (r == Hero.Result.Hit || r == Hero.Result.Broken) nextJump = Time.time + 1.5f; if (r == Hero.Result.Blocked) { nextJump = Time.time + .9f; push = -transform.forward * 4; }
        }
        if (mind == Mind.Attack && t >= cur.Free) Stalk(1.1f + Random.value * 1.4f);
    }
    protected override void Done(float dt) { if (mind == Mind.Dying && Crossed(cur.pop)) { Sound.At("scuff_break", Pos, .8f, Random.Range(.92f, 1.1f)); FX.Bits(Pos + Vector3.up * .4f, new Color(.34f, .24f, .15f), 12, 2.6f, .06f); } }
}
