using UnityEngine;

/// Third-person camera: free orbit, lock-on that frames a giant, collision, shake and a small zoom on big moments.
public class Rig : MonoBehaviour
{
    public Camera cam; [HideInInspector] public Hero hero; [HideInInspector] public Foe foe;
    public float yaw, pitch = 10, distance = 4.3f; float shake, punch, dist = 4.3f; float side = 46, sideT, lost, low, lean = .35f, tight; bool released, sided; Vector3 pivot; bool ready;
    public static Vector3 Eye, Ahead = Vector3.forward;
    public void Shake(float a) => shake = Mathf.Max(shake, a);
    public void Punch(float a) => punch = a; Vector3 nudge, nudgeV;
    /// A short push along a blow: the camera gives way a few centimetres and comes back.
    public void Nudge(Vector3 way) => nudgeV = Vector3.ClampMagnitude(nudgeV + way * 2.4f, 3);
    public void Snap() { ready = false; }

    public void Tick(Pad pad, float dt)
    {
        var want = hero.Pos + Vector3.up * 1.42f; bool fresh = !ready; if (fresh) { pivot = want; ready = true; }
        pivot = new Vector3(Mathf.Lerp(pivot.x, want.x, 1 - Mathf.Exp(-13 * dt)), Mathf.Lerp(pivot.y, want.y, 1 - Mathf.Exp(-7 * dt)), Mathf.Lerp(pivot.z, want.z, 1 - Mathf.Exp(-13 * dt)));
        low = Mathf.Lerp(low, hero.cur != null && hero.cur.name == "knockdown" || hero.Dead ? 1 : 0, 1 - Mathf.Exp(-5 * dt));
        float aim = distance; bool end = foe.Ending && foe.awake && (foe.Pos - hero.Pos).sqrMagnitude < 196; if (!hero.Unbolting && !end) sided = false; else if (!sided) { sided = true; side = Roomier(); }
        if (hero.locked && !hero.Unbolting && !end)
        {
            var to = foe.Pos - pivot; to.y = 0; float d = to.magnitude; float ty = Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg;
            yaw = Mathf.LerpAngle(yaw, ty, 1 - Mathf.Exp(-7.5f * dt)); pitch = Mathf.Lerp(pitch, Mathf.Lerp(3, 11, Mathf.InverseLerp(1.5f, 7, d)), 1 - Mathf.Exp(-4 * dt)); aim = Mathf.Lerp(4.9f, 4.4f, Mathf.InverseLerp(2, 6, d));
        }
        if (hero.Unbolting && hero.t < 1.75f)
        {
            // Swing round to the side so the pull is in plain view
            var to = foe.Pos - hero.Pos; yaw = Mathf.LerpAngle(yaw, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg + side, 1 - Mathf.Exp(-9 * dt)); pitch = Mathf.Lerp(pitch, 7, 1 - Mathf.Exp(-6 * dt)); aim = 4.4f;
        }
        else if (end && !released)
        {
            // Hold both the hero and the fallen robot in frame until the player takes the camera back
            var to = foe.Pos - hero.Pos; yaw = Mathf.LerpAngle(yaw, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg + side, 1 - Mathf.Exp(-2.5f * dt)); pitch = Mathf.Lerp(pitch, 15, 1 - Mathf.Exp(-3 * dt)); aim = 6.2f; if (dist < 2.8f && (sideT -= dt) < 0) { side = Roomier(); sideT = 1.2f; } released = foe.Gone && (pad.look.sqrMagnitude > .01f || pad.move.sqrMagnitude > .1f);
        }
        else if (end) { yaw += pad.look.x; pitch = Mathf.Clamp(pitch - pad.look.y, -32, 62); aim = 5.6f; }
        else if (!hero.locked) { yaw += pad.look.x; pitch = Mathf.Clamp(pitch - pad.look.y, -32, 62); }
        var rot = Quaternion.Euler(pitch + lost * (1.2f + low * 4), yaw, 0); bool hall = InHall(hero.Pos), narrow = !hall && World.Indoors; float off = hero.locked ? .55f : .35f;
        // In rooms and corridors the camera looks over the shoulder that has more space, and a little higher when it has to come very close
        float free = narrow ? Mathf.Clamp(Clear(pivot, rot * Vector3.right, 1.2f) - .4f, -off, off) : off; lean = ready && narrow ? Mathf.Lerp(lean, free, 1 - Mathf.Exp(-7 * dt)) : off; Vector3 shoulder = pivot + rot * new Vector3(lean, .25f + .2f * tight, 0), back = rot * Vector3.back;
        if (pad.zoom != 0 && !hero.Dead) Options.Zoom -= pad.zoom * .07f; if (!hero.Unbolting && !end) aim *= Options.Zoom;
        // The camera stays inside the walls. What it loses in distance it gets back as a wider view
        if (!hall) shoulder = pivot + (shoulder - pivot).normalized * Clear(pivot, shoulder - pivot, (shoulder - pivot).magnitude); float hard = 0, room = hall ? Room(shoulder, back) : Ease(shoulder, back, aim, Mathf.Max(aim, dist) + .3f, out hard); if (hall) hard = room; tight = Mathf.Lerp(tight, hall ? 0 : Mathf.InverseLerp(1.5f, .5f, room), 1 - Mathf.Exp(-6 * dt));
        float to1 = hall ? aim : Mathf.Min(aim, room); dist = fresh ? Mathf.Min(dist, to1) : Mathf.Lerp(dist, to1, 1 - Mathf.Exp(-(!hall && dist > room ? 45 : 5) * dt)); dist = Mathf.Max(hall ? .6f : .05f, Mathf.Min(dist, hard)); lost = Mathf.Lerp(lost, Mathf.Clamp(aim - room, 0, 3), 1 - Mathf.Exp(-5 * dt));
        Vector3 stand = shoulder + back * dist; if (!hall) { stand = Aside(stand, rot * Vector3.right); stand = Aside(stand, rot * Vector3.up); }
        shake = Mathf.Max(0, shake - dt * (1.6f + shake * 2)); punch = Mathf.Lerp(punch, 0, 1 - Mathf.Exp(-6 * dt)); float s = shake * shake * 1.3f * Options.Shake, q = Time.time * 27;
        nudgeV += (-420 * nudge - 24 * nudgeV) * Mathf.Min(dt, .03f); nudge = Vector3.ClampMagnitude(nudge + nudgeV * Mathf.Min(dt, .03f), .10f);
        var eye = stand + nudge * Options.Shake; eye.y = Mathf.Max(eye.y, hall ? .35f : hero.Pos.y + .2f); transform.SetPositionAndRotation(eye, rot * Quaternion.Euler((Mathf.PerlinNoise(q, 0) - .5f) * s * 9, (Mathf.PerlinNoise(0, q) - .5f) * s * 9, (Mathf.PerlinNoise(q, q) - .5f) * s * 6)); cam.fieldOfView = Options.Fov + lost * 4 - punch; Eye = eye; Ahead = transform.forward; var h0 = hero.Pos + Vector3.up * .95f; Shader.SetGlobalVector("_HeroAt", new Vector4(h0.x, h0.y, h0.z, hall ? 1 : 2));
    }

    /// The title's picture: the camera drifts past a place instead of following the hero.
    public void Drift(Vector3 eye, Vector3 look, float time)
    {
        var side = Vector3.Cross(Vector3.up, (look - eye).normalized); transform.position = eye + side * (Mathf.Sin(time * .07f) * 1.5f) + Vector3.up * (Mathf.Sin(time * .11f) * .18f); transform.LookAt(look + side * (Mathf.Sin(time * .05f) * .8f)); cam.fieldOfView = 52; Eye = transform.position; Ahead = transform.forward; ready = false; Shader.SetGlobalVector("_HeroAt", Vector4.zero);
    }

    /// A still picture of someone.
    public void Portrait(Vector3 eye, Quaternion look) { transform.SetPositionAndRotation(eye, look); cam.fieldOfView = 40; Eye = eye; Ahead = transform.forward; ready = false; Shader.SetGlobalVector("_HeroAt", Vector4.zero); }

    /// Everything solid, and what is there for the camera alone.
    const int Walls = 1 << 6 | 1 << 7; const float Inside = 11.35f;
    /// How far the camera can go from a point before it meets the wall.
    static float Room(Vector3 p, Vector3 dir) { float a = dir.x * dir.x + dir.z * dir.z, b = p.x * dir.x + p.z * dir.z, c = p.x * p.x + p.z * p.z - Inside * Inside; return a < .0001f ? 99 : c > 0 ? .6f : (-b + Mathf.Sqrt(b * b - a * c)) / a; }
    static bool InHall(Vector3 p) => p.y > -.8f && p.x * p.x + p.z * p.z < Inside * Inside;
    /// The same for rooms of any shape: as far as a small ball can travel. A ball that starts out touching a wall doesn't notice that wall, so a thin ray looks for it as well.
    static float Clear(Vector3 p, Vector3 dir, float max)
    {
        float free = Physics.SphereCast(p, .22f, dir, out var hit, max, Walls, QueryTriggerInteraction.Ignore) ? hit.distance : max;
        return Physics.Raycast(p, dir, out hit, free + .22f, Walls, QueryTriggerInteraction.Ignore) ? Mathf.Clamp(hit.distance - .2f, 0, free) : free;
    }
    /// A wall behind the camera comes up within a few degrees of turning. So it feels to both sides too and comes closer in good time: never more than this far for each degree.
    /// Posts, lamps and trees are no walls: with free sight on both sides of something narrow the camera passes behind it instead of jumping in front. Hard: how far it can go right here.
    const int Rays = 12; const float Step = 4.5f, Each = .08f; const int Narrow = 4; static readonly float[] seen = new float[2 * Rays + 1];
    static float Ease(Vector3 p, Vector3 back, float aim, float reach, out float hard)
    {
        int n = seen.Length; for (int i = 0; i < n; i++) seen[i] = Clear(p, Quaternion.AngleAxis((i - Rays) * Step, Vector3.up) * back, reach);
        float ease = reach; hard = 0; for (int i = 0; i < n; i++)
        {
            float v = seen[i], l = 0, r = 0; for (int k = 1; k <= Narrow; k++) { if (i >= k) l = Mathf.Max(l, seen[i - k]); if (i + k < n) r = Mathf.Max(r, seen[i + k]); }
            float past = Mathf.Min(l, r); if (v < aim - 1 && past > v + .8f && !(i == Rays && Physics.CheckSphere(p + back * Mathf.Min(past, aim), .24f, Walls, QueryTriggerInteraction.Ignore))) v = past;
            if (i == Rays) hard = v; ease = Mathf.Min(ease, v + Mathf.Abs(i - Rays) * Step * Each);
        }
        return ease;
    }
    /// A wall beside the camera, even one it slides along, stays this far from the lens, or the picture would cut into it.
    static Vector3 Aside(Vector3 p, Vector3 axis)
    {
        const float Off = .24f; float a = Physics.Raycast(p, axis, out var h, Off, Walls, QueryTriggerInteraction.Ignore) ? h.distance : Off, b = Physics.Raycast(p, -axis, out h, Off, Walls, QueryTriggerInteraction.Ignore) ? h.distance : Off; return p + axis * ((a - b) / 2 * (a < Off && b < Off ? 1 : 2));
    }
    static float Space(Vector3 p, Vector3 dir) => InHall(p) ? Room(p, dir) : Clear(p + Vector3.up * 1.4f, dir, 7);
    /// The side view of the two fighters with the most space, preferring the one behind the hero's shoulder.
    float Roomier()
    {
        var to = foe.Pos - hero.Pos; to.y = 0; float best = 46, top = -99;
        foreach (float a in new[] { 46f, -46, 70, -70, 95, -95, 120, -120 }) { float v = Mathf.Min(Space(hero.Pos, Quaternion.Euler(0, a, 0) * -to.normalized), 6) - Mathf.Abs(a) * .012f; if (v > top) { top = v; best = a; } }
        return best;
    }
}
