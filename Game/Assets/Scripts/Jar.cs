using UnityEngine;

/// A blow goes through the whole upper body, on top of whatever movement is playing: the chest gives way and swings back, the head follows late. Only for the eye: what hits whom is worked out before.
[DefaultExecutionOrder(45)]
public class Jar : MonoBehaviour
{
    const float Stiff = 17, Loss = .34f, Most = 26; Transform[] bones; Quaternion[] plain, bent; Vector2 tilt, speed, late; float twist, spin, lateTwist; bool rests = true;

    public static Jar On(Actor who) { var j = who.gameObject.AddComponent<Jar>(); var names = new[] { "spine", "chest", "head" }; j.bones = new Transform[3]; for (int i = 0; i < 3; i++) j.bones[i] = who.Has(names[i]) ? who.Bone(names[i]) : null; j.plain = new Quaternion[3]; j.bent = new Quaternion[3]; return j; }

    /// Towards where, how many degrees at its furthest, and how many it turns about itself.
    public void Kick(Vector3 way, float degrees, float turn = 0)
    {
        way.y = 0; if (way.sqrMagnitude > 1e-6f) way.Normalize(); const float Peak = Stiff / .63f; speed += new Vector2(way.x, way.z) * (degrees * Peak); speed = Vector2.ClampMagnitude(speed, Most * Peak); spin = Mathf.Clamp(spin + turn * Peak, -Most * Peak, Most * Peak); rests = false;
    }

    void LateUpdate()
    {
        float dt = Mathf.Min(Time.deltaTime, .05f); if (rests || dt <= 0) return; int n = Mathf.CeilToInt(dt / .008f); float h = dt / n;
        for (int i = 0; i < n; i++) { speed += (-Stiff * Stiff * tilt - 2 * Loss * Stiff * speed) * h; tilt += speed * h; spin += (-Stiff * Stiff * twist - 2 * Loss * Stiff * spin) * h; twist += spin * h; }
        late = Vector2.Lerp(late, tilt, 1 - Mathf.Exp(-13 * dt)); lateTwist = Mathf.Lerp(lateTwist, twist, 1 - Mathf.Exp(-13 * dt));
        if (tilt.sqrMagnitude < .01f && speed.sqrMagnitude < 4 && twist * twist < .01f && spin * spin < 4 && late.sqrMagnitude < .01f) { rests = true; tilt = speed = late = Vector2.zero; twist = spin = lateTwist = 0; return; }
        Turn(0, tilt * .45f, twist * .4f); Turn(1, tilt * .55f, twist * .6f); Turn(2, (late - tilt) * .9f, (lateTwist - twist) * .9f);
    }

    void Turn(int i, Vector2 by, float about)
    {
        var b = bones[i]; if (!b) return; if (b.localRotation == bent[i]) b.localRotation = plain[i]; plain[i] = b.localRotation;
        b.Rotate(new Vector3(by.y, 0, -by.x), by.magnitude, Space.World); b.Rotate(Vector3.up, about, Space.World); bent[i] = b.localRotation;
    }
}
