using System.Collections.Generic;
using UnityEngine;

/// Plays named sounds from Resources/Audio through a small pool, plus the hall's own voice.
public class Sound : MonoBehaviour
{
    static Sound me; readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>(); AudioSource[] pool; int next;
    AudioSource hum, dread, first, second; float dreadTo, firstTo, secondTo, fade = .5f, duck = 1, duckTo = 1;
    AudioSource ui, theme; float themeTo; static readonly List<AudioSource> radios = new List<AudioSource>();
    public static bool Mute;

    public void Init(Vector3 speaker)
    {
        me = this; foreach (var c in Resources.LoadAll<AudioClip>("Audio")) clips[c.name] = c; AudioListener.volume = Mute ? 0 : Options.Master;
        pool = new AudioSource[28]; for (int i = 0; i < pool.Length; i++) { pool[i] = Source("voice", 1); pool[i].minDistance = 3; pool[i].maxDistance = 40; pool[i].dopplerLevel = 0; }
        gameObject.AddComponent<Ambience>(); hum = Loop("static", 1, .30f); hum.transform.position = speaker; hum.minDistance = 2; hum.maxDistance = 22; dread = Loop("dread", 0, 0); gale = Loop("wind", 0, 0); far = Source("far", 0); band = Source("band", 0);
        ui = Source("menu", 0); ui.ignoreListenerPause = true; theme = Loop("jazz", 0, 0); radios.Clear(); if (theme.clip) { var old = theme.gameObject.AddComponent<AudioLowPassFilter>(); old.cutoffFrequency = 1900; }      // an old speaker somewhere in the city
        first = Loop("fight_a", 0, 0, false); second = Loop("fight_b", 0, 0, false); Mood("dread");
    }
    /// A machine's own running noise, tied to it.
    public static AudioSource Hum(string n, Transform on, float vol) { if (!me || !me.clips.TryGetValue(n, out var c)) return null; var s = on.gameObject.AddComponent<AudioSource>(); s.clip = c; s.loop = true; s.spatialBlend = 1; s.dopplerLevel = 0; s.minDistance = 1.5f; s.maxDistance = 14; s.rolloffMode = AudioRolloffMode.Linear; s.volume = vol; s.time = Random.value * c.length; s.Play(); return s; }
    /// Calm music from a radio that stands somewhere. Muffled by distance, never louder than talk.
    public static AudioSource Radio(Transform on) { var s = Hum("jazz", on, .55f); if (s) { s.minDistance = 2.2f; s.maxDistance = 17; radios.Add(s); } return s; }
    /// Clicks of the menu, heard while everything else is paused.
    public static void Ui(string n, float vol, float pitch) { if (!me || !me.clips.TryGetValue(n, out var c)) return; me.ui.pitch = pitch; me.ui.PlayOneShot(c, vol * Options.Effects); }
    AudioSource Source(string n, float space) { var g = new GameObject(n); g.transform.SetParent(transform, false); var s = g.AddComponent<AudioSource>(); s.playOnAwake = false; s.spatialBlend = space; return s; }
    AudioSource Loop(string n, float space, float vol, bool play = true) { var s = Source(n, space); if (clips.TryGetValue(n, out var c)) { s.clip = c; s.loop = true; s.volume = vol; if (play) s.Play(); } return s; }

    public static void At(string n, Vector3 p, float vol = 1, float pitch = 1, float delay = 0)
    {
        if (!me || !me.clips.TryGetValue(n, out var c)) { if (me) Debug.LogWarning("Missing sound " + n); return; }
        var s = me.pool[me.next = (me.next + 1) % me.pool.Length]; s.transform.position = p; s.clip = c; s.volume = vol * Options.Effects; s.pitch = pitch; if (delay > 0) s.PlayDelayed(delay); else s.Play();
    }
    public static AudioClip Clip(string n) { if (me && me.clips.TryGetValue(n, out var c)) return c; Debug.LogWarning("Missing sound " + n); return null; }
    /// dread: before the fight. fight: first stage. fury: second stage, on top of the first. quiet and lab: no music, only the area itself (see Ambience).
    public static void Mood(string m)
    {
        if (!me) return; bool fight = m == "fight" || m == "fury"; me.themeTo = m == "title" ? .42f : 0; me.dreadTo = m == "dread" ? .55f : 0; me.firstTo = fight ? .60f : 0; me.secondTo = m == "fury" ? .68f : 0; me.fade = m == "quiet" ? .45f : fight ? .9f : .18f; if (fight) me.duckTo = 1;
        if (fight && !me.first.isPlaying) { double at = AudioSettings.dspTime + .08; me.first.PlayScheduled(at); me.second.PlayScheduled(at); }     // the two layers start on the same sample and stay together
    }
    AudioSource gale; float galeTo, galeNow; public static void Wind(float v) { if (me) me.galeTo = v; }
    /// From far away, heard the same everywhere.
    public static void Far(string n, float vol, float pitch) { if (!me || !me.clips.TryGetValue(n, out var c)) return; me.far.pitch = pitch; me.far.PlayOneShot(c, vol * Options.Effects); } AudioSource far;
    /// Music that is played one beat at a time. It has its own source, so that thunder can't bend it.
    public static void Beat(string n, float vol) { if (me && me.clips.TryGetValue(n, out var c)) me.band.PlayOneShot(c, vol * Options.Music); } AudioSource band;
    /// Holds the music back for a moment, for the bolt.
    public static void Duck(bool on) { if (me) me.duckTo = on ? .35f : 1; }
    void Update()
    {
        if (!dread || AudioListener.pause) return; float d = Mathf.Min(Time.unscaledDeltaTime, .05f); duck = Mathf.MoveTowards(duck, duckTo, d * 1.6f); a = Mathf.MoveTowards(a, firstTo, d * fade); b = Mathf.MoveTowards(b, secondTo, d * fade);
        float mu = Options.Music, fx = Options.Effects; first.volume = a * duck * mu; second.volume = b * duck * mu; dreadNow = Mathf.MoveTowards(dreadNow, dreadTo, d * .3f); dread.volume = dreadNow * mu; themeNow = Mathf.MoveTowards(themeNow, themeTo, d * .25f); theme.volume = themeNow * mu; galeNow = Mathf.MoveTowards(galeNow, galeTo, d * .25f); gale.volume = galeNow * fx; hum.volume = .30f * fx; foreach (var r in radios) if (r) r.volume = .55f * mu; if (firstTo == 0 && a == 0 && b == 0 && first.isPlaying) { first.Stop(); second.Stop(); }
    }
    float a, b, dreadNow, themeNow;
}
