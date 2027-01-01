using UnityEngine;

/// A wall lamp on its last legs.
public class Flicker : MonoBehaviour
{
    public Light lamp; public Renderer tube; MaterialPropertyBlock block; float full, wait; bool on = true;
    void Start() => full = lamp.intensity;
    void Update()
    {
        wait -= Time.deltaTime; if (wait < 0) { on = !on; wait = on ? Random.Range(.05f, Random.value < .3f ? 3.5f : .3f) : Random.Range(.03f, .22f); } lamp.intensity = Mathf.MoveTowards(lamp.intensity, on ? full : full * .12f, Time.deltaTime * full * 22);
        if (block == null) block = new MaterialPropertyBlock(); block.SetColor("_Emission", new Color(.68f, .86f, .79f) * (lamp.intensity / full)); tube.SetPropertyBlock(block);
    }
}
