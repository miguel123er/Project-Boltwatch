using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

/// Turns Humanoid movements from a bought pack into plain clips for our hero's own skeleton.
/// It lives in the separate fitting project (Packs/FitTest/Assets/Editor), never in the game, and holds no pack content.
/// HeroT.fbx is our hero in a T-pose with a Humanoid avatar; Hero.fbx is the one the game uses. Both have the same bones and bone axes.
public static class PackBake
{
    const string Dummy = P + "Models/HumanM_Model.fbx", Own = "Assets/Own/Hero.fbx", T = "Assets/Own/HeroT.fbx", P = "Assets/Kevin Iglesias/Human Animations/", M = P + "Animations/Male/", Out = "Assets/Baked/", Game = "../../Game/Assets/Packs/Hero/", Timing = "../../Game/Assets/Art/Characters/HeroClips.json";
    const float Rate = 60, Gap = .20f;
    enum Arms { Clip, Hold, Free } // both hands from the clip, the pack's grip pose laid over the arms, or the wrench only in the right hand
    class Job { public string name, pack, rm, own, like; public Arms arms; public bool game, loop, attack, fall, flask; public Vector3 speed; public float shift, length, sway; public float[] warp; public bool still, clear; public string timing, pack2; public float[] warp2; public Vector2 join, settle, hop; }
    /// Our own timing rules the fight: the pack's seconds are bent onto ours through these pairs (pack, ours, pack, ours, ...), smoothly and never backwards.
    static Job Ours(string n, string pack, Arms a, params float[] warp) { var j = Look(n, pack, a); j.game = true; j.warp = warp; j.timing = System.Text.RegularExpressions.Regex.Match(File.ReadAllText(Timing), "\\{[^{}]*\"name\": \"" + n + "\"[^{}]*\\}").Value; var c = JsonUtility.FromJson<Head>(j.timing); j.length = c.length; j.loop = c.loop; return j; }
    [Serializable] class Head { public string name; public float length; public bool loop; }
    static float Pack(Job j, float t, bool second = false)
    {
        if (j.sway > 0) return j.warp[0] + j.sway * Mathf.Sin(2 * Mathf.PI * t / j.length); var w = second ? j.warp2 : j.warp; int m = w.Length / 2; var y = new float[m]; var x = new float[m]; for (int i = 0; i < m; i++) { y[i] = w[2 * i]; x[i] = w[2 * i + 1]; } if (t >= x[m - 1]) return y[m - 1]; if (t <= x[0]) return y[0];
        var d = new float[m - 1]; for (int i = 0; i < m - 1; i++) d[i] = (y[i + 1] - y[i]) / (x[i + 1] - x[i]); var s = new float[m]; s[0] = d[0]; s[m - 1] = d[m - 2];
        for (int i = 1; i < m - 1; i++) { if (d[i - 1] * d[i] <= 0) { s[i] = 0; continue; } float h0 = x[i] - x[i - 1], h1 = x[i + 1] - x[i], a = 2 * h1 + h0, b = h1 + 2 * h0; s[i] = (a + b) / (a / d[i - 1] + b / d[i]); }
        int k = 0; while (t > x[k + 1]) k++; float h = x[k + 1] - x[k], u = (t - x[k]) / h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * y[k] + (u3 - 2 * u2 + u) * h * s[k] + (3 * u2 - 2 * u3) * y[k + 1] + (u3 - u2) * h * s[k + 1];
    }
    static IEnumerable<Job> Fight()
    {
        Job A(Job j) { j.attack = true; return j; }
        const string Two = "2H/HumanM@Attack2H0"; yield return A(Ours("light1", Two + 1, Arms.Clip, .05f, 0, .40f, .19f, .55f, .31f, .66f, .40f, 1.00f, .55f, 1.45f, .84f)); yield return A(Ours("light3", Two + 3, Arms.Clip, 0, 0, .17f, .27f, .23f, .35f, .30f, .42f, .36f, .49f, .68f, .72f, 1.43f, 1.10f));
        yield return Ours("heavy_charge", Two + 2, Arms.Clip, 0, 0, .35f, .25f, .52f, .45f, .58f, .55f); var hold = Ours("heavy_hold", Two + 2, Arms.Clip, .58f, 0); hold.sway = .015f; yield return hold; yield return A(Ours("heavy", Two + 2, Arms.Clip, .58f, 0, .63f, .12f, .72f, .24f, .80f, .31f, 1.04f, .70f, 1.47f, 1.30f));
        yield return Ours("hit", "HumanM@CombatDamage01", Arms.Hold, .06f, 0, .33f, .12f, .56f, .34f, 1.00f, .62f); yield return Ours("guard_break", "HumanM@CombatDamage02", Arms.Hold, .08f, 0, .36f, .18f, .59f, .62f, 1.07f, 1.15f);
        var back = Ours("backstep", "HumanM@Dodge01", Arms.Hold, .08f, 0, .30f, .14f, .47f, .26f, .71f, .38f, 1.07f, .50f); back.still = true; back.hop = new Vector2(.04f, .30f); yield return back; var fall = Ours("death", "HumanM@CombatDeath04", Arms.Free, 0, 0, .61f, .80f, 1.06f, 1.28f, 1.37f, 1.60f, 1.37f, 2.60f); fall.fall = fall.clear = true; yield return fall;
        var roll = Ours("roll", "", Arms.Free, .03f, 0, .14f, .09f, .30f, .20f, .45f, .31f, .62f, .43f, .80f, .62f, .90f, .78f); roll.pack = "Movement/HumanM@Roll01"; roll.fall = roll.clear = roll.still = true; roll.settle = new Vector2(.60f, .78f); yield return roll;
        var down = Ours("knockdown", "HumanM@Knockdown01 - Fall", Arms.Free, 0, 0, .52f, .42f, .62f, .50f, .93f, .78f); down.pack2 = "Combat/HumanM@Knockdown01 - StandUp"; down.warp2 = new[] { 0, .90f, .87f, 1.60f, 1.17f, 1.90f }; down.join = new Vector2(.78f, .90f); down.fall = down.clear = down.still = true; down.settle = new Vector2(1.62f, 1.90f); yield return down;
    }
    static Job Move(string n, string dir, string clip) => new Job { name = n, pack = $"Movement/{dir}/HumanM@{clip}", rm = $"Movement/{dir}/RootMotion/HumanM@{clip} [RM]", arms = Arms.Hold, game = true, loop = true };
    static Job Look(string n, string pack, Arms a, bool loop = false) => new Job { name = n, pack = "Combat/" + pack, arms = a, loop = loop };

    static IEnumerable<Job> Jobs()
    {
        yield return new Job { name = "idle", pack = "Combat/2H/HumanM@CombatIdle2H01", game = true, loop = true };
        var ends = new[] { ("_left", "Left"), ("_right", "Right"), ("_fl", "ForwardLeft"), ("_fr", "ForwardRight"), ("_bl", "BackwardLeft"), ("_br", "BackwardRight") };
        // straight back starts on the other foot than every other direction; half a loop later the legs agree and can be blended
        Job Half(Job j) { j.shift = .5f; return j; }
        yield return Move("walk", "Walk", "Walk01_Forward"); yield return Half(Move("walk_back", "Walk", "Walk01_Backward")); foreach (var (e, d) in ends) yield return Move("walk" + e, "Strafe/StrafeWalk", "StrafeWalk01_" + d);
        yield return Move("jog", "Run", "Run01_Forward"); yield return Half(Move("jog_back", "Run", "Run01_Backward")); foreach (var (e, d) in ends) yield return Move("jog" + e, "Strafe/StrafeRun", "StrafeRun01_" + d);
        yield return Move("run", "Run", "Run01_Forward"); yield return Move("sprint", "Sprint", "Sprint01_Forward");
        for (int i = 1; i <= 4; i++) { var a = Look("attack2h0" + i, "2H/HumanM@Attack2H0" + i, Arms.Clip); a.attack = true; yield return a; }
        yield return Look("dodge01", "HumanM@Dodge01", Arms.Hold); yield return Look("damage01", "HumanM@CombatDamage01", Arms.Hold); yield return Look("damage02", "HumanM@CombatDamage02", Arms.Hold); yield return Look("stun01", "HumanM@Stun01", Arms.Free, true);
        yield return Look("parry2h_loop", "2H/HumanM@Parry2H01 - Loop", Arms.Clip, true); yield return Look("parry2h_hit", "2H/HumanM@Parry2H01 - Hit", Arms.Clip);
        for (int i = 1; i <= 4; i++) { var a = Look("death0" + i, "HumanM@CombatDeath0" + i, Arms.Free); a.fall = true; yield return a; }
        foreach (var d in new[] { "Left", "Right" }) yield return new Job { name = "turn_" + d.ToLower(), pack = "Movement/Turn/HumanM@Turn01_" + d, arms = Arms.Hold, loop = true };
    }

    /// The second pack beside our own movements: nothing of this goes into the game.
    static IEnumerable<Job> Beside()
    {
        foreach (var (n, a) in new[] { ("roll01", Arms.Free), ("roll01_grip", Arms.Hold) }) yield return new Job { name = n, pack = "Movement/HumanM@Roll01", rm = "Movement/HumanM@Roll01 [RM]", arms = a, fall = true };
        yield return new Job { name = "own_roll", own = "roll" };
        foreach (var k in new[] { "Fall", "Ground", "StandUp" }) yield return new Job { name = "knockdown_" + k.ToLower(), pack = "Combat/HumanM@Knockdown01 - " + k, arms = Arms.Free, fall = true, loop = k == "Ground" };
        yield return new Job { name = "own_knockdown", own = "knockdown" };
        yield return new Job { name = "drink01", pack = "Misc/Drink/HumanM@Drink01_L", arms = Arms.Free, flask = true }; yield return new Job { name = "own_heal", own = "heal", flask = true };
        foreach (var (n, c) in new[] { ("walk", "Walk01"), ("run", "Run01"), ("sprint", "Sprint01") }) yield return new Job { name = "basic_" + n, pack = $"Assets/Basic/HumanM@{c}_Forward", rm = $"Assets/Basic/HumanM@{c}_Forward [RM]", arms = Arms.Hold, loop = true, like = n };
    }
    static string Where(string path) => (path.StartsWith("Assets/") ? path : M + path) + ".fbx";

    class Body
    {
        public GameObject g; public Animator an; public Dictionary<string, Transform> b = new Dictionary<string, Transform>(); public Transform weapon, hL; public Transform[] bones; public SkinnedMeshRenderer[] skins;
        public Body(string path)
        {
            g = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(path)); an = g.GetComponent<Animator>(); if (!an) an = g.AddComponent<Animator>(); an.applyRootMotion = false; an.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            foreach (var t in g.GetComponentsInChildren<Transform>()) b[t.name] = t; weapon = b["weapon"]; hL = b["hand.L"]; bones = b["pelvis"].GetComponentsInChildren<Transform>().Where(t => !t.name.StartsWith("tail")).ToArray();
            skins = g.GetComponentsInChildren<SkinnedMeshRenderer>(); foreach (var s in skins) { s.sharedMaterials = s.sharedMaterials.Select(m => Mat(m.name)).ToArray(); s.updateWhenOffscreen = true; s.forceMatrixRecalculationPerRender = true; if (s.name == "Flask") s.enabled = false; }
        }
    }
    class Player
    {
        PlayableGraph graph; AnimationClipPlayable play, next; AnimationMixerPlayable both; public AnimationClip clip;
        public Player(Animator an, AnimationClip c, AnimationClip hold = null, AvatarMask mask = null, AnimationClip c2 = null)
        {
            clip = c; graph = PlayableGraph.Create("bake"); graph.SetTimeUpdateMode(DirectorUpdateMode.Manual); play = AnimationClipPlayable.Create(graph, c); play.SetApplyFootIK(c.isHumanMotion); var o = AnimationPlayableOutput.Create(graph, "o", an);
            if (c2) { both = AnimationMixerPlayable.Create(graph, 2); next = AnimationClipPlayable.Create(graph, c2); next.SetApplyFootIK(c2.isHumanMotion); graph.Connect(play, 0, both, 0); graph.Connect(next, 0, both, 1); o.SetSourcePlayable(both); } else if (hold) { var mix = AnimationLayerMixerPlayable.Create(graph, 2); graph.Connect(play, 0, mix, 0); graph.Connect(AnimationClipPlayable.Create(graph, hold), 0, mix, 1); mix.SetInputWeight(0, 1); mix.SetInputWeight(1, 1); mix.SetLayerMaskFromAvatarMask(1, mask); o.SetSourcePlayable(mix); } else o.SetSourcePlayable(play); graph.Play();
        }
        public void At(float t) { play.SetTime(t); play.SetTime(t); graph.Evaluate(0); }
        /// The first clip at t fades into the second at t2; w is the second one's share.
        public void At(float t, float t2, float w) { both.SetInputWeight(0, 1 - w); both.SetInputWeight(1, w); play.SetTime(t); play.SetTime(t); next.SetTime(t2); next.SetTime(t2); graph.Evaluate(0); }
        public void Step(float dt) => graph.Evaluate(dt);
        public void End() => graph.Destroy();
    }
    /// The pack moves its own weapon inside the hand. Its mannequin plays the same clip and tells how the weapon is turned in the grip.
    class Mannequin
    {
        readonly GameObject g; readonly Animator an; readonly Transform hand, prop; readonly Quaternion handT, propT; Player p;
        public Mannequin() { g = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Dummy)); an = g.GetComponent<Animator>(); an.applyRootMotion = false; an.cullingMode = AnimatorCullingMode.AlwaysAnimate; hand = an.GetBoneTransform(HumanBodyBones.RightHand); prop = hand.Find("B-handProp.R"); handT = hand.rotation; propT = prop.rotation; foreach (var r in g.GetComponentsInChildren<Renderer>()) r.enabled = false; }
        public void Take(AnimationClip c, AnimationClip c2 = null) { p?.End(); p = new Player(an, c, null, null, c2); }
        /// Turn of the weapon away from its T-pose direction, seen from the T-pose.
        public Quaternion At(float t, float t2, float w) { p.At(t, t2, w); return Turn(); }
        public Quaternion At(float t) { p.At(t); return Turn(); }
        Quaternion Turn() { return handT * Quaternion.Inverse(hand.rotation) * prop.rotation * Quaternion.Inverse(propT); }
    }

    static AnimationClip Load(string path) { var c = AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>().FirstOrDefault(x => !x.name.StartsWith("__")); if (!c) throw new Exception("no clip " + path); return c; }
    static string S(float v) => v.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture);

    /// Bends shoulder and elbow so the hand lands on the target, keeping the elbow on the side the movement had it.
    static void Reach(Transform up, Transform fore, Transform hand, Vector3 to, Quaternion rot)
    {
        float l1 = Vector3.Distance(up.position, fore.position), l2 = Vector3.Distance(fore.position, hand.position), d = Mathf.Clamp(Vector3.Distance(up.position, to), Mathf.Abs(l1 - l2) + .001f, (l1 + l2) * .999f);
        var n = Vector3.Cross(fore.position - up.position, hand.position - fore.position).normalized; if (n.sqrMagnitude < .5f) n = Vector3.up;
        float want = 180 - Mathf.Acos((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2)) * Mathf.Rad2Deg, has = Vector3.Angle(fore.position - up.position, hand.position - fore.position);
        fore.rotation = Quaternion.AngleAxis(want - has, n) * fore.rotation; up.rotation = Quaternion.FromToRotation(hand.position - up.position, to - up.position) * up.rotation; hand.rotation = rot;
    }

    static Dictionary<string, Quaternion> restR; static Dictionary<string, Vector3> restP;
    static float Ease(Vector2 span, float t) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(span.x, span.y, t));

    /// Keeps head, handle and butt of the wrench at least 2 cm above the floor: it turns in the right hand, as little as possible and spread over neighbouring frames.
    static string Clear(Body o, int n, Action<int> pose, Action<int, Quaternion, Vector3> set, float len)
    {
        const float Floor = .028f, Aim = .031f; var all = new List<Vector3>(); foreach (var s in o.skins) { int b = Array.IndexOf(s.bones, o.weapon); if (b < 0 || !s.enabled) continue; var v = s.sharedMesh.vertices; var w = s.sharedMesh.boneWeights; for (int k = 0; k < v.Length; k++) if (w[k].boneIndex0 == b) all.Add(s.sharedMesh.bindposes[b].MultiplyPoint3x4(v[k])); }
        var rnd = new System.Random(1); var few = new HashSet<Vector3>(); for (int i = 0; i < 5000; i++) { var d = new Vector3((float)rnd.NextDouble() - .5f, (float)rnd.NextDouble() - .5f, (float)rnd.NextDouble() - .5f); Vector3 best = default; float top = -9; foreach (var q in all) { float y = Vector3.Dot(q, d); if (y > top) { top = y; best = q; } } few.Add(best); }
        var pts = few.ToArray(); var at = new float[n + 1]; var world = new Quaternion[n + 1]; var hand = new Quaternion[n + 1]; var arm = new Vector3[n + 1][]; var turn = new Vector3[n + 1];
        for (int i = 0; i <= n; i++) { pose(i); at[i] = o.weapon.position.y; world[i] = o.weapon.rotation; hand[i] = o.weapon.parent.rotation; arm[i] = pts.Select(q => o.weapon.TransformPoint(q) - o.weapon.position).ToArray(); }
        Quaternion Q(Vector3 v) => Quaternion.AngleAxis(v.magnitude * Mathf.Rad2Deg, v.normalized); Vector3 V(Quaternion q) { if (q.w < 0) q = new Quaternion(-q.x, -q.y, -q.z, -q.w); q.ToAngleAxis(out float a, out var x); return a < .001f ? Vector3.zero : x * a * Mathf.Deg2Rad; }
        float Lowest(int i, Vector3 r, out Vector3 v) { var q = Q(r); float y = 9; v = default; foreach (var c in arm[i]) { var d = q * c; if (d.y < y) { y = d.y; v = d; } } return y + at[i]; }
        // every point that is too low pulls its own end up, so head and butt find the balance between them
        void Push(int i, float part) { var q = Q(turn[i]); Vector3 pull = default; float deep = 0, flat = 1; foreach (var c in arm[i]) { var d = q * c; float miss = Aim - d.y - at[i]; if (miss <= 0) continue; float f = Mathf.Max(new Vector3(d.x, 0, d.z).magnitude, .03f); pull += Vector3.Cross(d, Vector3.up) / f * miss; if (miss > deep) { deep = miss; flat = f; } } if (deep > 0 && pull.sqrMagnitude > 1e-12f) turn[i] = V(Quaternion.AngleAxis(Mathf.Min(deep / flat * part, .05f) * Mathf.Rad2Deg, pull.normalized) * q); }
        float before = Enumerable.Range(0, n + 1).Min(i => Lowest(i, Vector3.zero, out _));
        for (int k = 0; k < 3000; k++) { float soft = k < 2400 ? .5f : .5f * (3000 - k) / 600; var was = (Vector3[])turn.Clone(); for (int i = 0; i <= n; i++) { turn[i] = Vector3.Lerp(was[i], (was[Mathf.Max(i - 1, 0)] + was[Mathf.Min(i + 1, n)]) / 2, soft) * (1 - .01f * soft); Push(i, .5f); } }
        var low = Enumerable.Range(0, n + 1).Select(i => Lowest(i, turn[i], out _)).ToArray();
        // where the hand itself is nearly on the floor the handle rises a little inside it
        var up = new float[n + 1]; for (int i = 0; i <= n; i++) for (int k = -4; k <= 4; k++) up[i] = Mathf.Max(up[i], Mathf.Max(0, Floor + .001f - low[Mathf.Clamp(i + k, 0, n)]) * (.5f + .5f * Mathf.Cos(Mathf.PI * Mathf.Max(0, Mathf.Abs(k) - 1) / 4)));
        for (int i = 0; i <= n; i++) { low[i] += up[i]; pose(i); set(i, Quaternion.Inverse(hand[i]) * Q(turn[i]) * world[i], o.weapon.parent.InverseTransformPoint(o.weapon.position + Vector3.up * up[i])); }
        float own = Enumerable.Range(1, n).Max(i => Quaternion.Angle(world[i - 1], world[i])), final = Enumerable.Range(1, n).Max(i => Quaternion.Angle(Q(turn[i - 1]) * world[i - 1], Q(turn[i]) * world[i]));
        int worst = Array.IndexOf(low, low.Min()), most = Array.IndexOf(turn, turn.OrderByDescending(v => v.magnitude).First()); return $"\n    WRENCH lowest {before * 100:0.0} -> {low.Min() * 100:0.0} cm (at {S(len * worst / n)} s, grip {at[worst] * 100:0.0} cm high{(low.Min() < Floor ? ", TOO LOW" : "")}), turned in the hand at most {turn[most].magnitude * Mathf.Rad2Deg:0} degrees at {S(len * most / n)} s, every 0.05 s: {string.Join(" ", Enumerable.Range(0, n / 3 + 1).Select(i => (turn[i * 3].magnitude * Mathf.Rad2Deg).ToString("0")))}, biggest change in one frame {Enumerable.Range(1, n).Max(i => (turn[i] - turn[i - 1]).magnitude) * Mathf.Rad2Deg:0.0} (the wrench itself turns up to {own:0} a frame in the pack, {final:0} now), raised in the hand at most {up.Max() * 100:0.0} cm";
    }

    /// Do the finished clips still find every bone of the game's hero? Assets/Own/Hero.fbx has to be a fresh copy.
    public static void Paths()
    {
        var hero = new Body(Own); var all = new HashSet<string>(hero.bones.Select(t => AnimationUtility.CalculateTransformPath(t, hero.g.transform))); int files = 0, bad = 0;
        foreach (var f in Directory.GetFiles(Game, "*.anim").OrderBy(x => x)) { var n = Path.GetFileNameWithoutExtension(f); var c = AssetDatabase.LoadAssetAtPath<AnimationClip>(Out + n + ".anim"); bool same = c && File.ReadAllBytes(f).SequenceEqual(File.ReadAllBytes(Out + n + ".anim")); var has = c ? new HashSet<string>(AnimationUtility.GetCurveBindings(c).Select(b => b.path)) : new HashSet<string>(); var lost = has.Where(x => !hero.g.transform.Find(x)).ToArray(); var open = all.Where(x => !has.Contains(x)).ToArray(); files++; if (!same || lost.Length + open.Length > 0) { bad++; Debug.Log($"PATHS {n}: same file {same}, not in the hero: {string.Join(" ", lost)}, without movement: {string.Join(" ", open)}"); } }
        Debug.Log($"PATHS DONE {files} clips, {bad} with a problem, {all.Count} bones"); Meet(hero);
    }

    /// How far our own moves begin and end from the stance, in centimetres: hands, feet, and the wrench head.
    static void Meet(Body o)
    {
        var mesh = o.skins.Where(s => Array.IndexOf(s.bones, o.weapon) >= 0); Vector3 tip = default; foreach (var s in mesh) { int b = Array.IndexOf(s.bones, o.weapon); var v = s.sharedMesh.vertices; var w = s.sharedMesh.boneWeights; for (int k = 0; k < v.Length; k++) if (w[k].boneIndex0 == b) { var q = s.sharedMesh.bindposes[b].MultiplyPoint3x4(v[k]); if (q.magnitude > tip.magnitude) tip = q; } }
        Vector3[] At(AnimationClip c, float t) { var p = new Player(o.an, c); p.At(t); var r = new[] { o.b["hand.L"].position, o.b["hand.R"].position, o.b["foot.L"].position, o.b["foot.R"].position, o.weapon.TransformPoint(tip), o.b["pelvis"].position, o.b["head"].position }; p.End(); return r; }
        string Far(Vector3[] a, Vector3[] b) => string.Join(", ", new[] { "left hand", "right hand", "left foot", "right foot", "wrench head", "hips", "head" }.Select((x, i) => $"{x} {Vector3.Distance(a[i], b[i]) * 100:0.0}"));
        AnimationClip Mine(string n) => AssetDatabase.LoadAllAssetsAtPath(Own).OfType<AnimationClip>().First(x => x.name == n); AnimationClip Fit(string n) => AssetDatabase.LoadAssetAtPath<AnimationClip>(Out + n + ".anim");
        var idle = At(Fit("idle"), 0); foreach (var n in new[] { "light2", "counter", "block", "block_hit", "parry", "heal", "unbolt" }) { var c = Mine(n); Debug.Log($"MEET {n} begins {Far(At(c, 0), idle)} | ends {Far(At(c, c.length), idle)}"); }
        Debug.Log("MEET light1 at 0.45 s and light2 at 0 s: " + Far(At(Fit("light1"), .45f), At(Mine("light2"), 0))); foreach (var t in new[] { .43f, .5f, .82f }) Debug.Log($"MEET light2 at {S(t)} s and light3 at 0 s: " + Far(At(Mine("light2"), t), At(Fit("light3"), 0)));
        foreach (var n in new[] { "roll", "knockdown" }) { var c = Fit(n); Debug.Log($"MEET {n} begins {Far(At(c, 0), idle)} | ends {Far(At(c, c.length), idle)}"); }
    }

    /// Makes a step a real jump: the body flies an arc with the legs drawn up, and the knees give when it lands.
    static void Hop(Body o, Vector2 air, float t)
    {
        const float High = .11f, Draw = .05f, Give = .055f; float u = Mathf.InverseLerp(air.x, air.y, t), arc = Mathf.Sin(Mathf.PI * u), up = High * arc, draw = Draw * arc * arc; float k = Mathf.Clamp01((t - air.y) / .20f), give = Give * Mathf.Sin(Mathf.PI * Mathf.Pow(k, .6f));
        var feet = new[] { "L", "R" }.Select(s => (s, at: o.b["foot." + s].position, turn: o.b["foot." + s].rotation)).ToArray(); o.b["pelvis"].position += Vector3.up * (up - give);
        foreach (var f in feet) { var hip = o.b["thigh." + f.s]; var to = f.at + Vector3.up * up; to += (hip.position - to).normalized * draw; Reach(hip, o.b["shin." + f.s], o.b["foot." + f.s], to, f.turn); }
    }

    static Mesh body;
    /// Lowest points of the feet, of the whole body (the loose scarf does not count) and of the wrench, in metres above the floor.
    static (float feet, float all, float wrench) Low(Body o)
    {
        float f = 9, a = 9, w = 9; if (!body) body = new Mesh(); foreach (var s in o.skins)
        {
            if (!s.enabled) continue; s.BakeMesh(body, true); var v = body.vertices; var bw = s.sharedMesh.boneWeights; var kind = s.bones.Select(t => t == o.weapon ? 2 : t.name.StartsWith("tail") ? 3 : t.name.StartsWith("foot") ? 1 : 0).ToArray(); var m = s.transform.localToWorldMatrix;
            for (int k = 0; k < v.Length; k++) { float y = m.MultiplyPoint3x4(v[k]).y; int q = kind[bw[k].boneIndex0]; if (q == 2) w = Mathf.Min(w, y); else if (q != 3) { a = Mathf.Min(a, y); if (q == 1) f = Mathf.Min(f, y); } }
        }
        return (f, a, w);
    }

    public static void Run() => Bake(Jobs().Concat(Fight()), "bake/");
    public static void Compare() => Bake(Beside(), "beside/");
    static void Bake(IEnumerable<Job> jobs, string folder)
    {
        Directory.CreateDirectory(folder); Directory.CreateDirectory(Out); Directory.CreateDirectory(Game); var log = new StringBuilder(); var times = new StringBuilder(); var json = new List<string>(); Scene();
        var src = new Body(T); var hero = new Body(Own); var hold = Load(P + "Animations/Masked Poses/HumanM@WeaponHold2H01.fbx"); var mask = AssetDatabase.LoadAssetAtPath<AvatarMask>(P + "Models/Avatar Masks/Arms/Human Arms Mask.mask"); if (!mask) throw new Exception("no mask");
        // the grip, read from the T-pose: where the handle crosses the palm and which way it points; the left hand is its mirror image
        var handT = src.weapon.parent.rotation; var weaponT = src.weapon.rotation; var man = new Mannequin(); tpose = src.bones.ToDictionary(t => t.name, t => t.rotation); var head = Vector3.zero; float reach = 0;
        foreach (var s in src.skins) { int i = Array.IndexOf(s.bones, src.weapon); if (i < 0) continue; var v = s.sharedMesh.vertices; var w = s.sharedMesh.boneWeights; var bp = s.sharedMesh.bindposes[i]; for (int k = 0; k < v.Length; k++) if (w[k].boneIndex0 == i) { var q = bp.MultiplyPoint3x4(v[k]); if (q.magnitude > reach) { reach = q.magnitude; head = q; } } }
        var ax = new[] { Vector3.right, Vector3.up, Vector3.forward }.OrderByDescending(a => Mathf.Abs(Vector3.Dot(a, head))).First(); head = ax * Mathf.Sign(Vector3.Dot(ax, head));
        tip0 = head * reach; var at = src.weapon.position; at.x = -at.x; var palm = src.hL.InverseTransformPoint(at); var way = src.weapon.TransformDirection(head); way.x = -way.x; var gripL = src.hL.InverseTransformDirection(way); log.AppendLine($"T-pose: wrench head points {src.weapon.TransformDirection(head):0.00}, reach {reach:0.00} m");
        var paths = hero.bones.ToDictionary(t => t.name, t => AnimationUtility.CalculateTransformPath(t, hero.g.transform)); string[] moved = { "pelvis", "weapon" }; Vector3[] stance = null; cam.Render();

        foreach (var j in jobs)
        {
            int n0 = 1; foreach (var s in hero.skins) if (s.name == "Flask") s.enabled = j.flask;
            if (j.own != null) { var c = AssetDatabase.LoadAllAssetsAtPath(Own).OfType<AnimationClip>().First(x => x.name == j.own); src.g.SetActive(false); hero.g.SetActive(true); hero.an.enabled = true; Touch(hero, c, j.name, log); Sheet(hero, c, j.name, folder, times); continue; }

            // true ground speed on our hero's size, from the version that really travels
            if (j.rm != null) { hero.g.SetActive(false); src.g.SetActive(true); var c = Load(Where(j.rm)); src.g.transform.position = Vector3.zero; src.an.applyRootMotion = true; var r = new Player(src.an, c); r.At(0); src.g.transform.position = Vector3.zero; int k = Mathf.RoundToInt(c.length * Rate); for (int i = 0; i < k; i++) r.Step(c.length / k); j.speed = src.g.transform.position / c.length; if (!j.loop) { r.At(0); src.g.transform.position = Vector3.zero; var way0 = new List<string>(); for (int i = 1; i <= k; i++) { r.Step(c.length / k); if (i % 6 == 0 || i == k) way0.Add($"{S(c.length * i / k)}s {S(src.g.transform.position.z)}"); } log.AppendLine($"{j.name} travels forward, metres: {string.Join(", ", way0)}"); } r.End(); src.an.applyRootMotion = false; src.g.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); }

            src.g.SetActive(true); hero.g.SetActive(true); var p = new Player(src.an, Load(Where(j.pack)), j.arms == Arms.Hold ? hold : null, mask, j.pack2 != null ? Load(Where(j.pack2)) : null); man.Take(j.arms == Arms.Hold ? hold : p.clip, j.pack2 != null ? Load(Where(j.pack2)) : null); float open1 = 0, slide = 0, rootZ = stance != null ? stance[0].z : 0, palms = 9, palmsMax = 0, side = 0; float len = j.warp != null ? j.length : p.clip.length; float Src(int i) => j.warp != null ? Pack(j, len * i / n0) : len * (j.shift > 0 ? Mathf.Repeat(i / (float)n0 + j.shift, 1) : i / (float)n0); int n = Mathf.RoundToInt(len * Rate); n0 = n;
            var rot = hero.bones.ToDictionary(t => t.name, t => new Quaternion[n + 1]); var pos = moved.ToDictionary(t => t, t => new Vector3[n + 1]); var human = new Vector3[n + 1][]; var raw = new float[n + 1]; var miss = new float[n + 1]; var wrist = new float[n + 1];
            for (int i = 0; i <= n; i++)
            {
                float now = len * i / n, second = j.pack2 != null ? Ease(j.join, now) : 0; Quaternion held; if (j.pack2 != null) { p.At(Src(i), Pack(j, now, true), second); held = man.At(Src(i), Pack(j, now, true), second); } else { p.At(Src(i)); held = man.At(j.arms == Arms.Hold ? 0 : Src(i)); }
                src.g.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); src.weapon.localRotation = Quaternion.Inverse(handT) * held * weaponT;
                { var line0 = src.weapon.TransformDirection(head); var to = src.hL.TransformPoint(palm) - src.weapon.position; float along = -Vector3.Dot(to, line0); palms = Mathf.Min(palms, along); palmsMax = Mathf.Max(palmsMax, along); side = Mathf.Max(side, (to + line0 * along).magnitude); }
                hero.an.enabled = false; foreach (var t in hero.bones) { var q = src.b[t.name]; t.rotation = q.rotation; if (moved.Contains(t.name)) t.position = q.position; } if (j.still) { var q = hero.b["pelvis"].position; slide = q.z - rootZ; q.z = Mathf.Lerp(rootZ, q.z, second); slide *= 1 - second; hero.b["pelvis"].position = q; } human[i] = hero.bones.Select(t => src.b[t.name].position - Vector3.forward * slide).ToArray();
                if (j.arms != Arms.Free)
                {
                    var dir = hero.weapon.TransformDirection(head); var own = hero.hL.rotation; var turn = Quaternion.FromToRotation(hero.hL.TransformDirection(gripL), dir) * own; var was = hero.hL.TransformPoint(palm); Transform up = hero.b["upperarm.L"], fore = hero.b["forearm.L"]; float arm = (Vector3.Distance(up.position, fore.position) + Vector3.Distance(fore.position, hero.hL.position)) * .998f;
                    // where the arm is too short the hand slides up the handle; where the clip clearly lets go, so does our hero
                    float gap = Gap; while (gap > .08f && Vector3.Distance(up.position, hero.weapon.position - dir * gap - turn * palm) > arm) gap -= .002f; var goal = hero.weapon.position - dir * gap;
                    float away = Vector3.Cross(was - hero.weapon.position, dir).magnitude, w = Mathf.SmoothStep(1, 0, Mathf.InverseLerp(.22f, .45f, away)); open1 = Mathf.Max(open1, 1 - w); var to = Vector3.Lerp(was, goal, w); turn = Quaternion.Slerp(own, turn, w); Reach(up, fore, hero.hL, to - turn * palm, turn); miss[i] = Vector3.Distance(hero.hL.TransformPoint(palm), to); wrist[i] = Vector3.Angle(hero.hL.position - hero.b["forearm.L"].position, hero.hL.TransformPoint(palm) - hero.hL.position);
                }
                if (j.hop.y > 0) { Hop(hero, j.hop, now); human[i] = hero.bones.Select(t => t.position).ToArray(); }
                if (j.settle.y > 0) { float w = Ease(j.settle, now); foreach (var t in hero.bones) t.localRotation = Quaternion.Slerp(t.localRotation, restR[t.name], w); foreach (var t in moved) hero.b[t].localPosition = Vector3.Lerp(hero.b[t].localPosition, restP[t], w); human[i] = hero.bones.Select(t => t.position).ToArray(); }
                var low = Low(hero); raw[i] = j.fall ? low.all : low.feet; foreach (var t in hero.bones) rot[t.name][i] = t.localRotation; foreach (var t in moved) pos[t][i] = hero.b[t].localPosition;
            }
            p.End(); var ownMiss = miss.Max();

            // raise the hips just enough that nothing ends below the floor, spread over neighbouring frames so it never jerks
            int Wrap(int i) => j.loop ? ((i % n) + n) % n : Mathf.Clamp(i, 0, n); var need = raw.Select(v => Mathf.Max(0, .001f - v)).ToArray(); var wide = new float[n + 1]; var lift = new float[n + 1];
            for (int i = 0; i <= n; i++) for (int k = -3; k <= 3; k++) wide[i] = Mathf.Max(wide[i], need[Wrap(i + k)]); for (int i = 0; i <= n; i++) { for (int k = -3; k <= 3; k++) lift[i] += wide[Wrap(i + k)] / 7; }
            var pel = hero.b["pelvis"].parent; for (int i = 0; i <= n; i++) pos["pelvis"][i] += pel.InverseTransformVector(Vector3.up * lift[i]);
            if (j.name == "idle") { restR = rot.ToDictionary(x => x.Key, x => x.Value[0]); restP = pos.ToDictionary(x => x.Key, x => x.Value[0]); }
            var turned = ""; if (j.clear) { void Pose1(int i) { foreach (var t in hero.bones) t.localRotation = rot[t.name][i]; foreach (var t in moved) hero.b[t].localPosition = pos[t][i]; } turned = Clear(hero, n, Pose1, (i, q, at1) => { rot["weapon"][i] = q; pos["weapon"][i] = at1; }, len); }

            // a loop ends on exactly the pose it began with
            float open = 0; if (j.loop) { for (int k = 0; k < hero.bones.Length; k++) open = Mathf.Max(open, Vector3.Distance(human[0][k], human[n][k])); foreach (var q in rot.Values) q[n] = q[0]; foreach (var q in pos.Values) q[n] = q[0]; }

            var clip = new AnimationClip { name = j.name, frameRate = Rate }; var ts = Enumerable.Range(0, n + 1).Select(i => len * i / n).ToArray();
            void Curve(string path, string prop, float[] v, float first, float last) { var ks = new Keyframe[n + 1]; for (int i = 0; i <= n; i++) { float a = i > 0 ? v[i - 1] : first, b = i < n ? v[i + 1] : last, h = ts[1] * (i > 0 && i < n || j.loop ? 2 : 1), s = (b - a) / h; ks[i] = new Keyframe(ts[i], v[i], s, s); } AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve(path, typeof(Transform), prop), new AnimationCurve(ks)); }
            foreach (var t in hero.bones)
            {
                var q = rot[t.name]; for (int i = 1; i <= n; i++) if (Quaternion.Dot(q[i - 1], q[i]) < 0) q[i] = new Quaternion(-q[i].x, -q[i].y, -q[i].z, -q[i].w); float sign = Quaternion.Dot(q[0], q[n]) < 0 ? -1 : 1;
                for (int a = 0; a < 4; a++) { int e = a; var v = q.Select(x => x[e]).ToArray(); Curve(paths[t.name], "m_LocalRotation." + "xyzw"[a], v, j.loop ? v[n - 1] * sign : v[0], j.loop ? v[1] * sign : v[n]); }
            }
            foreach (var t in moved) for (int a = 0; a < 3; a++) { int e = a; var v = pos[t].Select(x => x[e]).ToArray(); Curve(paths[t], "m_LocalPosition." + "xyz"[a], v, j.loop ? v[n - 1] : v[0], j.loop ? v[1] : v[n]); }
            var set = AnimationUtility.GetAnimationClipSettings(clip); set.loopTime = j.loop; AnimationUtility.SetAnimationClipSettings(clip, set); var file = Out + j.name + ".anim"; AssetDatabase.DeleteAsset(file); AssetDatabase.CreateAsset(clip, file); AssetDatabase.SaveAssets(); clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(file);
            if (j.game) { File.Copy(file, Game + j.name + ".anim", true); json.Add(j.timing != null ? "    " + j.timing : $"    {{ \"name\": \"{j.name}\", \"length\": {p.clip.length.ToString("0.####", System.Globalization.CultureInfo.InvariantCulture)}, \"loop\": true{(j.rm != null ? ", \"speed\": " + j.speed.magnitude.ToString("0.####", System.Globalization.CultureInfo.InvariantCulture) : "")} }}"); }

            // play the finished clip on the game's hero and compare it with the Humanoid original
            hero.an.enabled = true; var f = new Player(hero.an, clip); float off = 0, feet = 9, high = -9, all = 9, wr = 9, gripMin = 9, gripMax = 0, shut = 0; var tip = new Vector3[n + 1]; var pts = new Vector3[n + 1][]; var foot = new Vector3[n + 1][]; var track = new Vector3[n + 1]; Vector3[] firstPose = null;
            for (int i = 0; i <= n; i++)
            {
                f.At(Mathf.Min(ts[i], j.loop ? ts[n] - 1e-5f : ts[n])); pts[i] = hero.bones.Select(t => t.position).ToArray(); if (i == 0) firstPose = pts[0]; if (i == n) shut = Enumerable.Range(0, pts[0].Length).Max(k => Vector3.Distance(firstPose[k], pts[i][k]));
                if (!(j.loop && i == n)) for (int k = 0; k < hero.bones.Length; k++) { var nm = hero.bones[k].name; if (nm == "forearm.L" || nm == "hand.L") continue; off = Mathf.Max(off, Vector3.Distance(pts[i][k] - Vector3.up * lift[i], human[i][k])); }
                var low = Low(hero); feet = Mathf.Min(feet, low.feet); high = Mathf.Max(high, low.feet); all = Mathf.Min(all, low.all); wr = Mathf.Min(wr, low.wrench); float g = Vector3.Distance(hero.hL.TransformPoint(palm), hero.weapon.position); gripMin = Mathf.Min(gripMin, g); gripMax = Mathf.Max(gripMax, g); tip[i] = hero.weapon.TransformPoint(head * reach); foot[i] = new[] { hero.b["foot.L"].position, hero.b["foot.R"].position }; track[i] = hero.b["pelvis"].position;
            }
            if (j.name == "idle") { stance = pts[0]; f.At(0); log.AppendLine("    POSE of the stance: " + Pose(hero)); } if (j.name == "light1") { f.At(.45f); log.AppendLine("    POSE of light1 at 0.45 s: " + Pose(hero)); }
            var line = $"{j.name,-13} {S(len)} s | differs from the original at most {off * 1000:0.0} mm | feet lowest {feet * 100:0.0} highest {high * 100:0.0} cm, hips raised {lift.Min() * 100:0.0}..{lift.Max() * 100:0.0} cm | body {all * 100:0.0} wrench {wr * 100:0.0} cm | loop gap {open * 1000:0.0} -> {shut * 1000:0.00} mm | left hand {gripMin * 100:0.0}..{gripMax * 100:0.0} cm along the handle, miss {ownMiss * 1000:0.0} mm (in the clip {palms * 100:0}..{palmsMax * 100:0} cm along, up to {side * 100:0} cm beside it{(open1 > .5f ? ", LETS GO" : "")}), wrist {wrist.Min():0}..{wrist.Max():0}";
            if (j.rm != null && j.loop)
            {
                // the planted foot should slide back exactly as fast as the hero travels
                var back = new List<float>(); var d = j.speed.normalized; for (int i = 0; i < n; i++) for (int k = 0; k < 2; k++) { int a = Wrap(i - 1), b = Wrap(i + 1); float y = foot[i][k].y, lo = foot.Min(q => q[k].y); if (y < lo + .012f) back.Add(-Vector3.Dot(foot[b][k] - foot[a][k], d) / (2 * ts[1])); }
                back.Sort(); line += $" | travels {S(j.speed.magnitude)} m/s ({S(j.speed.x)}, {S(j.speed.z)}), planted foot {(back.Count > 0 ? S(back[back.Count / 2]) : "-")} m/s";
                float Planted(int k) { float lo = foot.Min(q => q[k].y), a = 0, b = 0; for (int i = 0; i < n; i++) if (foot[i][k].y < lo + .02f) { a += Mathf.Cos(2 * Mathf.PI * i / n); b += Mathf.Sin(2 * Mathf.PI * i / n); } return Mathf.Repeat(Mathf.Atan2(b, a) / (2 * Mathf.PI), 1); } line += $", left foot planted around {S(Planted(0))}, right around {S(Planted(1))} of the loop";
            }
            else line += $" | hips move x {S(track.Min(q => q.x))}..{S(track.Max(q => q.x))} y {S(track.Min(q => q.y))}..{S(track.Max(q => q.y))} z {S(track.Min(q => q.z))}..{S(track.Max(q => q.z))} m";
            if (j.attack)
            {
                var v = new float[n + 1]; for (int i = 1; i < n; i++) v[i] = Vector3.Distance(tip[i + 1], tip[i - 1]) / (2 * ts[1]); int top = Array.IndexOf(v, v.Max()), go = top; while (go > 0 && v[go] > v[top] * .2f) go--; float Far(int i) => Enumerable.Range(0, stance.Length).Max(k => Vector3.Distance(stance[k], pts[i][k])); int home = n; while (home > top && Far(home - 1) < .08f) home--;
                line += $"\n    ATTACK forward out of the wind-up {S(ts[go])} s, head fastest {S(ts[top])} s at {v[top]:0.0} m/s, above half speed {S(ts[Enumerable.Range(0, n + 1).First(i => v[i] > v[top] * .5f && i >= go)])}..{S(ts[Enumerable.Range(top, n + 1 - top).Last(i => Enumerable.Range(top, i - top + 1).All(k => v[k] > v[top] * .5f))])} s, lowest head {S(ts[Array.IndexOf(tip, tip.OrderBy(q => q.y).First())])} s at {tip.Min(q => q.y) * 100:0} cm, back in the stance {(Far(n) < .08f ? S(ts[home]) + " s" : "never")} (within 8 cm; at the end {Far(n) * 100:0.0} cm)\n    head speed every 0.05 s: {string.Join(" ", Enumerable.Range(0, n / 3 + 1).Select(i => v[i * 3].ToString("0")))}\n    head position x,y,z every 0.1 s: {string.Join(" ", Enumerable.Range(0, n / 6 + 1).Select(i => $"({tip[i * 6].x:0.0},{tip[i * 6].y:0.0},{tip[i * 6].z:0.0})"))}";
            }
            if (j.hop.y > 0) { f.End(); f = new Player(hero.an, clip); string Row(Func<float> v) => string.Join(" ", Enumerable.Range(0, n / 2 + 1).Select(i => { f.At(ts[i * 2]); return v().ToString("0"); })); turned += $"\n    HOP every 0.033 s, cm: left ankle {Row(() => hero.b["foot.L"].position.y * 100)} | right ankle {Row(() => hero.b["foot.R"].position.y * 100)} | hips {Row(() => hero.b["pelvis"].position.y * 100)} | left hip to ankle {Row(() => Vector3.Distance(hero.b["thigh.L"].position, hero.b["foot.L"].position) * 100)} | right {Row(() => Vector3.Distance(hero.b["thigh.R"].position, hero.b["foot.R"].position) * 100)}"; }
            line += turned; log.AppendLine(line); if (folder == "beside/" && !j.loop || j.settle.y > 0) { f.End(); Touch(hero, clip, j.name, log); f = new Player(hero.an, clip); }
            if (j.like != null) { f.End(); var other = new Player(hero.an, AssetDatabase.LoadAssetAtPath<AnimationClip>(Out + j.like + ".anim")); float most = 0; for (int i = 0; i < n; i++) { other.At(ts[i]); for (int k = 0; k < hero.bones.Length; k++) most = Mathf.Max(most, Vector3.Distance(hero.bones[k].position, pts[i][k])); } other.End(); f = new Player(hero.an, clip); log.AppendLine($"    {j.name} differs from the first pack's {j.like} by at most {most * 1000:0.0} mm"); }

            half = j.game || j.rm != null ? 1.45f : 1.8f; const int N = 10, W = 360; var sheet = new Texture2D(N * W, 2 * W, TextureFormat.RGB24, false); var cmp = j.name == "run" || j.name == "idle" ? new Texture2D(N * W, 2 * W, TextureFormat.RGB24, false) : null; var marks = new List<string>(); src.g.SetActive(false);
            for (int i = 0; i < N; i++) { float t = len * i / (j.loop ? N : N - 1); marks.Add(S(t)); f.At(t); for (int v = 0; v < 2; v++) Shoot(sheet, i * W, (1 - v) * W, v == 1); if (cmp) Shoot(cmp, i * W, 0, false); }
            f.End(); sheet.Apply(); File.WriteAllBytes(folder + j.name + ".png", sheet.EncodeToPNG()); times.AppendLine(j.name + " " + string.Join(" ", marks));
            if (cmp) { hero.g.SetActive(false); src.g.SetActive(true); var q = new Player(src.an, p.clip, j.arms == Arms.Hold ? hold : null, mask); for (int i = 0; i < N; i++) { q.At(p.clip.length * i / N); src.weapon.localRotation = Quaternion.Inverse(handT) * man.At(j.arms == Arms.Hold ? 0 : p.clip.length * i / N) * weaponT; Shoot(cmp, i * W, W, false); } q.End(); cmp.Apply(); File.WriteAllBytes(folder + $"compare_{j.name}.png", cmp.EncodeToPNG()); }
        }
        if (json.Count > 0) File.WriteAllText(Game + "clips.json", "{\n  \"clips\": [\n" + string.Join(",\n", json) + "\n  ]\n}\n"); File.WriteAllText(folder + "numbers.txt", log.ToString()); File.WriteAllText(folder + "times.txt", times.ToString()); Debug.Log("BAKE DONE " + json.Count);
    }

    static Dictionary<string, Quaternion> tpose;
    /// A pose in plain numbers: metres, and degrees away from standing straight. Right and forward are the hero's own.
    static string Pose(Body o)
    {
        string N(float v) => v.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture); string P(Transform t) => $"({N(t.position.x)} right, {N(t.position.y)} up, {N(t.position.z)} forward)"; string R(string b) { var q = o.b[b].rotation * Quaternion.Inverse(tpose[b]); var f = q * Vector3.forward; var u = q * Vector3.up; return $"turn right {Mathf.Atan2(f.x, f.z) * Mathf.Rad2Deg:0}, nose down {-Mathf.Asin(f.y) * Mathf.Rad2Deg:0}, up axis leans forward {Mathf.Atan2(u.z, u.y) * Mathf.Rad2Deg:0} right {Mathf.Atan2(u.x, u.y) * Mathf.Rad2Deg:0}"; }
        var w = o.weapon.position; var d = (o.weapon.TransformPoint(tip0) - w).normalized; return $"pelvis {P(o.b["pelvis"])} {R("pelvis")} | chest {P(o.b["chest"])} {R("chest")} | head {P(o.b["head"])} {R("head")} | foot L {P(o.b["foot.L"])} {R("foot.L")} | foot R {P(o.b["foot.R"])} {R("foot.R")} | hand R {P(o.b["hand.R"])} | hand L {P(o.hL)} | grip {P(o.weapon)} | wrench turn right {Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg:0}, pitch up {Mathf.Asin(d.y) * Mathf.Rad2Deg:0} | elbow R {P(o.b["forearm.R"])} L {P(o.b["forearm.L"])} | knee R {P(o.b["shin.R"])} L {P(o.b["shin.L"])}";
    }
    static Vector3 tip0;

    /// Which part of the body is on the floor when, and when the hero is upright again.
    static void Touch(Body o, AnimationClip c, string name, StringBuilder log)
    {
        string[] parts = { "hands", "head", "shoulders", "back", "hips", "knees", "feet", "wrench" }; int Part(string b) => b.StartsWith("hand") || b.StartsWith("forearm") ? 0 : b == "head" || b == "neck" ? 1 : b.StartsWith("clavicle") || b.StartsWith("upperarm") ? 2 : b == "chest" || b == "spine" ? 3 : b == "pelvis" || b.StartsWith("thigh") ? 4 : b.StartsWith("shin") ? 5 : b.StartsWith("foot") ? 6 : b == "weapon" ? 7 : -1;
        int n = Mathf.RoundToInt(c.length * Rate); var low = new float[n + 1][]; var hips = new float[n + 1]; var up = new float[n + 1]; var z = new float[n + 1]; var m = new Mesh(); var p = new Player(o.an, c);
        for (int i = 0; i <= n; i++)
        {
            p.At(c.length * i / n); low[i] = Enumerable.Repeat(9f, 8).ToArray(); foreach (var s in o.skins) { if (!s.enabled || s.name == "Flask") continue; s.BakeMesh(m, true); var v = m.vertices; var w = s.sharedMesh.boneWeights; var kind = s.bones.Select(t => Part(t.name)).ToArray(); var l = s.transform.localToWorldMatrix; for (int k = 0; k < v.Length; k++) { int q = kind[w[k].boneIndex0]; if (q >= 0) low[i][q] = Mathf.Min(low[i][q], l.MultiplyPoint3x4(v[k]).y); } }
            hips[i] = o.b["pelvis"].position.y; z[i] = o.b["pelvis"].position.z; up[i] = Vector3.Angle(o.b["neck"].position - o.b["pelvis"].position, Vector3.up);
        }
        p.End(); string Spans(int q) { var r = new List<string>(); int a = -1; for (int i = 0; i <= n + 1; i++) { bool on = i <= n && low[i][q] < .025f; if (on && a < 0) a = i; if (!on && a >= 0) { r.Add($"{S(c.length * a / n)}-{S(c.length * (i - 1) / n)}"); a = -1; } } return r.Count > 0 ? string.Join(" ", r) : "never"; }
        int stand = n; while (stand > 0 && hips[stand - 1] > .55f && up[stand - 1] < 50) stand--; log.AppendLine($"    TOUCH {name} {S(c.length)} s: " + string.Join(" | ", Enumerable.Range(0, 8).Select(q => $"{parts[q]} {Spans(q)} (lowest {low.Min(l => l[q]) * 100:0})")) + $" | upright from {S(c.length * stand / n)} s (hips above 55 cm, back within 50 degrees) | hips height every 0.1 s: {string.Join(" ", Enumerable.Range(0, n / 6 + 1).Select(i => S(hips[i * 6])))} | hips z: {string.Join(" ", Enumerable.Range(0, n / 6 + 1).Select(i => S(z[i * 6])))} | lean: {string.Join(" ", Enumerable.Range(0, n / 6 + 1).Select(i => up[i * 6].ToString("0")))}");
    }
    static void Sheet(Body o, AnimationClip c, string name, string dir, StringBuilder times)
    {
        half = 1.8f; var t = new Texture2D(3600, 720, TextureFormat.RGB24, false); var p = new Player(o.an, c); for (int i = 0; i < 10; i++) { p.At(c.length * i / 9); Shoot(t, i * 360, 360, false); Shoot(t, i * 360, 0, true); }
        p.End(); t.Apply(); File.WriteAllBytes(dir + name + ".png", t.EncodeToPNG()); times.AppendLine(name + " " + string.Join(" ", Enumerable.Range(0, 10).Select(i => S(c.length * i / 9))));
    }

    // ---- a plain stage for the pictures ----
    static float half = 1.45f; static Camera cam; static RenderTexture rt; static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();
    static readonly Dictionary<string, Color> Plain = new Dictionary<string, Color> { { "pupil", new Color(.03f, .028f, .026f) }, { "eye", new Color(.03f, .10f, .05f) }, { "core", new Color(.16f, .03f, .03f) }, { "lamp", new Color(.62f, .68f, .62f) }, { "eyewhite", new Color(.75f, .74f, .70f) }, { "mouth", new Color(.44f, .29f, .27f) } };
    static Material Mat(string n) { if (mats.TryGetValue(n, out var m)) return m; m = new Material(Shader.Find("Boltwatch/PixelLit")) { name = n }; if (Plain.TryGetValue(n, out var c)) m.SetColor("_Color", c); else { m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Textures/" + n + ".png")); if (n != "emblem" && !n.Contains("flag")) m.SetFloat("_Baked", 1); } return mats[n] = m; }
    static void Scene()
    {
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); mats.Clear(); Shader.SetGlobalColor("_AmbSky", new Color(.165f, .205f, .215f) * 1.5f); Shader.SetGlobalColor("_AmbSide", new Color(.15f, .165f, .16f) * 1.5f); Shader.SetGlobalColor("_AmbGround", new Color(.125f, .12f, .1f) * 1.5f);
        var sun = new GameObject("sun").AddComponent<Light>(); sun.type = LightType.Directional; sun.transform.rotation = Quaternion.LookRotation(-new Vector3(.38f, 1, .15f)); sun.color = new Color(1, .945f, .84f); sun.intensity = 1.75f; sun.shadows = LightShadows.Soft; RenderSettings.sun = sun;
        var fill = new GameObject("fill").AddComponent<Light>(); fill.type = LightType.Directional; fill.transform.rotation = Quaternion.LookRotation(new Vector3(-.7f, -.3f, .7f)); fill.intensity = .9f; fill.shadows = LightShadows.None;
        var floor = GameObject.CreatePrimitive(PrimitiveType.Plane); floor.transform.localScale = Vector3.one * 2; var fm = new Material(Mat("flagstone")); fm.SetTextureScale("_BaseMap", Vector2.one * 8); floor.GetComponent<Renderer>().sharedMaterial = fm;
        cam = new GameObject("cam").AddComponent<Camera>(); cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(.13f, .15f, .16f); cam.nearClipPlane = .1f; cam.fieldOfView = 2 * Mathf.Atan(1.45f / 4.6f) * Mathf.Rad2Deg; cam.aspect = 1; rt = new RenderTexture(360, 360, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; cam.targetTexture = rt;
    }
    static void Shoot(Texture2D to, int x, int y, bool behind) { var look = new Vector3(0, half * .655f, 0); cam.fieldOfView = 2 * Mathf.Atan(half / 4.6f) * Mathf.Rad2Deg; cam.transform.position = look + Quaternion.Euler(behind ? 8 : 5, behind ? 0 : -90, 0) * Vector3.back * 4.6f; cam.transform.LookAt(look); cam.Render(); RenderTexture.active = rt; to.ReadPixels(new Rect(0, 0, 360, 360), x, y); }
}
