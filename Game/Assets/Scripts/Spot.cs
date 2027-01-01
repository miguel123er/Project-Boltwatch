using UnityEngine;

/// Something the hero can use: a note, a bolted hatch, a city bolt, a radio or a punch clock.
public class Spot : MonoBehaviour
{
    public string kind, title; [TextArea] public string text; public GameObject thing; public float reach = 1.7f; [HideInInspector] public AudioSource voice; [HideInInspector] public bool done;
    float blink;
    /// A city bolt catches the light now and then, so a careful eye finds it.
    void Update() { if (kind != "bolt" || done || !thing || (blink -= Time.deltaTime) > 0) return; blink = Random.Range(1.6f, 2.6f); FX.Glint(thing.GetComponent<Renderer>().bounds.center + Vector3.up * .12f); }
    public bool Near(Vector3 p, Vector3 look, out float d)
    {
        var v = transform.position - p; float up = v.y; v.y = 0; d = v.magnitude; if (done || d > reach || Mathf.Abs(up) > 2) return false; d += Vector3.Angle(look, v) / 180; return d < .7f || Vector3.Angle(look, v) < 100;
    }
}
