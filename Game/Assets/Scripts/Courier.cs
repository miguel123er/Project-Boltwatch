using UnityEngine;

/// City Hall's post: a letter box on a ball that shoots mail canisters down the corridor. Keeps its distance, runs empty after four shots, and its canisters can be sent back.
public class Courier : Small
{
    public GameObject canister; int load = 4; static float nextShot; Vector3 ballAt, last; Quaternion roll = Quaternion.identity; const float Ball = .27f;
    public override string Called => "courier";
    public override bool Recovering => mind == Mind.Attack && (cur.name == "reload" || (cur.name == "shove" ? t > cur.active[1] + .05f : t > cur.heaves[cur.heaves.Length - 1] + .1f)) || mind == Mind.Flinch || mind == Mind.Back;
    public override float Incoming => mind == Mind.Attack && cur.name == "shove" && t < cur.active[1] ? Mathf.Max(0, cur.active[0] - t) : -1;
    // Anything breaks its aim. Get close and it can't shoot
    protected override bool Early => cur.name != "shove" || t < cur.active[0] - .2f;
    protected override (float far, float wide, float close) Sight => (14, 70, 3); protected override float Steps => 3; protected override float Soft => 3.4f;

    static readonly (string bone, float a, float b, float r)[] body = { ("chest", .0f, .60f, .30f), ("head", .0f, .26f, .28f), ("pelvis", -.32f, .05f, .32f), ("upperarm.R", 0, .40f, .12f), ("weapon", -.25f, .55f, .11f), ("upperarm.L", 0, .38f, .12f) };
    protected override (string bone, float a, float b, float r)[] Body => body;

    protected override void Awake() { base.Awake(); ballAt = Bone("foot.L").InverseTransformPoint(transform.position + Vector3.up * Ball); last = Pos; }
    /// Couriers never shoot together, never into somebody else's attack, and half as often while another robot has the hero busy.
    bool MayShoot => Quiet && (Time.time >= nextShot || nextShot > Time.time + 9);
    void Start() => motor = Sound.Hum("brush", transform, .2f);
    public override void Return() { base.Return(); load = 4; last = Pos; }

    /// It is taking aim right now.
    public bool Aiming => mind == Mind.Attack && cur.heaves.Length > 0 && cur.name != "reload" && t < cur.heaves[cur.heaves.Length - 1];
    Vector3 Muzzle => Along("weapon", .66f);
    bool Clear { get { var a = Pos + Vector3.up * 1.25f; var b = hero.Pos + Vector3.up * 1.1f; return !Physics.Linecast(a, b, 1 << 6); } }

    protected override void Hum(float dt) { if (!motor) return; bool off = Ending || Loose; motor.volume = Mathf.MoveTowards(motor.volume, (off ? 0 : .12f) * Options.Effects, dt); motor.pitch = Mathf.MoveTowards(motor.pitch, off ? .2f : mind == Mind.Attack ? 1.7f : .6f, dt * 2); }

    protected override Vector3 Prowl(Vector3 to, float dist, float ang, bool level, float dt)
    {
        wait -= dt; Turn(to, 200 * dt); bool clear = Clear; var side = Vector3.Cross(Vector3.up, to.normalized) * circle;
        // Backs off from anyone who comes close, but slower than they walk. Without a line of fire it looks for one
        var v = Apart(dist < 5.5f ? -to.normalized * 1.9f + side * .8f : dist > 10.5f || !clear ? to.normalized * 2.0f + side * .9f : side * .9f);
        if (load == 0 && wait <= 0) { Begin("reload", 1.2f); Release(); return Vector3.zero; }
        if (wait > 0 || !Mine || Mathf.Abs(ang) > 14) return Lean(v, dt);
        if (dist < 2.3f) Begin("shove", 1.5f); else if (clear && dist < 15 && MayShoot) { nextShot = Time.time + (Busy ? 5.5f : 2.6f); Begin(load >= 3 && !Busy && Random.value < .42f ? "volley" : "shot", 1.3f); Sound.At("steam", Pos, .35f, 1.7f); }
        return Lean(v, dt);
    }
    protected override float MoveScale() => mind != Mind.Attack ? 1 : Mathf.Clamp((Flat(hero.Pos - Pos).magnitude - .95f) / .8f, .1f, 1.4f);

    protected override void Fight(Vector3 to, float dist, float dt)
    {
        if (cur.name == "reload") { foreach (var h in cur.heaves) if (Crossed(h)) Sound.At("ratchet", Pos, .6f, 1.2f + h * .1f); if (t >= cur.Free) { load = 4; Stalk(.3f); } return; }
        if (cur.name == "shove")
        {
            if (t < cur.active[0] - .08f) Turn(to, 210 * dt); if (Crossed(cur.active[0] - .03f)) { Sound.At("whoosh_heavy", Pos, .7f, 1.1f); glowTo = 1.2f; }
            if (cur.Hot(t) && !struck && dist < 2.0f && Vector3.Angle(transform.forward, to) < 65) { var r = Deliver(16, 24, true, false); if (r == Hero.Result.Hit || r == Hero.Result.Blocked) hero.Shove(to.normalized * 9); if (mind != Mind.Attack) return; }
            if (t >= cur.Free) Stalk(.3f + Random.value * .4f); return;
        }
        float next = 99; foreach (var h in cur.heaves) if (h >= t) { next = h - t; break; }
        if (next > .10f) Turn(to, 150 * dt); foreach (var h in cur.heaves) if (Crossed(h) && load > 0) Fire(); if (t >= cur.Free) Stalk(load == 0 ? .1f : 1.0f + Random.value * .9f);
    }

    void Fire()
    {
        load--; var at = Muzzle; var aim = hero.Pos + Vector3.up * 1.05f; var flat = Flat(aim - at); float time = flat.magnitude / Canister.Speed; aim += Flat(hero.Going) * time * .45f;
        var d = Flat(aim - at); if (Vector3.Angle(d, transform.forward) > 18) d = Vector3.RotateTowards(transform.forward, d.normalized, 18 * Mathf.Deg2Rad, 0) * d.magnitude; var v = d.normalized * Canister.Speed; time = d.magnitude / Canister.Speed; v.y = (aim.y - at.y) / Mathf.Max(time, .1f) + .5f * Canister.Drop * time;
        Canister.Shoot(canister, this, hero, at, v, cur.name == "volley" ? 12 : 20); Sound.At("pop", at, .55f, 1.7f); Sound.At("whoosh", at, .6f, .7f); FX.Puff(at - Vector3.up * .1f, FX.Dust, 7, 1.6f); if (load == 0) glowTo = .8f;
    }
    /// One of its own canisters comes back.
    public void Returned(Vector3 at) { if (Ending) return; Happened?.Invoke("own canister back"); Sound.At("hit_heavy", at, .8f, 1.2f); FX.Sparks(at, 18); FX.Chips(at, 5); rig.Shake(.2f); health -= 22 * Traits.Damage; Blink(new Color(.18f, .19f, .18f)); push = Flat(Pos - hero.Pos).normalized * 3; if (health <= 0) { Fall("fall"); return; } if (Loose) return; strain += 80; strainRest = 3; if (!Check()) Flinch(); }

    void LateUpdate()
    {
        if (!hero || Ending) { last = Pos; return; }
        // The ball turns with the ground it has covered
        var b = Bone("foot.L"); var gone = Flat(Pos - last); last = Pos; if (gone.sqrMagnitude > 1e-8f) roll = Quaternion.AngleAxis(gone.magnitude / Ball * Mathf.Rad2Deg, Vector3.Cross(Vector3.up, gone)) * roll;
        var middle = b.TransformPoint(ballAt); b.rotation = roll * b.rotation; b.position += middle - b.TransformPoint(ballAt);
    }
}
