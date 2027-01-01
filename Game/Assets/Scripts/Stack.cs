using System.Collections.Generic;
using UnityEngine;

/// A stack of paving stones. The Mason can be baited into it: its hammer wedges, or its charge ends there. Each stack breaks once.
public class Stack : MonoBehaviour
{
    static readonly List<Stack> all = new List<Stack>();
    public GameObject whole, broken; public Collider edge;
    void OnEnable() => all.Add(this);
    void OnDisable() => all.Remove(this);
    void Start() => broken.SetActive(false);

    public static Stack Near(Vector3 p, float reach)
    {
        foreach (var s in all) { if (!s.whole.activeSelf) continue; var d = s.transform.position - p; d.y = 0; if (d.magnitude < reach) return s; }
        return null;
    }

    public void Break(Vector3 way)
    {
        whole.SetActive(false); edge.enabled = false; broken.SetActive(true); var p = transform.position; Sound.At("crack", p, 1);
        for (int i = 0; i < 4; i++) { var q = p + Vector3.up * (.15f + .2f * i) + way * .2f * i; FX.Puff(q, FX.Dust, 12, 3); FX.Chips(q, 14); }
    }
}
