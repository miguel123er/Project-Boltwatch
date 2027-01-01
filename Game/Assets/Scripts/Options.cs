using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// What the player can set. Kept between runs, apart from the save. The test bot works with the defaults and never writes them down.
public static class Options
{
    public static bool Test; static readonly Dictionary<string, float> now = new Dictionary<string, float>(); static ColorAdjustments look;
    static float Get(string k, float d) { if (now.TryGetValue(k, out var v)) return v; return now[k] = Test ? d : PlayerPrefs.GetFloat(k, d); }
    static void Set(string k, float v) { now[k] = v; if (!Test) PlayerPrefs.SetFloat(k, v); }
    public static void Write() { if (!Test) PlayerPrefs.Save(); }

    public static float Master { get => Get("volume", .8f); set { Set("volume", Mathf.Clamp01(value)); AudioListener.volume = Sound.Mute ? 0 : Master; } }
    public static float Music { get => Get("music", 1); set => Set("music", Mathf.Clamp01(value)); }
    public static float Effects { get => Get("effects", 1); set => Set("effects", Mathf.Clamp01(value)); }
    public static float Brightness { get => Get("brightness", .5f); set { Set("brightness", Mathf.Clamp01(value)); Light(); } }
    public static float Fov { get => Get("fov", 58); set => Set("fov", Mathf.Clamp(value, 48, 80)); }
    /// How far the camera stands behind the hero, as a share of the usual distance: closer, but never at the hero's back, and only a little further out.
    public const float Nearest = .6f, Farthest = 1.3f;
    public static float Zoom { get => Get("zoom", 1); set => Set("zoom", Mathf.Clamp(value, Nearest, Farthest)); }
    public static float MouseSpeed { get => Get("mouse", 1); set => Set("mouse", Mathf.Clamp(value, .2f, 3)); }
    public static float StickSpeed { get => Get("stick", 1); set => Set("stick", Mathf.Clamp(value, .4f, 2)); }
    public static float Shake { get => Get("shake", 1); set => Set("shake", Mathf.Clamp01(value)); }
    public static bool InvertY { get => Get("invert", 0) > 0; set => Set("invert", value ? 1 : 0); }
    public static bool Hints { get => Get("hints", 1) > 0; set => Set("hints", value ? 1 : 0); }
    public static bool Flashes { get => Get("flashes", 1) > 0; set => Set("flashes", value ? 1 : 0); }
    public static bool VSync { get => Get("vsync", 1) > 0; set { Set("vsync", value ? 1 : 0); Pace(); } }
    public static int Limit { get => (int)Get("limit", 0); set { Set("limit", value); Pace(); } }
    public static readonly int[] Limits = { 0, 30, 60, 90, 120, 144, 165, 240 };

    /// Everything that has to be told to the engine when the game starts.
    public static void Apply(Volume v) { look = null; if (v) v.profile.TryGet(out look); Light(); if (!Test) Pace(); }
    static void Light() { if (look) look.postExposure.value = .05f + (Brightness - .5f) * 1.6f; }
    static void Pace() { if (Test) return; QualitySettings.vSyncCount = VSync ? 1 : 0; Application.targetFrameRate = VSync || Limit == 0 ? -1 : Limit; }

    // ---- the window
    public static readonly string[] Windows = { "Borderless", "Full screen", "Window" };
    public static int Window => Screen.fullScreenMode == FullScreenMode.Windowed ? 2 : Screen.fullScreenMode == FullScreenMode.ExclusiveFullScreen ? 1 : 0;
    static FullScreenMode Mode(int i) => i == 2 ? FullScreenMode.Windowed : i == 1 ? FullScreenMode.ExclusiveFullScreen : FullScreenMode.FullScreenWindow;
    public static List<Vector2Int> Sizes() { var l = new List<Vector2Int>(); foreach (var r in Screen.resolutions) { var s = new Vector2Int(r.width, r.height); if (r.width >= 1024 && !l.Contains(s)) l.Add(s); } if (l.Count == 0) l.Add(new Vector2Int(Screen.width, Screen.height)); l.Sort((a, b) => a.x != b.x ? a.x - b.x : a.y - b.y); return l; }
    public static void Show(int window, Vector2Int size) { if (!Test) Screen.SetResolution(size.x, size.y, Mode(window)); }

    public static string Percent(float v) => Mathf.RoundToInt(v * 100) + "%"; public static string Times(float v) => v.ToString("0.0", CultureInfo.InvariantCulture) + "x";
    public static void Defaults(params string[] keys) { foreach (var k in keys) { now.Remove(k); if (!Test) PlayerPrefs.DeleteKey(k); } AudioListener.volume = Sound.Mute ? 0 : Master; Light(); Pace(); Write(); }
}
