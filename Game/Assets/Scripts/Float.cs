using UnityEngine;

/// The parade float that blocks City Hall's steps. It runs on clockwork, and a bolt holds its brake. Once that is out, what is left in the spring rolls it aside, and it stays there.
public class Float : MonoBehaviour
{
    public Transform key; public Vector3 way;
    Vector3 home, mid, keyAt, axis; Quaternion up; float t = -1, gone, puff; bool set;
    const float Far = 4.2f, Start = .9f, Long = 6.6f;      // tools/audio/float.py has the same times
    void Know()
    {
        if (set) return; set = true; home = transform.position; up = transform.rotation; way.y = 0; way.Normalize(); axis = Vector3.Cross(Vector3.up, way); keyAt = key.InverseTransformPoint(key.GetComponent<Renderer>().bounds.center); mid = GetComponent<Renderer>().bounds.center; mid.y = GetComponent<Renderer>().bounds.min.y;
    }
    /// Where it stands at the start of a game.
    public void Put(bool away) { Know(); t = -1; gone = away ? Far : 0; transform.SetPositionAndRotation(home + way * gone, up); }
    public void Roll() { Know(); if (t >= 0) return; t = 0; Sound.At("float", key.TransformPoint(keyAt), 1); }
    void Update()
    {
        if (t < 0) return; float was = gone, u = Mathf.Clamp01(((t += Time.deltaTime) - Start) / (Long - Start));
        // The spring jerks it off, then runs down tooth by tooth
        float s = u < .18f ? u * u / .36f : u - .09f - (u - .18f) * (u - .18f) * .5f; gone = u < 1 ? Mathf.Max(was, Far * s / (.91f - .82f * .82f * .5f) + Mathf.Sin(t * 21) * .005f * (1 - u)) : Far;
        float since = t - Start, rock = since < 0 ? Mathf.Sin(t * 46) * .12f * t / Start : Mathf.Sin(since * 7.3f) * .45f * Mathf.Exp(-since * .9f) + (u < 1 ? 0 : Mathf.Sin((t - Long) * 8) * .3f * Mathf.Exp(-(t - Long) * 2.6f)); var turn = Quaternion.AngleAxis(rock, axis);
        transform.SetPositionAndRotation(mid + way * gone + turn * (home - mid), turn * up); key.RotateAround(key.TransformPoint(keyAt), axis, (gone - was) * 190);
        if (u > 0 && u < 1 && (puff -= Time.deltaTime) < 0) { puff = .2f; FX.Puff(mid + way * (gone + (Random.value < .5f ? -2.3f : 2.3f)) + axis * Random.Range(-1f, 1f) + Vector3.up * .06f, FX.Dust, 3, 1); }
        if (t > Long + 2.5f) Put(true);
    }
}
