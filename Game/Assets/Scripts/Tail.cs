using UnityEngine;

/// The loose scarf ends: a short chain that swings, lags and flutters on top of whatever the body does.
[DefaultExecutionOrder(50)]
public class Tail : MonoBehaviour
{
    Transform[] links; Transform chest, hips; Vector3 lastP; Vector3[] now, old; float[] len; Vector3 back, lastC, lastB, lastS; float gap, clock, lastH; Actor who;

    public void Init(Actor a, int n)
    {
        who = a; chest = a.Bone("chest"); hips = a.Bone("pelvis"); lastP = hips.position; links = new Transform[n]; now = new Vector3[n + 1]; old = new Vector3[n + 1]; len = new float[n]; for (int i = 0; i < n; i++) links[i] = a.Bone("tail" + (i + 1));
        for (int i = 0; i < n; i++) len[i] = i + 1 < n ? Vector3.Distance(links[i].position, links[i + 1].position) : .08f;
        now[0] = links[0].position; for (int i = 0; i < n; i++) now[i + 1] = now[i] + links[i].up * len[i]; now.CopyTo(old, 0);
        back = chest.InverseTransformDirection(-a.transform.forward); gap = Vector3.Dot(links[0].position - chest.position, -a.transform.forward);
    }

    void LateUpdate()
    {
        float dt = Mathf.Min(Time.deltaTime, .05f); if (links == null || dt <= 0) return; if ((links[0].position - now[0]).sqrMagnitude > 4) { Vector3 jump = links[0].position - now[0]; for (int i = 0; i < now.Length; i++) { now[i] += jump; old[i] += jump; } }
        int steps = Mathf.CeilToInt(dt / .009f); float h = dt / steps; Vector3 from = now[0], to = links[0].position, b = chest.TransformDirection(back), c1 = chest.position, b1 = b, s1 = chest.up; var p1 = hips.position; if ((p1 - lastP).sqrMagnitude > 4) lastP = p1; if (lastH <= 0) { lastH = h; lastC = c1; lastB = b1; lastS = s1; } clock += dt;
        for (int s = 1; s <= steps; s++)
        {
            old[0] = now[0]; now[0] = Vector3.Lerp(from, to, (float)s / steps); float drag = Mathf.Exp(-3.2f * h) * h / lastH; lastH = h; var c = Vector3.Lerp(lastC, c1, (float)s / steps); b = Vector3.Slerp(lastB, b1, (float)s / steps); var spine = Vector3.Slerp(lastS, s1, (float)s / steps); var p = Vector3.Lerp(lastP, p1, (float)s / steps) - s1 * .10f;
            for (int i = 1; i < now.Length; i++)
            {
                var v = (now[i] - old[i]) * drag; var wind = new Vector3(Mathf.Sin(clock * 1.7f + i * .8f), .3f * Mathf.Sin(clock * 2.3f + i), Mathf.Cos(clock * 1.3f + i * .6f)) * .7f; old[i] = now[i]; now[i] += v + (Vector3.down * 9 + wind) * h * h;
            }
            for (int k = 0; k < 3; k++)
                for (int i = 1; i < now.Length; i++)
                {
                    // Keeps its length, and lies on the back instead of sinking into it
                    now[i] = now[i - 1] + (now[i] - now[i - 1]).normalized * len[i - 1]; float into = gap * (1 + .12f * i) - Vector3.Dot(now[i] - c, b); if (into > 0) now[i] += b * into;
                    // The waist sticks out behind the chest when the body leans into a sprint: lie on the coat there too
                    var axis = c - p; var near = p + axis * Mathf.Clamp01(Vector3.Dot(now[i] - p, axis) / axis.sqrMagnitude); var off = now[i] - near; float d = off.magnitude; if (d < .175f) { off = Vector3.Dot(off, b) > 0 && d > .01f ? off / d : b; now[i] = near + off * .175f; }
                    // Pinned under the collar: the ends trail or swing, but never fold up over the head, even upside down
                    float up = Vector3.Dot(now[i] - now[0], spine) + .02f * i; if (up > 0) now[i] -= spine * up;
                }
        }
        lastC = c1; lastB = b1; lastS = s1; lastP = p1;
        for (int i = 0; i < links.Length; i++) { var d = now[i + 1] - now[i]; if (d.sqrMagnitude > 1e-6f) links[i].rotation = Quaternion.FromToRotation(links[i].up, d) * links[i].rotation; }
    }
}
