using System.Collections.Generic;
using UnityEngine;

/// A gate of two leaves that stays shut until the save holds a certain word. Then its lock is gone and the leaves swing away; in a game where it was opened before, it stands open from the start.
public class Gates : MonoBehaviour
{
    public string key; public Transform[] leaves = new Transform[2]; public GameObject bolt; public Collider solid; /* where the leaves go */ public Vector3 away; public float wide = 82;
    static readonly List<Gates> all = new List<Gates>(); Game game; readonly Vector3[] home = new Vector3[2], hinge = new Vector3[2]; readonly Quaternion[] turn = new Quaternion[2]; readonly float[] sign = new float[2]; readonly BoxCollider[] body = new BoxCollider[2]; float at; bool open, done = true;

    void Awake()
    {
        all.Add(this); var r = new Bounds[2]; for (int i = 0; i < 2; i++) r[i] = leaves[i].GetComponent<Renderer>().bounds; var mid = (r[0].center + r[1].center) / 2;
        for (int i = 0; i < 2; i++)
        {
            home[i] = leaves[i].position; turn[i] = leaves[i].rotation; var side = r[i].center - mid; side.y = 0; bool z = Mathf.Abs(side.z) > Mathf.Abs(side.x); hinge[i] = r[i].center + (z ? Vector3.forward * (Mathf.Sign(side.z) * r[i].extents.z) : Vector3.right * (Mathf.Sign(side.x) * r[i].extents.x));
            sign[i] = Vector3.Dot(Quaternion.AngleAxis(90, Vector3.up) * (r[i].center - hinge[i]), away) > 0 ? 1 : -1; body[i] = leaves[i].gameObject.AddComponent<BoxCollider>(); body[i].enabled = false; leaves[i].gameObject.layer = solid.gameObject.layer;
        }
    }
    void OnDestroy() => all.Remove(this);

    /// A game begins or goes on: every gate stands the way the save left it, without a sound.
    public static void Set() { foreach (var g in all) { g.open = Save.Now.Has(g.key); g.at = g.open ? 1 : 0; g.Swing(); g.Finish(); } }

    void Update()
    {
        if (!game) game = GetComponentInParent<Game>() ?? FindAnyObjectByType<Game>(); if (!game || !game.story) return;
        if (!open && Save.Now.Has(key)) { open = true; done = false; if (bolt) bolt.SetActive(false); Sound.At("gate", solid.bounds.center, .9f, 1.1f); Sound.At("knock_metal", solid.bounds.center, .7f); }
        if (done) return; at = Mathf.MoveTowards(at, 1, Mathf.Min(Time.deltaTime, .05f) / 2.4f); Swing(); if (at >= 1) { Finish(); Sound.At("knock_metal", hinge[0], .6f, .8f); }
    }
    void Swing() { float e = Mathf.SmoothStep(0, 1, at); for (int i = 0; i < 2; i++) { leaves[i].SetPositionAndRotation(home[i], turn[i]); leaves[i].RotateAround(hinge[i], Vector3.up, wide * sign[i] * e); } if (at > .55f) solid.enabled = false; }
    /// Open leaves are as solid as shut ones, but only once they stand still: a moving one would push the hero about.
    void Finish() { done = true; solid.enabled = !open; if (bolt) bolt.SetActive(!open); foreach (var b in body) b.enabled = open; }
}
