using System.Collections.Generic;
using UnityEngine;

/// Plays named sounds from Resources/Audio through a small pool, plus the hall's own voice.
public class Sound : MonoBehaviour
{
    static Sound me; readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>(); AudioSource[] pool; int next;
    AudioSource air, hum, dread, first, second; float dreadTo, firstTo, secondTo, fade = .5f, duck = 1, duckTo = 1;
    public static float Master { get => PlayerPrefs.GetFloat("volume", .8f); set { PlayerPrefs.SetFloat("volume", Mathf.Clamp01(value)); AudioListener.volume = Mute ? 0 : Mathf.Clamp01(value); } }
    public static bool Mute;

    public void Init(Vector3 speaker)
    {
        me = this; foreach (var c in Resources.LoadAll<AudioClip>("Audio")) clips[c.name] = c; AudioListener.volume = Mute ? 0 : Master;
        pool = new AudioSource[20]; for (int i = 0; i < pool.Length; i++) { pool[i] = Source("voice", 1); pool[i].minDistance = 3; pool[i].maxDistance = 40; pool[i].dopplerLevel = 0; }
        air = Loop("air", 0, .35f); hum = Loop("static", 1, .30f); hum.transform.position = speaker; hum.minDistance = 2; hum.maxDistance = 22; dread = Loop("dread", 0, 0);
        first = Loop("fight_a", 0, 0, false); second = Loop("fight_b", 0, 0, false); Mood("dread");
    }
    /// A machine's own running noise, tied to it.
    public static AudioSource Hum(string n, Transform on, float vol) { if (!me || !me.clips.TryGetValue(n, out var c)) return null; var s = on.gameObject.AddComponent<AudioSource>(); s.clip = c; s.loop = true; s.spatialBlend = 1; s.dopplerLevel = 0; s.minDistance = 1.5f; s.maxDistance = 14; s.rolloffMode = AudioRolloffMode.Linear; s.volume = vol; s.time = Random.value * c.length; s.Play(); return s; }
    /// Calm music from a radio that stands somewhere. Muffled by distance, never louder than talk.
    public static AudioSource Radio(Transform on) { var s = Hum("jazz", on, .55f); if (s) { s.minDistance = 2.2f; s.maxDistance = 17; } return s; }
    AudioSource Source(string n, float space) { var g = new GameObject(n); g.transform.SetParent(transform, false); var s = g.AddComponent<AudioSource>(); s.playOnAwake = false; s.spatialBlend = space; return s; }
    AudioSource Loop(string n, float space, float vol, bool play = true) { var s = Source(n, space); if (clips.TryGetValue(n, out var c)) { s.clip = c; s.loop = true; s.volume = vol; if (play) s.Play(); } return s; }

    public static void At(string n, Vector3 p, float vol = 1, float pitch = 1, float delay = 0)
    {
        if (!me || !me.clips.TryGetValue(n, out var c)) { if (me) Debug.LogWarning("Missing sound " + n); return; }
        var s = me.pool[me.next = (me.next + 1) % me.pool.Length]; s.transform.position = p; s.clip = c; s.volume = vol; s.pitch = pitch; if (delay > 0) s.PlayDelayed(delay); else s.Play();
    }
    /// dread: before the fight. fight: first stage. fury: second stage, on top of the first. quiet: nothing but the room.
    public static void Mood(string m)
    {
        if (!me) return; bool fight = m == "fight" || m == "fury"; me.dreadTo = m == "dread" ? .55f : m == "lab" ? .30f : 0; me.firstTo = fight ? .60f : 0; me.secondTo = m == "fury" ? .68f : 0; me.fade = m == "quiet" ? .45f : fight ? .9f : .18f; if (fight) me.duckTo = 1;
        if (fight && !me.first.isPlaying) { double at = AudioSettings.dspTime + .08; me.first.PlayScheduled(at); me.second.PlayScheduled(at); }     // the two layers start on the same sample and stay together
    }
    /// Holds the music back for a moment, for the bolt.
    public static void Duck(bool on) { if (me) me.duckTo = on ? .35f : 1; }
    void Update()
    {
        if (!dread || AudioListener.pause) return; float d = Mathf.Min(Time.unscaledDeltaTime, .05f); duck = Mathf.MoveTowards(duck, duckTo, d * 1.6f); a = Mathf.MoveTowards(a, firstTo, d * fade); b = Mathf.MoveTowards(b, secondTo, d * fade);
        first.volume = a * duck; second.volume = b * duck; dread.volume = Mathf.MoveTowards(dread.volume, dreadTo, d * .3f); if (firstTo == 0 && a == 0 && b == 0 && first.isPlaying) { first.Stop(); second.Stop(); }
    }
    float a, b;
}
