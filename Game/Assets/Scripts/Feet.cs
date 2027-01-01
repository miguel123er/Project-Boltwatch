using UnityEngine;

/// Keeps a standing foot where it was put down, whatever the body above it does. When the body gets too far away the foot takes a real step.
[DefaultExecutionOrder(40)]
public class Feet : MonoBehaviour
{
    class Leg { public Transform thigh, shin, foot; public bool down; public Vector3 spot, off, from, was; public float yaw, yawOff, yawFrom, step = -1, ground; }
    Leg[] legs; Actor who; float ball, reach, turn, time, lift, size, quick; public System.Action<Vector3> Landed;

    public void Init(Actor a, float ballLength, float scale, float stepTime)
    {
        who = a; ball = ballLength; size = scale; reach = .20f * scale; turn = 28; time = stepTime; lift = .07f * scale; quick = 3.2f * Mathf.Sqrt(scale); legs = new Leg[2];
        for (int i = 0; i < 2; i++) { string s = i == 0 ? ".L" : ".R"; var l = legs[i] = new Leg { thigh = a.Bone("thigh" + s), shin = a.Bone("shin" + s), foot = a.Bone("foot" + s) }; l.ground = Ball(l).y - a.Pos.y; l.was = Ball(l); }
    }
    Vector3 Ball(Leg l) => l.foot.position + l.foot.up * ball;
    static float Yaw(Vector3 v) => Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg;

    void LateUpdate()
    {
        float dt = Mathf.Min(Time.deltaTime, .05f); if (legs == null || dt <= 0) return; bool free = who.FeetFree;
        for (int i = 0; i < 2; i++)
        {
            var l = legs[i]; var at = Ball(l); float yaw = Yaw(l.foot.up), high = at.y - who.Pos.y - l.ground;
            // A foot that the animation swings low over the floor is not standing, however close it gets
            var go = at - l.was; l.was = at; go.y = 0; bool stands = !free && high < (l.down ? .045f : .02f) * size && go.magnitude / Time.deltaTime < quick * (l.down ? 1.4f : 1);
            if (l.step >= 0)
            {
                // A step of its own: the offset melts away in an arc
                l.step += dt / time; float k = Mathf.Clamp01(l.step), e = k * k * (3 - 2 * k); l.off = l.from * (1 - e); l.yawOff = l.yawFrom * (1 - e);
                var o = l.off; if (!free) o.y += Mathf.Max(0, lift * Mathf.Sin(Mathf.PI * k) * Mathf.Clamp01(.35f + l.from.magnitude / reach) - Mathf.Max(0, high)); Place(l, at + o, l.yawOff);
                if (l.step >= 1 || free) { l.step = -1; l.off = free ? l.off : Vector3.zero; l.yawOff = free ? l.yawOff : 0; l.down = false; if (!free) Landed?.Invoke(at); } continue;
            }
            if (stands)
            {
                if (!l.down) { l.down = true; l.spot = at + l.off; l.yaw = yaw + l.yawOff; }
                l.off = l.spot - at; l.off.y = 0; l.yawOff = Mathf.DeltaAngle(yaw, l.yaw); var other = legs[1 - i]; float far = Mathf.Max(l.off.magnitude / reach, Mathf.Abs(l.yawOff) / turn);
                bool tight = Vector3.Distance(l.thigh.position, at + l.off - l.foot.up * ball) > Length(l) * 1.0f && l.off.magnitude > .04f * size;
                if (far > 1 && other.step < 0 && (other.down || far > 1.5f) || far > 1.7f || tight && other.step < 0) { l.step = 0; l.from = l.off; l.yawFrom = l.yawOff; l.down = false; }
            }
            else { l.down = false; float fade = Mathf.Exp(-dt * (free ? 22 : 10)); l.off *= fade; l.yawOff *= fade; }
            if (l.off.sqrMagnitude > 1e-7f || Mathf.Abs(l.yawOff) > .1f) Place(l, at + l.off, l.yawOff);
        }
    }

    static float Length(Leg l) => Vector3.Distance(l.thigh.position, l.shin.position) + Vector3.Distance(l.shin.position, l.foot.position);

    /// Bends the leg so the ball of the foot lands on a point, with the foot turned by some degrees.
    void Place(Leg l, Vector3 target, float yaw)
    {
        var turned = Quaternion.AngleAxis(yaw, Vector3.up) * l.foot.rotation; var ankle = target - turned * Vector3.up * ball; Vector3 h = l.thigh.position, k = l.shin.position, a = l.foot.position;
        float u = (h - k).magnitude, v = (a - k).magnitude, c = Mathf.Max((ankle - h).magnitude, Mathf.Abs(u - v) + .01f), full = (u + v); if (c > full * .97f) c = full * (.97f + .026f * (1 - Mathf.Exp(-(c / full - .97f) / .026f))); var axis = Vector3.Cross(h - k, a - k); if (axis.sqrMagnitude < 1e-8f) axis = -who.transform.right;
        float was = Vector3.Angle(h - k, a - k), now = Mathf.Acos(Mathf.Clamp((u * u + v * v - c * c) / (2 * u * v), -1, 1)) * Mathf.Rad2Deg; l.shin.rotation = Quaternion.AngleAxis(now - was, axis) * l.shin.rotation;
        l.thigh.rotation = Quaternion.FromToRotation(l.foot.position - h, ankle - h) * l.thigh.rotation; l.foot.rotation = turned;
    }
}
