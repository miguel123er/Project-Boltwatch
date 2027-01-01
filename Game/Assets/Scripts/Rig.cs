using UnityEngine;

/// Third-person camera: free orbit, lock-on that frames a giant, collision, shake and a small zoom on big moments.
public class Rig : MonoBehaviour
{
    public Camera cam; [HideInInspector] public Hero hero; [HideInInspector] public Mason foe;
    public float yaw, pitch = 10, distance = 4.3f; float shake, punch, dist = 4.3f; bool released; Vector3 pivot; bool ready;
    public static float ShakeScale = 1;
    public void Shake(float a) => shake = Mathf.Max(shake, a);
    public void Punch(float a) => punch = a;
    public void Snap() { ready = false; }

    public void Tick(Pad pad, float dt)
    {
        var want = hero.Pos + Vector3.up * 1.42f; if (!ready) { pivot = want; ready = true; }
        pivot = new Vector3(Mathf.Lerp(pivot.x, want.x, 1 - Mathf.Exp(-13 * dt)), Mathf.Lerp(pivot.y, want.y, 1 - Mathf.Exp(-7 * dt)), Mathf.Lerp(pivot.z, want.z, 1 - Mathf.Exp(-13 * dt)));
        float aim = distance;
        if (hero.locked && !hero.Unbolting && !foe.Ending)
        {
            var to = foe.Pos - pivot; to.y = 0; float d = to.magnitude; float ty = Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg;
            yaw = Mathf.LerpAngle(yaw, ty, 1 - Mathf.Exp(-7.5f * dt)); pitch = Mathf.Lerp(pitch, Mathf.Lerp(3, 11, Mathf.InverseLerp(1.5f, 7, d)), 1 - Mathf.Exp(-4 * dt)); aim = Mathf.Lerp(4.9f, 4.4f, Mathf.InverseLerp(2, 6, d));
        }
        if (hero.Unbolting && hero.t < 1.75f)
        {
            // Swing round to the side so the pull is in plain view
            var to = foe.Pos - hero.Pos; yaw = Mathf.LerpAngle(yaw, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg + 52, 1 - Mathf.Exp(-9 * dt)); pitch = Mathf.Lerp(pitch, 7, 1 - Mathf.Exp(-6 * dt)); aim = 4.4f;
        }
        else if (foe.Ending && !released)
        {
            // Hold both the hero and the fallen robot in frame until the player takes the camera back
            var to = foe.Pos - hero.Pos; yaw = Mathf.LerpAngle(yaw, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg + 40, 1 - Mathf.Exp(-2.5f * dt)); pitch = Mathf.Lerp(pitch, 15, 1 - Mathf.Exp(-3 * dt)); aim = 6.2f; released = foe.Gone && (pad.look.sqrMagnitude > .01f || pad.move.sqrMagnitude > .1f);
        }
        else if (foe.Ending) { yaw += pad.look.x; pitch = Mathf.Clamp(pitch - pad.look.y, -32, 62); aim = 5.6f; }
        else if (!hero.locked) { yaw += pad.look.x; pitch = Mathf.Clamp(pitch - pad.look.y, -32, 62); }
        var rot = Quaternion.Euler(pitch, yaw, 0); Vector3 shoulder = pivot + rot * new Vector3(hero.locked ? .55f : .35f, .25f, 0), back = rot * Vector3.back;
        dist = Mathf.Lerp(dist, aim, 1 - Mathf.Exp(-5 * dt));      // walls between the camera and the hero are cut away by the paint shader
        shake = Mathf.Max(0, shake - dt * (1.6f + shake * 2)); punch = Mathf.Lerp(punch, 0, 1 - Mathf.Exp(-6 * dt)); float s = shake * shake * 1.3f * ShakeScale, q = Time.time * 27;
        var eye = shoulder + back * dist; eye.y = Mathf.Max(eye.y, .35f); transform.SetPositionAndRotation(eye, rot * Quaternion.Euler((Mathf.PerlinNoise(q, 0) - .5f) * s * 9, (Mathf.PerlinNoise(0, q) - .5f) * s * 9, (Mathf.PerlinNoise(q, q) - .5f) * s * 6)); cam.fieldOfView = 58 - punch; var h0 = hero.Pos + Vector3.up * .95f; Shader.SetGlobalVector("_HeroAt", new Vector4(h0.x, h0.y, h0.z, 1));
    }
}
