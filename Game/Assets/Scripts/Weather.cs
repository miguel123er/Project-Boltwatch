using UnityEngine;

/// The storm over the city: wind in everything that hangs, patches of light that wander over the ground, mist, leaves, and far lightning with its thunder a few seconds behind.
public class Weather : MonoBehaviour
{
    float wind, patches, next = 9, flash = 9, leaf, mist, thunder = -1; float turn; static readonly Vector3 way = new Vector3(.83f, 0, .55f);
    /// How much brighter the flash makes everything right now: 0 most of the time.
    public float Flash { get; private set; }

    public void Tick(Room r, Vector3 hero, float dt)
    {
        if (r == null) return; bool open = r.outside, sky = open || r.name == "Hall" || r.name == "Way"; float to = open ? 1 : r.name == "Way" ? .6f : r.name == "Hall" ? .35f : r.name == "Stairs" ? .2f : .05f; wind = Mathf.MoveTowards(wind, to, dt * .6f); patches = Mathf.MoveTowards(patches, open ? 1 : 0, dt * .8f);
        float gust = .75f + .25f * Mathf.Sin(Time.time * .5f) + .25f * Mathf.Sin(Time.time * .21f + 1); Shader.SetGlobalVector("_Wind", new Vector4(way.x, way.z, wind * gust, patches)); Sound.Wind(open ? .5f : to * .32f);
        // Lightning, never closer than the horizon
        flash += dt; if (sky && Options.Flashes && (next -= dt) < 0) { next = Random.Range(13f, 34f); flash = 0; turn = Random.Range(-1.3f, 1.5f); thunder = Random.Range(2.2f, 4.8f); }
        float e = flash > 3 ? 0 : Mathf.Exp(-flash * 7) * Mathf.Clamp01(flash * 22) + (flash > .34f ? .75f * Mathf.Exp(-(flash - .34f) * 5) * Mathf.Clamp01((flash - .34f) * 22) : 0); Shader.SetGlobalVector("_Bolt", new Vector4(turn, e, 0, 0)); Flash = sky ? e * (open ? .55f : .22f) : 0;
        if (thunder > 0 && (thunder -= dt) <= 0) Sound.Far("thunder" + Random.Range(0, 2), open ? .55f : sky ? .3f : .12f, Random.Range(.85f, 1.05f));
        if (!open) return; var eye = Rig.Eye; float floor = hero.y;
        if ((leaf -= dt) < 0) { leaf = Random.Range(.08f, .35f) / gust; var c = Random.insideUnitCircle * 11; FX.Leaf(new Vector3(eye.x + c.x, floor + Random.Range(.2f, 4.5f), eye.z + c.y) + Rig.Ahead * 6 - way * 5, way * Random.Range(1.6f, 3.6f) * gust + Random.insideUnitSphere * .7f); }
        if ((mist -= dt) < 0) { mist = .55f; var c = Random.insideUnitCircle * 20; var at = new Vector3(eye.x + c.x, floor + Random.Range(.5f, 1.4f), eye.z + c.y) + Rig.Ahead * 9; at.y = floor + Random.Range(.5f, 1.4f); if ((at - eye).sqrMagnitude > 36) FX.Mist(at, way * Random.Range(.35f, .8f)); }
    }
}
