using System.Collections.Generic;
using UnityEngine;

/// Plays named sounds from Resources/Audio through a small pool, plus the hall's own voice.
public class Sound : MonoBehaviour
{
    static Sound me; readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>(); AudioSource[] pool; int next; AudioSource jazz, air, fight; float jazzTo = .5f, fightTo; float jazzPitch = 1;
    public static float Master { get => PlayerPrefs.GetFloat("volume", .8f); set { PlayerPrefs.SetFloat("volume", Mathf.Clamp01(value)); AudioListener.volume = Mute ? 0 : Mathf.Clamp01(value); } }
    public static bool Mute;

    public void Init(Vector3 speaker)
    {
        me = this; foreach (var c in Resources.LoadAll<AudioClip>("Audio")) clips[c.name] = c; AudioListener.volume = Mute ? 0 : Master;
        pool = new AudioSource[20]; for (int i = 0; i < pool.Length; i++) { pool[i] = Source("voice", 1); pool[i].minDistance = 3; pool[i].maxDistance = 40; pool[i].dopplerLevel = 0; }
        jazz = Loop("jazz", .85f, 0); jazz.transform.position = speaker; jazz.minDistance = 4; jazz.maxDistance = 45; air = Loop("air", 0, .35f); fight = Loop("pulse", 0, 0);
    }
    AudioSource Source(string n, float space) { var g = new GameObject(n); g.transform.SetParent(transform, false); var s = g.AddComponent<AudioSource>(); s.playOnAwake = false; s.spatialBlend = space; return s; }
    AudioSource Loop(string n, float space, float vol) { var s = Source(n, space); if (clips.TryGetValue(n, out var c)) { s.clip = c; s.loop = true; s.volume = vol; s.Play(); } return s; }

    public static void At(string n, Vector3 p, float vol = 1, float pitch = 1, float delay = 0)
    {
        if (!me || !me.clips.TryGetValue(n, out var c)) { if (me) Debug.LogWarning("Missing sound " + n); return; }
        var s = me.pool[me.next = (me.next + 1) % me.pool.Length]; s.transform.position = p; s.clip = c; s.volume = vol; s.pitch = pitch; if (delay > 0) s.PlayDelayed(delay); else s.Play();
    }
    public static void Mood(float jazzVol, float pitch, float pulse) { if (!me) return; me.jazzTo = jazzVol; me.jazzPitch = pitch; me.fightTo = pulse; }
    void Update() { float d = Time.unscaledDeltaTime; if (!jazz) return; jazz.volume = Mathf.MoveTowards(jazz.volume, jazzTo, d * .5f); jazz.pitch = Mathf.MoveTowards(jazz.pitch, jazzPitch, d * .9f); fight.volume = Mathf.MoveTowards(fight.volume, fightTo, d * .25f); }
}
