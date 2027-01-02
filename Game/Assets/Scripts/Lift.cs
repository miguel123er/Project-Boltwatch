using UnityEngine;

/// The iron lift between Cathedral Heights and the street gate. It waits upstairs until somebody has come up on foot and rides it down; from then on it can be called from both ends.
public class Lift : MonoBehaviour
{
    public Game game; public Transform cab; public Transform[] gates; public Spot lever; public Spot[] calls; public BoxCollider[] doors; public float top, bottom;
    const float Speed = 2.4f; float y, v, to, wait; bool going, set, aboard; readonly float[] shut = new float[2], open = new float[2];
    /// Is the cabin upstairs, or on its way there?
    public bool Up => to > (top + bottom) / 2;
    bool Free => Save.Now != null && Save.Now.Has("Lift");

    void Awake() { game.lift = this; for (int i = 0; i < 2; i++) shut[i] = gates[i].position.y; y = to = top; }

    /// Waits where it is of use: upstairs for whoever clocked in on the ledge, downstairs for everybody else.
    public void Set() { set = true; going = false; v = 0; y = to = !Free || Save.Now.place == 4 ? top : bottom; for (int i = 0; i < 2; i++) { open[i] = Here(i) ? 1 : 0; Gate(i); } cab.position = new Vector3(cab.position.x, y, cab.position.z); foreach (var d in doors) d.enabled = false; }
    bool Here(int i) => !going && Mathf.Abs(y - (i == 0 ? bottom : top)) < .01f;
    void Gate(int i) { var p = gates[i].position; p.y = shut[i] + 2.15f * Mathf.SmoothStep(0, 1, open[i]); gates[i].position = p; }

    public void Use(Spot s)
    {
        if (going) return;
        if (s != lever && !Free) { Sound.At("clank", s.transform.position + Vector3.up, .5f, 1.4f); game.Say("Nobody answers the bell. The lift is waiting upstairs.", 5); return; }
        if (s == lever && !Free) { Save.Now.Add("Lift"); Save.Write(); game.Say("From now on the lift comes when you call it.", 5); Stats.Journey("lift", game); }
        to = Up ? bottom : top; going = true; wait = .9f; Sound.At("ratchet", cab.position + Vector3.up, .7f, .8f); Sound.At("gate", cab.position + Vector3.up * 2, .5f, 1.3f);
    }

    /// Stands the hero in the cabin?
    bool In(Vector3 p) { p -= cab.position; return Mathf.Abs(p.x) < 1.3f && Mathf.Abs(p.z) < 1.42f && p.y > -.5f && p.y < 2.2f; }

    void Update()
    {
        if (Save.Now == null || Time.timeScale == 0) return; if (!set) Set(); float dt = Mathf.Min(Time.deltaTime, .05f); var h = game.hero;
        for (int i = 0; i < 2; i++) { float o = Mathf.MoveTowards(open[i], Here(i) ? 1 : 0, dt * 1.4f); if (o != open[i]) { open[i] = o; Gate(i); if (o == 0 || o == 1) Sound.At("plate", gates[i].position, .35f, 1.5f); } calls[i].done = Here(i) || going; }
        lever.done = going; if (!going) return;
        // the cabin is closed as soon as it has been sent off, so nobody steps out on the way
        aboard = In(h.Pos); foreach (var d in doors) d.enabled = aboard; if ((wait -= dt) > 0) return;
        float left = to - y, goal = Mathf.Sign(left) * Mathf.Min(Speed, Mathf.Sqrt(2 * 1.6f * Mathf.Abs(left)) + .05f); v = Mathf.MoveTowards(v, goal, 2.2f * dt); float step = v * dt; if (Mathf.Abs(step) >= Mathf.Abs(left)) step = left;
        if (Mathf.FloorToInt(y / 1.667f) != Mathf.FloorToInt((y + step) / 1.667f)) Sound.At("clank", cab.position + Vector3.up * 2.4f, .35f, .7f);
        if (aboard && step > 0) h.Carry(Vector3.up * step); y += step; cab.position = new Vector3(cab.position.x, y, cab.position.z); Physics.SyncTransforms(); if (aboard) h.Carry(Vector3.up * (Mathf.Min(step, 0) - .03f));
        if (y != to) return; going = false; v = 0; foreach (var d in doors) d.enabled = false; Sound.At("slam", cab.position, .5f, 1.2f); if (aboard) game.rig.Shake(.15f);
    }
}
