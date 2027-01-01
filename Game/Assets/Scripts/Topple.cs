using UnityEngine;

/// A heavy plate that has lost its bolt: tips over its lower edge, hits the floor and rocks once.
public class Topple : MonoBehaviour
{
    Vector3 edge, axis; float angle, speed = 22; int knocks;
    public void Fall(Vector3 way)
    {
        foreach (var c in GetComponentsInChildren<Collider>()) c.enabled = false; var b = GetComponentInChildren<Renderer>().bounds; way.y = 0; way.Normalize(); axis = Vector3.Cross(Vector3.up, way); edge = new Vector3(b.center.x, b.min.y, b.center.z) + way * .06f;
    }
    void Update()
    {
        float dt = Mathf.Min(Time.deltaTime, .05f); speed += dt * (40 + 430 * Mathf.Sin(Mathf.Min(angle, 90) * Mathf.Deg2Rad)); float step = Mathf.Min(speed * dt, 89 - angle); transform.RotateAround(edge, axis, step); angle += step;
        if (angle < 88.9f || speed < 0) return; Sound.At("slam", transform.position, knocks == 0 ? .9f : .3f, .9f); if (knocks == 0) for (int i = 0; i < 4; i++) FX.Puff(edge + Vector3.Cross(axis, Vector3.up) * (i * .7f), FX.Dust, 10, 2); speed = -48; if (++knocks > 2) enabled = false;
    }
}
