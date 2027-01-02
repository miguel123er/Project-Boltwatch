using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// Makes the scene and the Windows build from nothing but the files in this repository.
/// 1) Unity -batchmode -quit -executeMethod Build.Setup    2) Unity -batchmode -quit -executeMethod Build.All -buildOut folder
public static class Build
{
    const string Docks = "Assets/Art/World/Docks.fbx";      // Harbor Works (harbor.py)
    const string Gen = "Assets/Generated/", World = "Assets/Art/World/Hall.fbx", Below = "Assets/Art/World/Lab.fbx", Above = "Assets/Art/World/Square.fbx", Heights = "Assets/Art/World/Heights.fbx", Who = "Assets/Art/Characters/", Can = "Assets/Art/World/Canister.fbx", Bits = "Assets/Art/World/Props.fbx", Armour = "Assets/Art/Armour/Armour.fbx", Icons = "Assets/Art/Armour/Icons/", Weapons = "Assets/Art/Armour/Arms.fbx", Kit = "Assets/Art/Characters/Kit.fbx";
    const int Solid = 6;

    public static void Setup()
    {
        PlayerSettings.companyName = "Miguel"; PlayerSettings.productName = "Boltwatch"; PlayerSettings.bundleVersion = "0.12.1"; PlayerSettings.colorSpace = ColorSpace.Linear; PlayerSettings.runInBackground = true; PlayerSettings.SplashScreen.show = false; PlayerSettings.SplashScreen.showUnityLogo = false;
        PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow; PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone, ScriptingImplementation.Mono2x);
        var o = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]); o.FindProperty("activeInputHandler").intValue = 1; o.ApplyModifiedPropertiesWithoutUndo();
        EditorSettings.serializationMode = SerializationMode.ForceText; Directory.CreateDirectory(Gen); Pipeline(); AssetDatabase.SaveAssets(); Debug.Log("SETUP DONE");
    }

    static T Save<T>(T a, string name) where T : UnityEngine.Object
    {
        // Updates in place where it can, so references from the repository stay valid
        var p = Gen + name; var old = AssetDatabase.LoadAssetAtPath<T>(p); if (old && (a is Material || a is ScriptableObject && !(a is VolumeProfile))) { a.name = old.name; EditorUtility.CopySerialized(a, old); EditorUtility.SetDirty(old); return old; }
        AssetDatabase.DeleteAsset(p); AssetDatabase.CreateAsset(a, p); return a;
    }

    static void Pipeline()
    {
        var data = Save(ScriptableObject.CreateInstance<UniversalRendererData>(), "Renderer.asset"); data.postProcessData = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset"); data.renderingMode = RenderingMode.Forward; EditorUtility.SetDirty(data);
        var rp = Save(UniversalRenderPipelineAsset.Create(data), "Pipeline.asset"); rp.supportsHDR = true; rp.msaaSampleCount = 4; rp.shadowDistance = 34; rp.shadowCascadeCount = 2; rp.maxAdditionalLightsCount = 8; var s = new SerializedObject(rp);
        foreach (var (n, v) in new[] { ("m_MainLightShadowmapResolution", 4096), ("m_SoftShadowsSupported", 1), ("m_SoftShadowQuality", 3), ("m_MainLightShadowsSupported", 1), ("m_AdditionalLightsRenderingMode", 1) }) { var p = s.FindProperty(n); if (p == null) { Debug.LogWarning("No setting " + n); continue; } if (p.propertyType == SerializedPropertyType.Boolean) p.boolValue = v != 0; else p.intValue = v; }
        s.ApplyModifiedPropertiesWithoutUndo(); GraphicsSettings.defaultRenderPipeline = rp; for (int i = 0; i < QualitySettings.names.Length; i++) { QualitySettings.SetQualityLevel(i, false); QualitySettings.renderPipeline = rp; }
    }

    static readonly Dictionary<string, Color> Plain = new Dictionary<string, Color> { { "pupil", new Color(.03f, .028f, .026f) }, { "wood", new Color(.20f, .165f, .125f) }, { "eye", new Color(.03f, .10f, .05f) }, { "core", new Color(.16f, .03f, .03f) }, { "lamp", new Color(.62f, .68f, .62f) }, { "lamp_warm", new Color(.70f, .55f, .36f) }, { "lamp_dead", new Color(.17f, .19f, .17f) }, { "col", Color.magenta }, { "eyewhite", new Color(.75f, .74f, .70f) }, { "mouth", new Color(.44f, .29f, .27f) }, { "hero_iris", new Color(.45f, .31f, .19f) }, { "hero_lip", new Color(.60f, .39f, .31f) }, { "hero_lash", new Color(.15f, .11f, .09f) } };

    // Character paints that carry baked contact shadow
    static readonly HashSet<string> Skin = new HashSet<string> { "enamel", "enamel_small", "patina", "steel", "steel_rust", "limestone_plain", "rust", "cloth_coat", "cloth_trousers", "leather", "skin", "hair", "rag", "post_red", "parade_ochre", "drumskin", "paper", "moss", "oak", "hero_coat", "hero_canvas", "hero_leather", "hero_strap", "hero_patch", "hero_metal", "hero_scarf", "hero_skin", "hero_hair", "armour_stone", "armour_iron", "armour_olive", "armour_hide", "armour_maroon", "armour_red", "armour_bone", "armour_rubber", "armour_glass", "armour_bristle", "armour_teal", "armour_cream", "armour_steel" };

    static Dictionary<string, Material> Materials()
    {
        var all = new Dictionary<string, Material>(); var sh = Shader.Find("Boltwatch/PixelLit"); if (!sh) throw new Exception("PixelLit shader missing"); var names = Directory.GetFiles("Assets/Art/Textures", "*.png").Select(Path.GetFileNameWithoutExtension).Concat(Plain.Keys);
        foreach (var n in names)
        {
            var m = new Material(sh) { name = n }; if (Plain.TryGetValue(n, out var c)) m.SetColor("_Color", c); else m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Textures/" + n + ".png"));
            if (n == "emblem" || n.Contains("decal") || n.StartsWith("ivy") || n == "fern" || n == "leaves" || n == "palm" || n == "bunting" || n.StartsWith("banner")) { m.SetFloat("_Cutoff", .5f); m.renderQueue = 2450; if (!n.Contains("decal") && n != "emblem") m.SetFloat("_Cull", 0); float sway = n == "palm" ? .34f : n == "bunting" ? .09f : n.StartsWith("banner") ? .07f : n.StartsWith("ivy") ? .11f : n == "leaves" ? .03f : 0; if (sway > 0) m.SetFloat("_Sway", sway); } if (n == "lamp") m.SetColor("_Emission", new Color(.75f, .95f, .88f) * .9f); if (n == "lamp_warm") m.SetColor("_Emission", new Color(1f, .66f, .32f) * 1.1f); if (n == "eye") m.SetColor("_Emission", new Color(.005f, 1, .045f) * 1.25f); if (n.StartsWith("limestone") || n.StartsWith("flagstone") || n == "wall_core" || n.StartsWith("plaster") || n == "setts" || n == "mural") m.SetFloat("_Near", 0); if (Skin.Contains(n)) Save(new Material(m) { name = n + "_worn" }, n + "_worn.mat").SetFloat("_Baked", 1); all[n] = Save(m, n + ".mat");
        }
        var w = new Material(Shader.Find("Boltwatch/Water")) { name = "water" }; all["water"] = Save(w, "water.mat"); all["armour_pane"] = Effect("armour_pane", null, new Color(.62f, .85f, .85f, .05f), true); return all;
    }

    static void Remap(string path, Dictionary<string, Material> mats)
    {
        var imp = (ModelImporter)AssetImporter.GetAtPath(path); foreach (var kv in mats) imp.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), kv.Key), kv.Value); imp.SaveAndReimport();
    }

    /// Movements from a bought pack, already fitted to our skeleton, live only on the PC that builds the game: one .anim per movement and a timing file.
    /// Where one has the same name as ours it takes its place. Without the folder the game builds with our own.
    const string Fitted = "Assets/Packs/";
    static TextAsset Timing(string who)
    {
        var ours = AssetDatabase.LoadAssetAtPath<TextAsset>(Who + who + "Clips.json"); var theirs = AssetDatabase.LoadAssetAtPath<TextAsset>(Fitted + who + "/clips.json"); var more = who == "Hero" ? AssetDatabase.LoadAssetAtPath<TextAsset>(Who + "KitClips.json") : null; if (who == "Hero" && !more) throw new Exception("No timing for sticks, trowel and riveter"); if (!theirs && !more) return ours;
        var all = ClipSet.Load(ours).clips.ToDictionary(k => k.name); if (more) foreach (var k in ClipSet.Load(more).clips) all[k.name] = k; if (theirs) foreach (var k in ClipSet.Load(theirs).clips) all[k.name] = k;
        var path = Gen + who + "Timing.json"; System.IO.File.WriteAllText(path, JsonUtility.ToJson(new ClipSet { clips = all.Values.ToArray() }, true)); AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceSynchronousImport); return AssetDatabase.LoadAssetAtPath<TextAsset>(path);
    }

    static RuntimeAnimatorController Controller(string who)
    {
        var path = Gen + who + ".controller"; AssetDatabase.DeleteAsset(path); var c = AnimatorController.CreateAnimatorControllerAtPath(path); foreach (var n in new[] { "X", "Z", "Speed", "Pace" }) c.AddParameter(new AnimatorControllerParameter { name = n, type = AnimatorControllerParameterType.Float, defaultFloat = n == "Pace" ? 1 : 0 });
        var clips = AssetDatabase.LoadAllAssetsAtPath(Who + who + ".fbx").Concat(who == "Hero" ? AssetDatabase.LoadAllAssetsAtPath(Kit) : new UnityEngine.Object[0]).OfType<AnimationClip>().Where(a => !a.name.StartsWith("__")).ToDictionary(a => a.name); var data = ClipSet.Load(Timing(who)); int fitted = 0;
        foreach (var k in data.clips) { var a = AssetDatabase.LoadAssetAtPath<AnimationClip>(Fitted + who + "/" + k.name + ".anim"); if (a) { clips[k.name] = a; fitted++; } } Debug.Log($"FITTED {who} {fitted} of {data.clips.Length} movements from the pack"); var sm = c.layers[0].stateMachine;
        foreach (var k in data.clips) { if (!clips.TryGetValue(k.name, out var a)) throw new Exception(who + " has no animation " + k.name); if (Mathf.Abs(a.length - k.length) > .04f) Debug.LogWarning($"CLIP LENGTH {who} {k.name}: animation {a.length:0.000}, timing {k.length:0.000}"); var s = sm.AddState(k.name); s.motion = a; s.writeDefaultValues = true; }
        float V(string n) => data[n].speed;
        BlendTree Tree(string n, BlendTreeType type) { var s = c.CreateBlendTreeInController(n, out var t, 0); t.blendType = type; t.useAutomaticThresholds = false; s.speedParameterActive = true; s.speedParameter = "Pace"; return t; }
        if (who == "Hero")
        {
            var m = Tree("Move", BlendTreeType.Simple1D); m.blendParameter = "Speed"; m.AddChild(clips["idle"], 0); m.AddChild(clips["walk"], V("walk")); m.AddChild(clips["run"], V("run")); m.AddChild(clips["sprint"], V("sprint"));
            var f = Tree("Strafe", BlendTreeType.FreeformCartesian2D); f.blendParameter = "X"; f.blendParameterY = "Z"; f.AddChild(clips["idle"], Vector2.zero);
            foreach (var g in new[] { "walk", "jog" }) { f.AddChild(clips[g], new Vector2(0, V(g))); f.AddChild(clips[g + "_back"], new Vector2(0, -V(g + "_back"))); f.AddChild(clips[g + "_left"], new Vector2(-V(g + "_left"), 0)); f.AddChild(clips[g + "_right"], new Vector2(V(g + "_right"), 0)); foreach (var (d, x, z) in new[] { ("_fl", -1, 1), ("_fr", 1, 1), ("_bl", -1, -1), ("_br", 1, -1) }) if (clips.ContainsKey(g + d)) f.AddChild(clips[g + d], new Vector2(x, z) * (.7071f * V(g + d))); } sm.defaultState = sm.states.First(s => s.state.name == "Move").state;
            LeftArm(c, path, clips);
        }
        else { var f = Tree("Walk", BlendTreeType.FreeformCartesian2D); f.blendParameter = "X"; f.blendParameterY = "Z"; f.AddChild(clips["idle"], Vector2.zero); f.AddChild(clips["walk"], new Vector2(0, V("walk"))); f.AddChild(clips["walk_back"], new Vector2(0, -V("walk_back"))); f.AddChild(clips["walk_left"], new Vector2(-V("walk_left"), 0)); f.AddChild(clips["walk_right"], new Vector2(V("walk_right"), 0)); sm.defaultState = sm.states.First(s => s.state.name == "work").state; }
        return c;
    }

    /// A second layer that moves nothing but the left arm, and what it holds, over whatever the rest of the body is doing. Hero.cs turns it up and down.
    static void LeftArm(AnimatorController c, string path, Dictionary<string, AnimationClip> clips)
    {
        var model = AssetDatabase.LoadAssetAtPath<GameObject>(Kit).transform; var all = model.GetComponentsInChildren<Transform>(true); var mask = new AvatarMask { name = "Left arm", transformCount = all.Length }; int on = 0;
        for (int i = 0; i < all.Length; i++) { bool arm = false; for (var t = all[i]; t; t = t.parent) if (t.name == "clavicle.L") arm = true; mask.SetTransformPath(i, AnimationUtility.CalculateTransformPath(all[i], model)); mask.SetTransformActive(i, arm); if (arm) on++; } if (on != 5) throw new Exception("The left arm has " + on + " bones instead of 5");
        var sm = new AnimatorStateMachine { name = "Left arm", hideFlags = HideFlags.HideInHierarchy }; AssetDatabase.AddObjectToAsset(mask, path); AssetDatabase.AddObjectToAsset(sm, path); foreach (var n in new[] { "duo_rest", "tro_rest", "riv_rest" }) { var s = sm.AddState(n); s.motion = clips[n]; s.writeDefaultValues = true; } sm.defaultState = sm.states[0].state;
        c.AddLayer(new AnimatorControllerLayer { name = "Left arm", stateMachine = sm, avatarMask = mask, blendingMode = AnimatorLayerBlendingMode.Override, defaultWeight = 0 });
    }
    /// The Stevedore, boss of Harbor Works: stands in the middle of its quay, facing the mole the hero comes over. half is half the quay's size, east-west and north-south.
    static Small Stevedore(Vector3 at, float yaw, Vector2 half)
    {
        var p = Spawn<Stevedore>("Stevedore", at + Vector3.up * .03f, yaw, .9f, 2.8f, Controller("Stevedore"), 1100); p.half = half; foreach (var n in new[] { "Guard", "Visor", "Hook" }) if (!p.GetComponentsInChildren<Renderer>().Any(r => r.name == n)) throw new Exception("The Stevedore's " + n + " is missing"); return p;
    }

    /// The Bellringer, boss of Cathedral Heights: stands under the crossing of the nave, facing the doors. middle and half are the open floor it keeps to.
    static Small Bellringer(Vector3 at, float yaw, Vector3 middle, Vector2 half)
    {
        var p = Spawn<Bellringer>("Bellringer", at + Vector3.up * .03f, yaw, .62f, 2.8f, Controller("Bellringer"), 1000); p.middle = middle; p.half = half; foreach (var n in new[] { "Cote", "Wheel", "Clapper" }) if (!p.GetComponentsInChildren<Renderer>().Any(r => r.name == n)) throw new Exception("The Bellringer's " + n + " is missing"); return p;
    }

    static T Spawn<T>(string who, Vector3 at, float yaw, float radius, float height, RuntimeAnimatorController rc, float health) where T : Actor
    {
        var g = new GameObject(who); g.SetActive(false); g.transform.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0)); var cc = g.AddComponent<CharacterController>(); cc.radius = radius; cc.height = height; cc.center = Vector3.up * (height / 2 + .02f); cc.stepOffset = .45f; cc.slopeLimit = 60; cc.skinWidth = .03f; cc.minMoveDistance = 0;
        var v = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Who + who + ".fbx")); v.transform.SetParent(g.transform, false); var an = v.GetComponent<Animator>(); if (!an) an = v.AddComponent<Animator>(); an.runtimeAnimatorController = rc; an.applyRootMotion = false;
        foreach (var s in v.GetComponentsInChildren<SkinnedMeshRenderer>()) { s.sharedMaterials = s.sharedMaterials.Select(m => Skin.Contains(m.name) ? AssetDatabase.LoadAssetAtPath<Material>(Gen + m.name + "_worn.mat") : m).ToArray(); s.updateWhenOffscreen = true; s.quality = SkinQuality.Bone4; } var a = g.AddComponent<T>(); a.anim = an; a.maxHealth = health; a.clipData = Timing(who); g.SetActive(true); return a;
    }

    /// The plain outfit and every piece of armor go onto the hero's own bones. The body that came with the movements is taken off.
    static void Clothes(Hero hero)
    {
        var view = hero.anim.gameObject; PrefabUtility.UnpackPrefabInstance(view, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); var src = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Armour)); src.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); var skins = src.GetComponentsInChildren<SkinnedMeshRenderer>(true); if (skins.Length < 40) throw new Exception("Armor file holds only " + skins.Length + " skinned parts");
        // How every bone stands in the model, read from the skins themselves
        Dictionary<string, Matrix4x4> Stand(IEnumerable<SkinnedMeshRenderer> from, Matrix4x4 home) { var d = new Dictionary<string, Matrix4x4>(); foreach (var s in from) { var p = s.sharedMesh.bindposes; for (int i = 0; i < p.Length; i++) if (s.bones[i]) d[s.bones[i].name] = home * s.transform.localToWorldMatrix * p[i].inverse; } return d; }
        var stand = Stand(skins, Matrix4x4.identity); var old = view.GetComponentsInChildren<SkinnedMeshRenderer>(true).Where(s => s.name == "Man" || s.name == "Woman").ToArray(); if (old.Length != 2) throw new Exception("The hero's two bodies are missing"); var was = Stand(old, view.transform.worldToLocalMatrix); float off = 0; foreach (var k in was) if (stand.TryGetValue(k.Key, out var q)) { float d = Vector3.Distance(k.Value.GetColumn(3), q.GetColumn(3)) + Quaternion.Angle(k.Value.rotation, q.rotation) * .01f; if (d > .002f) Debug.LogWarning($"BONE {k.Key} is {d:0.0000} away from the hero's"); off = Mathf.Max(off, d); } if (off > .02f) throw new Exception("The armor's skeleton isn't the hero's");
        foreach (var s in old) UnityEngine.Object.DestroyImmediate(s.gameObject); var bones = new Dictionary<string, Transform>(); foreach (var t in view.GetComponentsInChildren<Transform>(true)) bones[t.name] = t; var mine = src.GetComponentsInChildren<Transform>(true).GroupBy(t => t.name).ToDictionary(g => g.Key, g => g.First());
        Transform Find(string n)
        {
            if (bones.TryGetValue(n, out var t)) return t; if (!mine.TryGetValue(n, out var m) || !(n.StartsWith("pauldron") || n.StartsWith("fauld"))) throw new Exception("The hero has no bone " + n); t = new GameObject(n).transform; t.SetParent(bones[m.parent.name], false); t.localPosition = m.localPosition; t.localRotation = m.localRotation; t.localScale = m.localScale; bones[n] = t; return t;
        }
        var root = new GameObject("Outfit").transform; root.SetParent(view.transform, false); var fit = view.AddComponent<Outfit>(); var parts = new List<Outfit.Part>(); var shop = new GameObject("Wardrobe").AddComponent<Wardrobe>(); shop.bits = new Wardrobe.Bit[Gear.Sets * Gear.Places]; for (int i = 0; i < shop.bits.Length; i++) shop.bits[i] = new Wardrobe.Bit(); string store = Gen + "Wardrobe.asset"; AssetDatabase.DeleteAsset(store); bool first = true;
        foreach (var s in skins)
        {
            var g = new GameObject(s.name); g.transform.SetParent(root, false); var r = g.AddComponent<SkinnedMeshRenderer>(); r.sharedMesh = s.sharedMesh; r.bones = s.bones.Select(b => Find(b.name)).ToArray(); r.rootBone = Find("pelvis"); r.updateWhenOffscreen = true; r.quality = SkinQuality.Bone4; r.sharedMaterials = s.sharedMaterials.Select(m => { if (!m) throw new Exception("No paint on " + s.name); return Skin.Contains(m.name) ? AssetDatabase.LoadAssetAtPath<Material>(Gen + m.name + "_worn.mat") : m; }).ToArray();
            int cut = s.name.IndexOf('_'); var p = new Outfit.Part { woman = s.name.Substring(0, cut) == "woman", name = s.name.Substring(cut + 1), skin = r }; var w = p.name.Split('_'); int set = Array.IndexOf(Gear.Keys, w[0]); if (set >= 0) { p.set = set; p.place = Array.IndexOf(Gear.PlaceKeys, w[1]); } parts.Add(p); if (set < 0 || p.woman) continue;
            // The same piece as a thing on the ground: out of the file's own axes, a pair side by side, sleeves lying down, and what the thigh held sunk onto the rest
            var mesh = new Mesh { name = p.name, indexFormat = IndexFormat.UInt32 }; var x = s.transform.localToWorldMatrix; var v = s.sharedMesh.vertices.Select(q => x.MultiplyPoint3x4(q)).ToArray(); var n = s.sharedMesh.normals.Select(q => x.MultiplyVector(q).normalized).ToArray(); var tri = s.sharedMesh.triangles;
            if (p.place >= 2) foreach (float k in new[] { -1f, 1f })
            {
                var side = Enumerable.Range(0, v.Length).Where(i => v[i].x * k > 0).ToArray(); if (side.Length == 0) continue; if (p.place == 2) { var turn = Quaternion.FromToRotation(stand[k < 0 ? "forearm.L" : "forearm.R"].GetColumn(1), new Vector3(-k * .3f, 0, 1)); foreach (int i in side) { v[i] = turn * v[i]; n[i] = turn * n[i]; } }
                float d = (k < 0 ? -side.Max(i => v[i].x) - .02f : .02f - side.Min(i => v[i].x)), mid = side.Average(i => v[i].z); foreach (int i in side) { v[i].x += d; v[i].z -= mid; }
                var own = new HashSet<int>(side); var spans = new List<Vector2>(); for (int i = 0; i < tri.Length; i += 3) if (own.Contains(tri[i])) { float e = v[tri[i]].y, f = v[tri[i + 1]].y, h = v[tri[i + 2]].y; spans.Add(new Vector2(Mathf.Min(e, f, h), Mathf.Max(e, f, h))); } spans.Sort((e, f) => e.x.CompareTo(f.x)); float top = spans[0].x, drop = top; var cuts = new List<Vector2> { new Vector2(top, drop) }; foreach (var z in spans) { if (z.x > top + .002f) { drop += z.x - top + .004f; cuts.Add(new Vector2(z.x, drop)); } top = Mathf.Max(top, z.y); } foreach (int i in side) { float y = v[i].y; foreach (var c in cuts) if (y >= c.x - 1e-5f) v[i].y = y - c.y; }
            }
            var b = new Bounds(v[0], Vector3.zero); foreach (var q in v) b.Encapsulate(q); var at = new Vector3(b.center.x, b.min.y, b.center.z); mesh.vertices = v.Select(q => q - at).ToArray(); mesh.normals = n; mesh.uv = s.sharedMesh.uv; mesh.colors32 = s.sharedMesh.colors32; mesh.subMeshCount = s.sharedMesh.subMeshCount; for (int i = 0; i < mesh.subMeshCount; i++) mesh.SetTriangles(s.sharedMesh.GetTriangles(i), i); mesh.RecalculateBounds(); if (first) { AssetDatabase.CreateAsset(mesh, store); first = false; } else AssetDatabase.AddObjectToAsset(mesh, store);
            var icon = AssetDatabase.LoadAssetAtPath<Texture2D>(Icons + p.name + ".png"); if (!icon) throw new Exception("No picture of " + p.name); shop.bits[set * Gear.Places + p.place] = new Wardrobe.Bit { mesh = mesh, mats = r.sharedMaterials, icon = icon };
        }
        Quaternion Q(string n) { var m = stand[n]; return Quaternion.LookRotation(m.GetColumn(2), m.GetColumn(1)); } Transform[] Two(string n) => new[] { Find(n + ".L"), Find(n + ".R") };
        fit.parts = parts.ToArray(); fit.chest = Find("chest"); fit.pelvis = Find("pelvis"); fit.arms = Two("upperarm"); fit.thighs = Two("thigh"); fit.caps = Two("pauldron"); fit.fronts = Two("fauld_f"); fit.backs = Two("fauld_b"); fit.rest = new[] { "chest", "pelvis", "upperarm.L", "upperarm.R", "thigh.L", "thigh.R", "pauldron.L", "pauldron.R", "fauld_f.L", "fauld_f.R", "fauld_b.L", "fauld_b.R" }.Select(Q).ToArray();
        for (int s = 0; s < Gear.Sets; s++) for (int p = 0; p < Gear.Places; p++) if (Gear.Exists(s, p) && !shop.bits[s * Gear.Places + p].mesh) throw new Exception("Missing armor: " + Gear.Title(s, p)); hero.outfit = fit; UnityEngine.Object.DestroyImmediate(src); AssetDatabase.SaveAssets(); Debug.Log($"CLOTHES {parts.Count} parts, skeleton off by {off:0.0000}");
    }

    /// The weapons bosses leave go into the same hand as the wrench, and each gets a copy that lies on the ground.
    static void Hang(Hero hero)
    {
        var view = hero.anim.gameObject; var shop = UnityEngine.Object.FindFirstObjectByType<Wardrobe>(); Wardrobe.Bit[] Empty(int n) { var l = new Wardrobe.Bit[n]; for (int i = 0; i < n; i++) l[i] = new Wardrobe.Bit(); return l; } shop.arms = Empty(Arms.All.Length); shop.offs = Empty(Offs.All.Length);
        var bones = new Dictionary<string, Transform>(); foreach (var t in view.GetComponentsInChildren<Transform>(true)) bones[t.name] = t;
        foreach (var file in new[] { Weapons, Kit })
        {
            var src = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(file)); src.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            // The left palm gets a bone of its own, the way Tools/art/kit.py made it. Its movements find it by its path
            var palm = src.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == "offhand"); if (palm && !bones.ContainsKey("offhand"))
            {
                var b = new GameObject("offhand").transform; b.SetParent(bones[palm.parent.name], false); b.localPosition = palm.localPosition; b.localRotation = palm.localRotation; b.localScale = palm.localScale; bones["offhand"] = b;
                string mine = AnimationUtility.CalculateTransformPath(b, view.transform), made = AnimationUtility.CalculateTransformPath(palm, src.transform); if (mine != made) throw new Exception($"The left palm is at {mine}, its movements look for {made}");
            }
            foreach (var s in src.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                bool second = s.name.EndsWith("_left"); int n = Array.FindIndex(Arms.All, a => a.key == (second ? s.name.Substring(0, s.name.Length - 5) : s.name)), o = Array.FindIndex(Offs.All, a => a.key == s.name); if (n < 1 && o < 1) throw new Exception("No weapon called " + s.name); string hand = second || o > 0 ? "offhand" : "weapon";
                var g = new GameObject(s.name); g.transform.SetParent(view.transform, false); var r = g.AddComponent<SkinnedMeshRenderer>(); r.sharedMesh = s.sharedMesh; r.bones = s.bones.Select(b => bones[b.name]).ToArray(); r.rootBone = bones[hand]; r.updateWhenOffscreen = true; r.quality = SkinQuality.Bone4;
                r.sharedMaterials = s.sharedMaterials.Select(m => { if (!m) throw new Exception("No paint on " + s.name); return Skin.Contains(m.name) ? AssetDatabase.LoadAssetAtPath<Material>(Gen + m.name + "_worn.mat") : m; }).ToArray(); if (second) continue;
                // Lying down: its length along the floor, leaning so that head and butt both touch it. The gun lies on its side
                int w = Array.FindIndex(s.bones, b => b.name == hand); var x = s.transform.localToWorldMatrix; var bone = x * s.sharedMesh.bindposes[w].inverse; Vector3 mid = bone.GetColumn(3); var back = Quaternion.Inverse(Quaternion.LookRotation(bone.GetColumn(2), bone.GetColumn(1))); var lie = Quaternion.Euler(0, 0, o == Offs.Riveter ? 90 : 0) * Quaternion.Euler(90, 0, 0) * back;
                var v = s.sharedMesh.vertices.Select(q => lie * (x.MultiplyPoint3x4(q) - mid)).ToArray(); var nn = s.sharedMesh.normals.Select(q => lie * x.MultiplyVector(q).normalized).ToArray(); float far = v.Max(q => q.z), near = v.Min(q => q.z), reach = Mathf.Min(.3f, (far - near) * .4f); Vector3 head = v.Where(q => q.z > far - reach).OrderBy(q => q.y).First(), butt = v.Where(q => q.z < near + reach * .5f).OrderBy(q => q.y).First(); var lean = Quaternion.FromToRotation(head - butt, Vector3.ProjectOnPlane(head - butt, Vector3.up)); for (int i = 0; i < v.Length; i++) { v[i] = lean * v[i]; nn[i] = lean * nn[i]; }
                var uv = s.sharedMesh.uv; var paint = s.sharedMesh.colors32; int one = v.Length, copies = Arms.All[Mathf.Max(0, n)].moves == "duo" ? 2 : 1; if (copies == 2) { var turn = Quaternion.Euler(0, 17, 0); var aside = new Vector3(.17f, 0, .03f); v = v.Concat(v.Select(q => turn * q + aside)).ToArray(); nn = nn.Concat(nn.Select(q => turn * q)).ToArray(); uv = uv.Concat(uv).ToArray(); paint = paint.Concat(paint).ToArray(); }      // a pair lies side by side
                var b0 = new Bounds(v[0], Vector3.zero); foreach (var q in v) b0.Encapsulate(q); var at = new Vector3(b0.center.x, b0.min.y, b0.center.z); var mesh = new Mesh { name = s.name + " lying", indexFormat = IndexFormat.UInt32, vertices = v.Select(q => q - at).ToArray(), normals = nn, uv = uv, colors32 = paint, subMeshCount = s.sharedMesh.subMeshCount }; for (int i = 0; i < mesh.subMeshCount; i++) { var t = s.sharedMesh.GetTriangles(i); mesh.SetTriangles(copies == 2 ? t.Concat(t.Select(k => k + one)).ToArray() : t, i); } mesh.RecalculateBounds(); AssetDatabase.AddObjectToAsset(mesh, Gen + "Wardrobe.asset");
                string pic = o > 0 ? Offs.All[o].icon : Arms.All[n].icon; var icon = AssetDatabase.LoadAssetAtPath<Texture2D>(Icons + pic + ".png"); if (!icon) throw new Exception("No picture " + pic); var bit = new Wardrobe.Bit { mesh = mesh, mats = r.sharedMaterials, icon = icon }; if (o > 0) shop.offs[o] = bit; else shop.arms[n] = bit; Debug.Log($"WEAPON {s.name}: {far - near:0.00} m long, {-near:0.00} behind the hand, its bone {Vector3.Distance(mid, view.transform.InverseTransformPoint(bones[hand].position)):0.000} from the hero's in the pose it was made in");
            }
            UnityEngine.Object.DestroyImmediate(src);
        }
        if (!bones.ContainsKey("offhand")) throw new Exception("The hero has no left palm"); for (int i = 1; i < Arms.All.Length; i++) if (!shop.arms[i].mesh) throw new Exception("Missing weapon: " + Arms.All[i].name); for (int i = 1; i < Offs.All.Length; i++) if (!shop.offs[i].mesh) throw new Exception("Missing for the left hand: " + Offs.All[i].name); var has = view.GetComponentsInChildren<SkinnedMeshRenderer>(true).Select(r => r.name).ToArray(); if (!has.Contains(Arms.All[0].key)) throw new Exception("The hero has lost the wrench"); foreach (var a in Arms.All) if (a.moves != "" && !has.Contains(a.key + "_left")) throw new Exception("Only one of the " + a.name); AssetDatabase.SaveAssets();
    }

    static Material Effect(string name, Texture2D tex, Color c, bool add, bool shaft = false) { var m = new Material(Shader.Find("Boltwatch/Glow")) { name = name }; if (tex) m.SetTexture("_MainTex", tex); m.SetColor("_Color", c); m.SetFloat("_Dst", add ? 1 : 10); m.SetFloat("_Shaft", shaft ? 1 : 0); return Save(m, name + ".mat"); }

    static Mesh Shaft(Vector3 dir, float foot = 3.9f, float head = 3.3f, float tall = 13, string name = "Shaft")
    {
        const int n = 40; var v = new List<Vector3>(); var nn = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
        for (int j = 0; j <= 1; j++) for (int i = 0; i <= n; i++) { float a = Mathf.PI * 2 * i / n; var r = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); v.Add((j == 0 ? Vector3.up * .05f : -dir * tall) + r * (j == 0 ? foot : head)); nn.Add(r); uv.Add(new Vector2(0, j)); }
        for (int i = 0; i < n; i++) tri.AddRange(new[] { i, i + n + 1, i + 1, i + 1, i + n + 1, i + n + 2 }); var m = new Mesh { name = name }; m.SetVertices(v); m.SetNormals(nn); m.SetUVs(0, uv); m.SetTriangles(tri, 0); return Save(m, name + ".asset");
    }

    static Light Lamp(string n, Vector3 at, Color c, float power, float range) { var l = new GameObject(n).AddComponent<Light>(); l.type = LightType.Point; l.transform.position = at; l.color = c; l.intensity = power; l.range = range; l.shadows = LightShadows.None; return l; }

    /// The ground slab under the hall ends at the hall's own wall on the entrance side. As modelled it lay across the stairs from the lab at chest height.
    static void Bed()
    {
        var g = GameObject.Find("COL_bed"); if (!g) throw new Exception("No ground slab in the hall"); UnityEngine.Object.DestroyImmediate(g.GetComponent<MeshCollider>()); var at = new GameObject("Ground slab") { layer = Solid }; at.transform.SetParent(g.transform.parent, false); at.transform.position = new Vector3(0, -.92f, 3.55f); at.AddComponent<BoxCollider>().size = new Vector3(40, 1, 32.9f);
    }

    static GameObject Part(GameObject hall, string name) { var t = hall.GetComponentsInChildren<Transform>(true).FirstOrDefault(x => x.name == name); if (!t) throw new Exception("Missing in the hall: " + name); return t.gameObject; }

    /// Turns an imported room set into game objects: colliders apart, paints with baked contact shadow, flat things without shadows.
    static void Paint(GameObject set, Dictionary<Material, Material> baked, Transform solid)
    {
        foreach (var r in set.GetComponentsInChildren<MeshRenderer>())
        {
            var g = r.gameObject; if (g.name.StartsWith("COL_")) { g.layer = g.name.StartsWith("COL_cam") ? Solid + 1 : Solid; g.AddComponent<MeshCollider>().sharedMesh = g.GetComponent<MeshFilter>().sharedMesh; UnityEngine.Object.DestroyImmediate(r); g.transform.SetParent(solid, true); continue; }
            if (g.name == "Lid") { r.shadowCastingMode = ShadowCastingMode.ShadowsOnly; continue; } if (g.name == "Water" || g.name.StartsWith("Decals") || g.name.StartsWith("Growth")) { r.shadowCastingMode = ShadowCastingMode.Off; continue; }
            r.sharedMaterials = Shaded(r, baked);
        }
    }
    /// A big outdoor room falls into blocks of its ground, so that every block has its own nearest lamps (eight for each object) and what is behind the camera isn't drawn.
    static void Blocks(GameObject set, float size)
    {
        string store = Gen + set.name + "Blocks.asset"; AssetDatabase.DeleteAsset(store); bool first = true;
        foreach (var f in set.GetComponentsInChildren<MeshFilter>(true).Where(x => x.name.StartsWith("Room_") && x.name != "Room_City" && x.name != "Room_Sea").ToArray())
        {
            var m = f.sharedMesh; var r = f.GetComponent<MeshRenderer>(); var mats = r.sharedMaterials; var v = m.vertices; var n = m.normals; var uv = m.uv; var c = m.colors32; var x = f.transform.localToWorldMatrix; var lo = r.bounds.min; var span = r.bounds.size; int nx = Mathf.Max(1, Mathf.RoundToInt(span.x / size)), nz = Mathf.Max(1, Mathf.RoundToInt(span.z / size)); if (nx * nz == 1) continue;
            var cells = new Dictionary<int, Dictionary<int, List<int>>>(); for (int k = 0; k < m.subMeshCount; k++) { var t = m.GetTriangles(k); for (int i = 0; i < t.Length; i += 3) { var p = x.MultiplyPoint3x4((v[t[i]] + v[t[i + 1]] + v[t[i + 2]]) / 3); int cell = Mathf.Clamp((int)((p.x - lo.x) / span.x * nx), 0, nx - 1) + nx * Mathf.Clamp((int)((p.z - lo.z) / span.z * nz), 0, nz - 1); if (!cells.TryGetValue(cell, out var of)) cells[cell] = of = new Dictionary<int, List<int>>(); if (!of.TryGetValue(k, out var l)) of[k] = l = new List<int>(); l.Add(t[i]); l.Add(t[i + 1]); l.Add(t[i + 2]); } }
            foreach (var cell in cells)
            {
                var at = new Dictionary<int, int>(); var from = new List<int>(); var parts = new List<int[]>(); foreach (var k in cell.Value.Keys.OrderBy(q => q)) parts.Add(cell.Value[k].Select(i => { if (!at.TryGetValue(i, out int j)) { at[i] = j = from.Count; from.Add(i); } return j; }).ToArray());
                var b = new Mesh { name = f.name + "_" + cell.Key, indexFormat = IndexFormat.UInt32 }; b.vertices = from.Select(i => v[i]).ToArray(); b.normals = from.Select(i => n[i]).ToArray(); b.uv = from.Select(i => uv[i]).ToArray(); if (c.Length == v.Length) b.colors32 = from.Select(i => c[i]).ToArray(); b.subMeshCount = parts.Count; for (int k = 0; k < parts.Count; k++) b.SetTriangles(parts[k], k); b.RecalculateBounds();
                if (first) { AssetDatabase.CreateAsset(b, store); first = false; } else AssetDatabase.AddObjectToAsset(b, store); var g = new GameObject(b.name); g.transform.SetParent(f.transform, false); g.AddComponent<MeshFilter>().sharedMesh = b; var q2 = g.AddComponent<MeshRenderer>(); q2.sharedMaterials = cell.Value.Keys.OrderBy(q => q).Select(k => mats[k]).ToArray(); q2.shadowCastingMode = r.shadowCastingMode;
            }
            Debug.Log($"BLOCKS {f.name} {cells.Count}"); UnityEngine.Object.DestroyImmediate(r); UnityEngine.Object.DestroyImmediate(f);
        }
        AssetDatabase.SaveAssets();
    }
    static Material[] Shaded(Renderer r, Dictionary<Material, Material> baked) => r.sharedMaterials.Select(m => { if (!m) throw new Exception("Missing material on " + r.name); if (!baked.TryGetValue(m, out var b)) { b = new Material(m) { name = m.name + "_hall" }; b.SetFloat("_Baked", 1); baked[m] = Save(b, b.name + ".mat"); } return b; }).ToArray();

    // Small things that break (props.py): every kind whole, and the pieces it was cut into.
    [Serializable] class Kind_ { public string name, stuff; public float radius, tall; }
    [Serializable] class Kinds_ { public Kind_[] kinds; }
    [Serializable] class Prop_ { public string kind, room; public float[] at, fwd, up; public float scale; }
    static Props PropSet(Dictionary<Material, Material> baked)
    {
        var data = JsonUtility.FromJson<Kinds_>(File.ReadAllText(Bits.Replace(".fbx", ".json"))); var src = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Bits)); var found = src.GetComponentsInChildren<MeshFilter>(true).ToDictionary(f => f.name); string store = Gen + "Props.asset"; AssetDatabase.DeleteAsset(store); bool first = true;
        Props.Bit Take(string n, bool middle)
        {
            // Out of the model file's own axes, and every piece around its own middle, so that it can tumble
            if (!found.TryGetValue(n, out var f)) return null; var m = UnityEngine.Object.Instantiate(f.sharedMesh); m.name = n; var x = f.transform.localToWorldMatrix; var v = m.vertices.Select(p => x.MultiplyPoint3x4(p)).ToArray(); var at = Vector3.zero; if (middle) { var b = new Bounds(v[0], Vector3.zero); foreach (var p in v) b.Encapsulate(p); at = b.center; }
            m.vertices = v.Select(p => p - at).ToArray(); m.normals = m.normals.Select(q => x.MultiplyVector(q).normalized).ToArray(); m.tangents = null; m.RecalculateBounds(); if (first) { AssetDatabase.CreateAsset(m, store); first = false; } else AssetDatabase.AddObjectToAsset(m, store); return new Props.Bit { mesh = m, mats = Shaded(f.GetComponent<Renderer>(), baked), at = at };
        }
        var set = new GameObject("Props").AddComponent<Props>(); set.kinds = data.kinds.Select(k => { var bits = new List<Props.Bit>(); for (int i = 0; ; i++) { var b = Take(k.name + "__" + i, k.stuff != "tin"); if (b == null) break; bits.Add(b); } return new Props.Kind { name = k.name, stuff = k.stuff, radius = k.radius, tall = k.tall, whole = Take(k.name + "__w", false) ?? throw new Exception("No prop " + k.name), bits = bits.ToArray() }; }).ToArray();
        UnityEngine.Object.DestroyImmediate(src); AssetDatabase.SaveAssets(); return set;
    }
    /// Things you could walk into have something to walk into; cups and fruit don't.
    static readonly Dictionary<string, Vector3> Body = new Dictionary<string, Vector3> { { "box", new Vector3(.62f, .34f, .44f) }, { "keg", new Vector3(.48f, .66f, .48f) }, { "pot", new Vector3(.40f, .40f, .40f) }, { "vase", new Vector3(.20f, .42f, .20f) } };
    static void Place(Props set, Prop_ p, Transform root, bool sun)
    {
        var k = set.kinds.First(q => q.name == p.kind); var g = new GameObject("Prop " + p.kind); g.transform.SetPositionAndRotation(V3(p.at), Quaternion.LookRotation(V3(p.fwd), V3(p.up))); g.transform.localScale = Vector3.one * p.scale; g.transform.SetParent(root, true); g.AddComponent<MeshFilter>().sharedMesh = k.whole.mesh; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterials = k.whole.mats; r.shadowCastingMode = sun && k.tall * p.scale > .24f ? ShadowCastingMode.On : ShadowCastingMode.Off;
        var b = g.AddComponent<Breakable>(); b.kind = p.kind; if (Body.TryGetValue(p.kind, out var size)) { g.layer = Solid; var c = g.AddComponent<BoxCollider>(); c.size = size; c.center = Vector3.up * size.y / 2; b.body = c; }
    }

    // What lab.py says about the lab: lamps, things to use, robots, the test route. Its axes are x right, y towards the gate, z up.
    [Serializable] class Lamp_ { public float[] at, colour; public float power, reach; public string kind, tube; }
    [Serializable] class Spot_ { public string kind, text, name, thing; public float[] at; public float yaw; }
    [Serializable] class Foe_ { public string kind, room; public float[] at; public float yaw, hold; }
    [Serializable] class Room_ { public string name; public float[] lo, hi; }
    [Serializable] class Point_ { public float[] at; }
    [Serializable] class View_ { public string name; public float[] eye, look; }
    [Serializable] class Lab_ { public Lamp_[] lamps; public Spot_[] spots; public Foe_[] foes; public Room_[] rooms; public Point_[] route; public View_[] views; public Prop_[] props; }
    static Vector3 V3(float[] a) => new Vector3(a[0], a[2], a[1]);

    /// The lift of Cathedral Heights: its cabin and its two gates get colliders of their own, and the lever in the cabin rides along.
    static void MakeLift(Game game, GameObject set, List<Spot> spots)
    {
        var lever = spots.First(x => x.kind == "lift"); var at = lever.transform.position; var g = new GameObject("Lift"); g.transform.position = at; g.transform.SetParent(set.transform, true); var lift = g.AddComponent<Lift>(); lift.game = game; lift.top = at.y; lift.bottom = at.y - 10;
        var cab = new GameObject("Cabin"); cab.layer = Solid; cab.transform.position = at; cab.transform.SetParent(g.transform, true); Part(set, "LiftCab").transform.SetParent(cab.transform, true); lever.transform.SetParent(cab.transform, true); lift.cab = cab.transform; lift.lever = lever;
        BoxCollider Box(Vector3 c, Vector3 s) { var b = cab.AddComponent<BoxCollider>(); b.center = c; b.size = s; return b; }
        Box(new Vector3(0, -.15f, 0), new Vector3(2.72f, .36f, 2.9f)); Box(new Vector3(0, 2.5f, 0), new Vector3(2.72f, .2f, 2.9f)); foreach (float s in new[] { -1f, 1f }) Box(new Vector3(s * 1.32f, 1.2f, 0), new Vector3(.12f, 2.4f, 2.9f)); Box(new Vector3(1.08f, .6f, .92f), new Vector3(.28f, 1.2f, .26f));
        lift.doors = new[] { Box(new Vector3(0, 1.2f, -1.42f), new Vector3(2.7f, 2.4f, .1f)), Box(new Vector3(0, 1.2f, 1.42f), new Vector3(2.7f, 2.4f, .1f)) }; foreach (var d in lift.doors) d.enabled = false;
        foreach (var l in set.GetComponentsInChildren<Light>(true)) if (Vector3.Distance(l.transform.position, at + Vector3.up * 1.9f) < .2f) l.transform.SetParent(cab.transform, true);
        lift.gates = new Transform[2]; lift.calls = new Spot[2]; for (int i = 0; i < 2; i++) { var p = Part(set, "LiftGate_" + i); p.layer = Solid; p.AddComponent<BoxCollider>(); lift.gates[i] = p.transform; lift.calls[i] = spots.First(x => x.title == "Lift " + i); }
        g = new GameObject("Street gate"); g.transform.SetParent(set.transform, true); g.AddComponent<StreetGate>().game = game;
    }

    /// The places around the hall: the lab below it and the square above. Both come as a model and a list of what belongs in it.
    static void Areas(Game game, GameObject hall, Dictionary<Material, Material> baked, Light sun)
    {
        var world = game.gameObject.AddComponent<World>(); game.world = world; world.sun = sun; var rooms = new List<Room>(); string[] open = { "Way", "Terrace", "Arcade", "Tram", "Square", "Harbor", "City", "Climb", "Lane", "Ringers", "Ledge", "Close", "Hill" }; var sees = new Dictionary<string, string[]> { { "Home", new[] { "Corridor", "Gallery", "Store" } }, { "Corridor", new[] { "Home", "Gallery", "Store", "Canteen", "Stairs" } }, { "Gallery", new[] { "Corridor", "Store", "Canteen", "Stairs", "Home" } }, { "Store", new[] { "Gallery", "Corridor", "Home" } }, { "Canteen", new[] { "Gallery", "Corridor", "Stairs", "Hall", "Way", "Terrace" } }, { "Stairs", new[] { "Canteen", "Gallery", "Hall", "Way", "Terrace" } }, { "Hall", new[] { "Stairs", "Canteen", "Gallery", "Way", "Terrace" } }, { "Way", new[] { "Hall", "Stairs", "Canteen" }.Concat(open).ToArray() }, { "Terrace", new[] { "Hall", "Stairs" }.Concat(open).ToArray() }, { "Close", new[] { "Nave" }.Concat(open).ToArray() }, { "Nave", new[] { "Close", "Climb", "Square", "Terrace", "City" } } };      // checked with Tools/art/sweep.py
        // Harbor Works is seen from the square through the gate and down the street; the arcade and the tram stop never look that way
        string[] quays = { "Quay", "Steps", "Shed", "Pier", "Ship", "Office", "Wharf", "Mole", "Yard", "Sea" };
        foreach (var r in open) sees[r] = (sees.TryGetValue(r, out var had) ? had : open).Concat(r == "Harbor" || r == "Square" || r == "Terrace" || r == "Ledge" || r == "Climb" || r == "Close" ? quays : new string[0]).ToArray();
        foreach (var r in quays) sees[r] = quays.Concat(new[] { "Harbor", "Square", "City", "Ledge", "Close", "Hill" }).ToArray();
        var spots = new List<Spot>(); var route = new List<Vector3>(); var names = new List<string>(); var from = new List<Vector3>(); var to = new List<Vector3>(); var small = new List<Small>(); var rc = Controller("Polisher"); var post = Controller("Courier"); var band = Controller("Drummer"); var pack = Controller("Scuff"); var can = AssetDatabase.LoadAssetAtPath<GameObject>(Can); if (!can) throw new Exception("No canister"); int n = 0; var things = PropSet(baked);
        foreach (var (path, called) in new[] { (Below, "Lab"), (Above, "Square"), (Heights, "Heights"), (Docks, "Docks") })
        {
            var data = JsonUtility.FromJson<Lab_>(File.ReadAllText(path.Replace(".fbx", ".json"))); var lab = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(path)); PrefabUtility.UnpackPrefabInstance(lab, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); lab.name = called; var solid = new GameObject(called + " solid").transform; solid.SetParent(lab.transform, false); Paint(lab, baked, solid); bool up = called != "Lab"; if (up) Blocks(lab, 15); if (called == "Square") { game.square = lab; game.squareFrom = route.Count; } else if (called == "Lab") if (!up) game.lab = lab;
            foreach (var r in data.rooms)
            {
                var root = new GameObject("Room " + r.name); root.transform.SetParent(lab.transform, false); foreach (var p in new[] { "Room_", "Decals_", "Growth_" }) { var t = lab.GetComponentsInChildren<Transform>(true).FirstOrDefault(x => x.name == p + r.name); if (t) t.SetParent(root.transform, true); }
                var b = new Bounds(); b.SetMinMax(V3(r.lo), V3(r.hi)); var q = new Room { name = r.name, space = b, root = root, sees = sees.TryGetValue(r.name, out var s) ? s : open, sunny = up || r.name == "Stairs", outside = up && r.name != "Way" && r.name != "Shed" && r.name != "Office" && r.name != "Ringers" && r.name != "Nave", docks = called == "Docks" }; rooms.Add(q);
                if (q.outside) { q.sky = C(.155f, .188f, .195f); q.side = C(.135f, .158f, .164f); q.ground = C(.098f, .098f, .084f); q.haze = C(.175f, .215f, .212f); q.thick = .0155f; q.day = .85f; }
                else if (r.name == "Canteen") { q.sky = C(.155f, .128f, .098f); q.side = C(.125f, .102f, .077f); q.ground = C(.112f, .09f, .068f); q.haze = C(.07f, .055f, .040f); q.thick = .014f; }
                else if (r.name == "Home") { q.sky = C(.150f, .145f, .125f); q.side = C(.118f, .112f, .096f); q.ground = C(.100f, .092f, .076f); q.haze = C(.052f, .052f, .042f); q.thick = .016f; }
                else if (r.name == "Gallery") { q.sky = C(.088f, .118f, .134f); q.side = C(.072f, .096f, .108f); q.ground = C(.066f, .074f, .072f); q.haze = C(.034f, .054f, .064f); q.thick = .024f; }      // cold blue from the shaft
                else if (r.name == "Stairs" || r.name == "Way") { q.sky = C(.092f, .110f, .112f); q.side = C(.074f, .090f, .092f); q.ground = C(.067f, .069f, .062f); q.haze = C(.030f, .042f, .044f); q.thick = .024f; }      // tight and dark before the square opens
                else { q.sky = C(.100f, .120f, .118f); q.side = C(.080f, .095f, .094f); q.ground = C(.073f, .074f, .066f); q.haze = C(.036f, .050f, .050f); q.thick = .024f; }
                if (r.name == "Arcade") { q.sky = C(.110f, .138f, .118f); q.side = C(.112f, .130f, .112f); q.ground = C(.076f, .080f, .062f); q.haze = C(.140f, .178f, .160f); }      // green, through the leaves
                if (called == "Heights") { q.sky = C(.142f, .184f, .212f); q.side = C(.118f, .148f, .168f); q.ground = C(.086f, .092f, .088f); q.haze = C(.160f, .206f, .226f); q.thick = .0165f; }      // cold and blue, with the wind in it
                if (r.name == "Nave") { q.sky = C(.076f, .094f, .108f); q.side = C(.064f, .077f, .086f); q.ground = C(.058f, .060f, .056f); q.haze = C(.050f, .066f, .076f); q.thick = .019f; }      // dark, but for the shaft through the vault and the candles
                if (r.name == "Lane") { q.sky = C(.104f, .134f, .154f); q.side = C(.090f, .112f, .126f); q.ground = C(.070f, .076f, .072f); q.haze = C(.116f, .150f, .168f); }      // the lane is narrow and dark before the ledge opens
                if (r.name == "Ringers") { q.sky = C(.092f, .110f, .118f); q.side = C(.082f, .096f, .100f); q.ground = C(.070f, .070f, .060f); q.haze = C(.074f, .092f, .098f); q.thick = .020f; }
                // Harbor Works: dull orange in sea mist, as if the last light came from behind the haze. The shed is a dark box, the office the one warm room
                if (called == "Docks") { q.sky = C(.150f, .146f, .136f); q.side = C(.138f, .126f, .110f); q.ground = C(.092f, .084f, .070f); q.haze = C(.236f, .196f, .150f); q.thick = .0135f; q.day = .70f; }
                if (r.name == "Harbor") { q.sky = C(.152f, .168f, .166f); q.side = C(.136f, .142f, .136f); q.ground = C(.095f, .091f, .077f); q.haze = C(.205f, .205f, .180f); q.thick = .0140f; q.day = .78f; }
                if (r.name == "Shed") { q.sky = C(.088f, .088f, .080f); q.side = C(.076f, .072f, .062f); q.ground = C(.062f, .056f, .046f); q.haze = C(.120f, .098f, .074f); q.thick = .0200f; }
                if (r.name == "Office") { q.sky = C(.140f, .116f, .088f); q.side = C(.112f, .092f, .070f); q.ground = C(.094f, .076f, .056f); q.haze = C(.100f, .078f, .056f); q.thick = .0140f; }
                if (r.name == "Tram") { q.sky = C(.128f, .144f, .136f); q.side = C(.110f, .124f, .117f); q.ground = C(.084f, .082f, .068f); q.haze = C(.130f, .152f, .144f); }
            }
            Transform In(Vector3 p) { Room best = null; float near = 1e9f; foreach (var q in rooms) { if (!q.root.transform.IsChildOf(lab.transform)) continue; float k = q.space.SqrDistance(p); if (k < near) { near = k; best = q; } } return best.root.transform; }
            foreach (var l in data.lamps)
            {
                var at = V3(l.at); string where = In(at).name.Substring(5); float more = where == "Tram" || where == "Way" ? 1.9f : where == "Corridor" || where == "Gallery" || where == "Store" || where == "Stairs" ? 1.75f : where == "Arcade" || where == "Shed" ? 1.5f : where == "Office" ? 1.3f : 1; var lamp = Lamp("Lamp", at, new Color(l.colour[0], l.colour[1], l.colour[2]), l.power * more, l.reach); lamp.transform.SetParent(In(at), true);      // little light in the room, more from its lamps
                if (l.kind == "spark") lamp.gameObject.AddComponent<Sparker>().glow = lamp;
                if (l.kind == "flicker") { var k = lamp.gameObject.AddComponent<Flicker>(); k.lamp = lamp; var tube = Part(lab, l.tube); k.tube = tube.GetComponent<Renderer>(); tube.transform.SetParent(In(at), true); }
                if (l.kind == "shaft") { bool big = l.reach > 8; var s = new GameObject("Shaft"); s.AddComponent<MeshFilter>().sharedMesh = Shaft(Vector3.down, big ? 1.25f : .62f, big ? 1.0f : .55f, big ? 6.0f : 5.2f, "Shaft" + n++); s.transform.position = new Vector3(at.x, -5.38f, at.z); var sr = s.AddComponent<MeshRenderer>(); sr.sharedMaterial = Effect("Shaft_lab", null, new Color(.78f, .92f, .95f, .075f), true, true); sr.shadowCastingMode = ShadowCastingMode.Off; s.transform.SetParent(In(at), true); }
            }
            foreach (var p in data.props) Place(things, p, rooms.First(q => q.name == p.room).root.transform, up); Debug.Log($"PROPS {called} {data.props.Length}");
            foreach (var q in data.spots)
            {
                var g = new GameObject("Spot " + q.kind); g.transform.SetPositionAndRotation(V3(q.at), Quaternion.Euler(0, q.yaw, 0)); var s = g.AddComponent<Spot>(); s.kind = q.kind; s.title = q.name; s.text = q.text; g.transform.SetParent(lab.transform, true); if (q.kind == "hatch" || q.kind == "bolt" || q.kind == "float") { s.thing = Part(lab, q.kind == "float" ? q.thing : q.name); if (q.kind == "hatch") { s.thing.layer = Solid; s.thing.AddComponent<BoxCollider>(); } } if (q.kind == "note" && !string.IsNullOrEmpty(q.thing)) s.thing = Part(lab, q.thing); if (q.kind == "latch") s.thing = Part(lab, q.name + "_lock"); if (q.kind == "clock") s.reach = 1.5f; if (q.kind == "note" || q.kind == "radio") s.reach = 1.9f; spots.Add(s);
            }
            if (called == "Heights") MakeLift(game, lab, spots);
            void Swings(string name, string key, string wall, Vector3 away) { var g = new GameObject(name); g.transform.SetParent(lab.transform, false); var w = g.AddComponent<Gates>(); w.key = key; w.away = away; w.bolt = Part(lab, name + "_lock"); w.solid = Part(lab, wall).GetComponent<Collider>(); for (int i = 0; i < 2; i++) w.leaves[i] = Part(lab, name + "_" + i).transform; }
            if (called == "Square") Swings("HarborGate", "Marshal", "COL_harborgate", Vector3.left);      // the way to the harbor opens when the Grand Marshal is down
            if (called == "Docks")
            {
                Swings("QuayGate", "QuayGate", "COL_quaygate", Vector3.forward); var sea = rooms.First(q => q.name == "Sea").root.transform; foreach (var p in new[] { "Water", "CraneBase", "CraneTop" }) Part(lab, p).transform.SetParent(sea, true); var top = Part(lab, "CraneTop"); top.AddComponent<Crane>().middle = Part(lab, "CraneBase").GetComponent<Renderer>().bounds.center;
            }
            if (called == "Square")
            {
                // The float that rolls aside takes its key, its bolt and what stops you at it along
                var f = Part(lab, "Float"); var on = f.AddComponent<Float>(); on.key = Part(lab, "FloatKey").transform; on.way = -spots.First(x => x.kind == "float").transform.right; f.transform.SetParent(In(f.GetComponent<Renderer>().bounds.center), true); on.key.SetParent(f.transform, true); Part(lab, "FloatBolt").transform.SetParent(f.transform, true); foreach (var c in solid.Cast<Transform>().Where(x => x.name.Contains("_float")).ToArray()) c.SetParent(f.transform, true); game.wagon = on;
            }
            // the test walk ends in front of the Grand Marshal's gate
            if (called == "Lab" || called == "Square") route.AddRange(data.route.Select(x => V3(x.at))); names.AddRange(data.views.Select(x => (called == "Docks" ? "sq_ha_" : called == "Heights" ? "hi_" : up ? "sq_" : "") + x.name)); from.AddRange(data.views.Select(x => V3(x.eye))); to.AddRange(data.views.Select(x => V3(x.look)));
            small.AddRange(data.foes.Select(x => { Small p; if (x.kind == "Courier") { var k = Spawn<Courier>("Courier", V3(x.at) + Vector3.up * .03f, x.yaw, .40f, 1.9f, post, 60); k.canister = can; p = k; } else if (x.kind == "Marshal") p = Spawn<Marshal>("Marshal", V3(x.at) + Vector3.up * .03f, x.yaw, .62f, 2.6f, Controller("Marshal"), 900); else if (x.kind == "Stevedore") p = Stevedore(V3(x.at), x.yaw, new Vector2(15, 13)); else if (x.kind == "Stevedore") p = Stevedore(V3(x.at), x.yaw, new Vector2(15, 13)); else if (x.kind == "Bellringer") p = Bellringer(V3(x.at), x.yaw, V3(x.at) + new Vector3(0, 0, -4), new Vector2(10, 11)); else if (x.kind == "Drummer") p = Spawn<Drummer>("Drummer", V3(x.at) + Vector3.up * .03f, x.yaw, .44f, 2.0f, band, 130); else if (x.kind == "Scuff") p = Spawn<Scuff>("Scuff", V3(x.at) + Vector3.up * .03f, x.yaw, .30f, .95f, pack, 18); else p = Spawn<Polisher>("Polisher", V3(x.at) + Vector3.up * .03f, x.yaw, .42f, 1.85f, rc, 75); p.hold = x.hold; p.transform.SetParent(lab.transform, true); return p; }));
        }
        var hb = new Bounds(); hb.SetMinMax(new Vector3(-13, -1.5f, -12.1f), new Vector3(13, 20, 12.1f)); rooms.Add(new Room { name = "Hall", space = hb, root = hall, sees = sees["Hall"], sunny = true, sky = C(.165f, .205f, .215f), side = C(.135f, .16f, .165f), ground = C(.125f, .12f, .10f), haze = RenderSettings.fogColor, thick = RenderSettings.fogDensity }); world.rooms = rooms.ToArray();
        var dark = GameObject.CreatePrimitive(PrimitiveType.Quad); UnityEngine.Object.DestroyImmediate(dark.GetComponent<Collider>()); dark.name = "Dark"; dark.transform.SetPositionAndRotation(new Vector3(0, 2.7f, 12.5f), Quaternion.Euler(0, 180, 0)); dark.transform.localScale = new Vector3(4.6f, 6.4f, 1); dark.GetComponent<Renderer>().sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(Gen + "pupil.mat"); dark.GetComponent<Renderer>().shadowCastingMode = ShadowCastingMode.Off; dark.SetActive(false); world.dark = dark;
        game.spots = spots.ToArray(); game.route = route.ToArray(); game.viewNames = names.ToArray(); game.viewFrom = from.ToArray(); game.viewTo = to.ToArray(); game.robots = small.ToArray();
    }
    static Color C(float r, float g, float b) => new Color(r, g, b);

    static void Scene()
    {
        AssetDatabase.DeleteAsset(Gen + "Fight.unity"); var mats = Materials(); foreach (var p in new[] { World, Who + "Hero.fbx", Who + "Mason.fbx", Who + "Polisher.fbx", Who + "Courier.fbx", Who + "Drummer.fbx", Who + "Scuff.fbx", Who + "Marshal.fbx", Who + "Stevedore.fbx", Who + "Bellringer.fbx", Kit, Can, Below, Above, Docks, Heights, Bits, Armour, Weapons }) Remap(p, mats);
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); var baked = new Dictionary<Material, Material>();
        var hall = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(World)); PrefabUtility.UnpackPrefabInstance(hall, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); Transform gate = null;
        Paint(hall, baked, new GameObject("Hall solid").transform); Bed(); gate = Part(hall, "Gate").transform; gate.gameObject.layer = Solid; gate.gameObject.AddComponent<BoxCollider>(); var entrance = Part(hall, "Entrance"); entrance.layer = Solid; entrance.AddComponent<BoxCollider>(); var root = hall.transform;
        int nth = 0; foreach (var (a, r) in new[] { (28f, 7.5f), (-34f, 7.6f), (163f, 7.5f) })      // the same places as in hall.py; edges too tall to step onto
        {
            var g = new GameObject("Stack edge") { layer = Solid }; var q = Quaternion.Euler(0, a, 0); g.transform.SetPositionAndRotation(q * new Vector3(0, .9f, r), q); var box = g.AddComponent<BoxCollider>(); box.size = new Vector3(1.1f, 1.8f, 1.1f);
            var s = g.AddComponent<Stack>(); s.edge = box; s.whole = Part(hall, "Stack_" + nth); s.broken = Part(hall, "Rubble_" + nth); nth++;
        }
        if (!gate) throw new Exception("No gate in the hall");

        var down = -new Vector3(.38f, 1, .15f).normalized; var sun = new GameObject("Daylight").AddComponent<Light>(); sun.type = LightType.Directional; sun.transform.rotation = Quaternion.LookRotation(down); sun.color = new Color(1, .945f, .84f); sun.intensity = 1.75f; sun.shadows = LightShadows.Soft; sun.shadowStrength = 1; sun.shadowBias = .03f; sun.shadowNormalBias = .3f;
        // Two lamps still work and one is failing; the other five are dead
        foreach (var (a, x, power) in new[] { (45f, -3.4f, 1.7f), (225f, 3.4f, 1.7f), (135f, 3.4f, 1.9f) })
        {
            var l = Lamp("Wall lamp", Quaternion.Euler(0, a, 0) * new Vector3(x, 2.7f, 10.7f), new Color(.80f, .94f, .88f), power, 7); l.transform.SetParent(root, true); if (a == 135) { var k = l.gameObject.AddComponent<Flicker>(); k.lamp = l; k.tube = Part(hall, "Tube").GetComponent<Renderer>(); }
        }
        // Torn cables that still spark: the same three places as in hall.py
        foreach (var (a, x) in new[] { (45f, 2.9f), (225f, -2f), (270f, 1.5f) }) { var l = Lamp("Torn cable", Quaternion.Euler(0, a, 0) * new Vector3(x, 2.5f, 11.2f), new Color(1, .74f, .42f), 0, 5); l.transform.SetParent(root, true); l.gameObject.AddComponent<Sparker>().glow = l; }
        var shaft = new GameObject("Shaft"); shaft.AddComponent<MeshFilter>().sharedMesh = Shaft(down); var sr = shaft.AddComponent<MeshRenderer>(); sr.sharedMaterial = Effect("Shaft_light", null, new Color(.93f, .95f, .84f, .085f), true, true); sr.shadowCastingMode = ShadowCastingMode.Off; shaft.transform.SetParent(root, true);
        RenderSettings.skybox = Save(new Material(Shader.Find("Boltwatch/Sky")), "Sky.mat"); RenderSettings.fog = true; RenderSettings.fogMode = FogMode.ExponentialSquared; RenderSettings.fogColor = new Color(.105f, .15f, .155f); RenderSettings.fogDensity = .021f; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.black; RenderSettings.sun = sun;

        var dot = new Texture2D(8, 8, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, name = "Puff" }; for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++) { float d = new Vector2(x - 3.5f, y - 3.5f).magnitude; dot.SetPixel(x, y, new Color(1, 1, 1, d < 2.4f ? 1 : d < 3.4f ? .6f : d < 4.1f ? .25f : 0)); } dot.Apply(); Save(dot, "Puff.asset");
        var fx = new GameObject("Effects").AddComponent<FX>(); fx.soft = Effect("Soft", dot, new Color(1, 1, 1, .75f), false); fx.pixel = Effect("Pixel", null, Color.white, false); fx.behind = Save(new Material(Shader.Find("Boltwatch/Behind")), "Behind.mat");
        var mason = Spawn<Mason>("Mason", Vector3.zero, 18, 1.1f, 3.0f, Controller("Mason"), 700); var hero = Spawn<Hero>("Hero", new Vector3(0, .03f, -8.9f), 0, .30f, 1.68f, Controller("Hero"), 100); Clothes(hero); Hang(hero); mason.leash = new GameObject("Centre").transform; foreach (var r in mason.GetComponentsInChildren<Renderer>()) { if (r.name == "ChestPlate") mason.plate = r; if (r.name == "Emblem") mason.emblem = r; } if (!mason.plate || !mason.emblem) throw new Exception("Mason's chest plate or emblem is missing");

        var cam = new GameObject("Camera") { tag = "MainCamera" }.AddComponent<Camera>(); cam.nearClipPlane = .08f; cam.farClipPlane = 120; cam.allowHDR = true; cam.gameObject.AddComponent<AudioListener>(); cam.GetUniversalAdditionalCameraData().renderPostProcessing = true; cam.transform.position = new Vector3(0, 2, -11); var rig = cam.gameObject.AddComponent<Rig>(); rig.cam = cam;
        var prof = Save(ScriptableObject.CreateInstance<VolumeProfile>(), "Look.asset"); T Add<T>() where T : VolumeComponent { var c = prof.Add<T>(true); AssetDatabase.AddObjectToAsset(c, prof); return c; }
        Add<Tonemapping>().mode.value = TonemappingMode.Neutral; var bl = Add<Bloom>(); bl.intensity.value = .35f; bl.threshold.value = 1.05f; bl.scatter.value = .6f; var vg = Add<Vignette>(); vg.intensity.value = .31f; vg.smoothness.value = .45f; var ca = Add<ColorAdjustments>(); ca.postExposure.value = .05f; ca.contrast.value = 12; ca.saturation.value = 4; EditorUtility.SetDirty(prof); var vol = new GameObject("Look").AddComponent<Volume>(); vol.isGlobal = true; vol.sharedProfile = prof;

        var game = new GameObject("Game").AddComponent<Game>(); game.hero = hero; game.mason = mason; game.rig = rig; game.gate = gate; game.sound = new GameObject("Sound").AddComponent<Sound>(); game.hud = new GameObject("Interface", typeof(RectTransform)).AddComponent<Hud>(); game.look = vol; game.menu = new GameObject("Menu", typeof(RectTransform)).AddComponent<Menu>(); game.hud.font = AssetDatabase.LoadAssetAtPath<Font>("Assets/Fonts/Jersey15.ttf"); var sp = new GameObject("Speaker").transform; sp.position = Quaternion.Euler(0, 135, 0) * new Vector3(0, 4.5f, 11); game.speaker = sp; game.entrance = entrance.transform; Areas(game, hall, baked, sun);
        EditorSceneManager.SaveScene(scene, Gen + "Fight.unity"); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(Gen + "Fight.unity", true) }; AssetDatabase.SaveAssets(); Debug.Log("SCENE DONE");
    }

    public static void All()
    {
        Directory.CreateDirectory(Gen); Scene(); var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, "-buildOut"); if (i < 0 || i + 1 >= a.Length) throw new Exception("Say where the build goes: -buildOut folder"); var dir = a[i + 1];
        var rep = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { Gen + "Fight.unity" }, locationPathName = Path.Combine(dir, "Boltwatch.exe"), target = BuildTarget.StandaloneWindows64, options = BuildOptions.None });
        Debug.Log($"BUILD {rep.summary.result} errors {rep.summary.totalErrors} size {rep.summary.totalSize / 1048576} MB"); if (rep.summary.result != BuildResult.Succeeded) EditorApplication.Exit(3);
    }
}
