using UnityEngine;

/// The iron gate in the north of the square. It opens when the boss of the harbor is down; without that boss in the game, when the Grand Marshal is.
public class StreetGate : MonoBehaviour
{
    public Game game; readonly Transform[] leaf = new Transform[2]; readonly Vector3[] hinge = new Vector3[2], at = new Vector3[2]; readonly Quaternion[] turn = new Quaternion[2]; GameObject solid, padlock; float open; bool ready; string key;
    void Start()
    {
        for (int i = 0; i < 2; i++) { var g = GameObject.Find("CathedralStreet_" + i); if (!g) { Debug.LogWarning("The gate to Cathedral Street is missing"); enabled = false; return; } leaf[i] = g.transform; at[i] = g.transform.position; turn[i] = g.transform.rotation; var b = g.GetComponentInChildren<Renderer>().bounds; float s = Mathf.Sign(b.center.x); hinge[i] = new Vector3(b.center.x + s * b.extents.x, 0, b.center.z); g.layer = 6; var c = g.AddComponent<BoxCollider>(); c.enabled = false; }
        padlock = GameObject.Find("CathedralStreet_lock"); foreach (var m in FindObjectsByType<MeshCollider>(FindObjectsInactive.Include, FindObjectsSortMode.None)) if (m.name.StartsWith("COL_cathedralstreet")) solid = m.gameObject;
        key = "Marshal"; foreach (var p in game.robots) if (p && p.GetType().Name == "Stevedore") key = "Stevedore"; ready = true;
    }
    void Update()
    {
        if (!ready || Save.Now == null) return; bool go = Save.Now.Has(key); float was = open;
        if (!go) open = 0; else if (Save.Now.Has("Cathedral Street")) open = Mathf.MoveTowards(open, 1, open == 0 && Time.timeSinceLevelLoad < 2 ? 1 : Time.deltaTime * .5f);
        else if ((game.hero.Pos - new Vector3(0, 3.3f, 83)).sqrMagnitude < 13 * 13) { Save.Now.Add("Cathedral Street"); Sound.At("gate", new Vector3(0, 5, 83), .9f, .9f); Sound.At("clank", new Vector3(0, 4.7f, 83), .8f); game.Say("The gate to Cathedral Street is open.", 5); }
        if (padlock && padlock.activeSelf != (open == 0)) padlock.SetActive(open == 0); if (open == was) return; float a = 96 * Mathf.SmoothStep(0, 1, open);
        for (int i = 0; i < 2; i++) { leaf[i].SetPositionAndRotation(at[i], turn[i]); leaf[i].RotateAround(hinge[i], Vector3.up, a * (hinge[i].x > 0 ? 1 : -1)); leaf[i].GetComponent<BoxCollider>().enabled = open == 1; } if (solid) solid.SetActive(open < .7f);
    }
}
