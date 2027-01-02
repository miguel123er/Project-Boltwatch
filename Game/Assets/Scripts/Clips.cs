using System;
using System.Collections.Generic;
using UnityEngine;

/// Timing for one movement, written by the art tool next to the animation itself so the two never drift apart.
[Serializable]
public class Clip
{
    public string name; public float length; public bool loop, left;
    public float[] active = { }, move = { }, iframes = { }, heaves = { }, hits = { };
    public float impact = -1, free = -1, cancel = -1, pop = -1, heal = -1, speed;
    public float Free => free > 0 ? free : length;
    /// Times at which a new blow of the same movement begins: see Hero.
    public bool Hot(float t) => active != null && active.Length == 2 && t >= active[0] && t <= active[1];
    public bool Safe(float t) => iframes != null && iframes.Length == 2 && t >= iframes[0] && t <= iframes[1];
}

[Serializable]
public class ClipSet
{
    public Clip[] clips;
    Dictionary<string, Clip> map;
    public static ClipSet Load(TextAsset a) { var s = JsonUtility.FromJson<ClipSet>(a.text); s.map = new Dictionary<string, Clip>(); foreach (var c in s.clips) s.map[c.name] = c; return s; }
    public Clip this[string n] => map[n];
    public bool Has(string n) => map.ContainsKey(n);
}
