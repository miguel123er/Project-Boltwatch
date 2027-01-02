using System.Linq;
using UnityEditor;
using UnityEngine;

/// Import rules: crisp pixel paint, and characters whose clips follow the timing file beside them.
public class Imports : AssetPostprocessor
{
    public override uint GetVersion() => 7;
    void OnPreprocessTexture()
    {
        var t = (TextureImporter)assetImporter; t.textureType = TextureImporterType.Default; t.filterMode = FilterMode.Point; t.textureCompression = TextureImporterCompression.Uncompressed; t.mipmapEnabled = true; t.wrapMode = TextureWrapMode.Repeat; t.alphaIsTransparency = true; t.npotScale = TextureImporterNPOTScale.None; t.anisoLevel = 4;
        if (assetPath.Contains("emblem") || assetPath.Contains("decal") || assetPath.Contains("ivy") || assetPath.Contains("fern") || assetPath.Contains("leaves") || assetPath.Contains("palm") || assetPath.Contains("bunting") || assetPath.Contains("banner")) { t.wrapMode = TextureWrapMode.Clamp; t.mipMapsPreserveCoverage = true; t.alphaTestReferenceValue = .5f; }
    }
    void OnPreprocessModel()
    {
        var m = (ModelImporter)assetImporter; bool who = assetPath.Contains("/Characters/"), worn = assetPath.Contains("/Armour/"); m.globalScale = 1; m.importCameras = m.importLights = false; m.importBlendShapes = false; m.materialImportMode = ModelImporterMaterialImportMode.ImportStandard; m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.None; m.isReadable = who || worn || assetPath.EndsWith("Props.fbx") || assetPath.EndsWith("Square.fbx") || assetPath.EndsWith("Docks.fbx");
        m.animationType = who ? ModelImporterAnimationType.Generic : ModelImporterAnimationType.None; m.importAnimation = who; if (who) { m.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel; m.optimizeGameObjects = false; m.animationCompression = ModelImporterAnimationCompression.KeyframeReduction; m.animationRotationError = .1f; m.animationPositionError = .1f; m.skinWeights = ModelImporterSkinWeights.Standard; }
        if (worn) { m.animationType = ModelImporterAnimationType.Generic; m.avatarSetup = ModelImporterAvatarSetup.NoAvatar; m.optimizeGameObjects = false; m.skinWeights = ModelImporterSkinWeights.Standard; }
    }
    void OnPreprocessAnimation()
    {
        if (!assetPath.Contains("/Characters/")) return; var m = (ModelImporter)assetImporter; var data = ClipSet.Load(new TextAsset(System.IO.File.ReadAllText(assetPath.Replace(".fbx", "Clips.json")))); var clips = m.defaultClipAnimations;
        foreach (var c in clips) { c.name = c.takeName.Split('|').Last(); c.loopTime = data[c.name].loop; c.keepOriginalOrientation = c.keepOriginalPositionXZ = c.keepOriginalPositionY = true; } m.clipAnimations = clips;
    }
    void OnPreprocessAudio() { var a = (AudioImporter)assetImporter; var s = a.defaultSampleSettings; bool music = System.Array.IndexOf(new[] { "air", "dread", "fight_a", "fight_b", "release", "static", "jazz", "brush", "knell1", "knell2", "knell3" }, System.IO.Path.GetFileNameWithoutExtension(assetPath)) >= 0 || assetPath.Contains("bed_"); s.compressionFormat = music ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM; s.loadType = music ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; s.quality = .7f; a.defaultSampleSettings = s; a.forceToMono = !music || assetPath.Contains("static") || assetPath.Contains("jazz") || assetPath.Contains("brush"); }
}
