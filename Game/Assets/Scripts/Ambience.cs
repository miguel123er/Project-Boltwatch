using System.Collections.Generic;
using UnityEngine;

/// Gives every area its own quiet voice, and now and then a single sound from somewhere far off. Sound starts it; it follows World.now by itself. The sounds come from Tools/audio/places.py.
public class Ambience : MonoBehaviour
{
    /// A sound from far off: how loud, and where it comes from. Without a place it comes from any side.
    class Lone { public string clip; public float vol; public Vector3? from; public Lone(string c, float v, Vector3? f = null) { clip = c; vol = v; from = f; } }
    class Place { public string bed; public float vol; public Lone[] lone; public Place(string b, float v, params Lone[] l) { bed = b; vol = v; lone = l; } }
    class Bed { public AudioSource source; public float level, vol; }

    // The door to the inner rooms, the Mason's hall, the harbor, the cathedral's belfry, a mast and a loudspeaker on the square, the tram
    static readonly Vector3 Inner = new Vector3(-22, -4, -54), Hall = new Vector3(0, 3, 0), Sea = new Vector3(-47, 8, 59), Belfry = new Vector3(9, 30, 118), Mast = new Vector3(-13, 9, 67), Horn = new Vector3(13, 9, 67), Rails = new Vector3(25, 6, 75), Shaft = new Vector3(13, 10, 91), Jib = new Vector3(-124, 22, 50), Buoy = new Vector3(-110, 1, 104);
    static readonly Dictionary<string, Place> places = new Dictionary<string, Place>
    {
        { "Home", new Place("bed_home", .28f, new Lone("far_door0", .20f, Inner), new Lone("far_gurgle", .16f), new Lone("far_pipe1", .15f, Inner)) },
        { "Corridor", new Place("bed_corridor", .32f, new Lone("far_door0", .30f, Inner), new Lone("far_pipe0", .26f), new Lone("far_gurgle", .24f)) },
        { "Gallery", new Place("bed_gallery", .34f, new Lone("far_door1", .32f), new Lone("far_stones", .26f), new Lone("far_pipe1", .24f), new Lone("far_iron0", .22f, Hall)) },
        { "Store", new Place("bed_store", .30f, new Lone("far_tin", .22f), new Lone("far_relay", .30f), new Lone("far_door1", .22f)) },
        { "Canteen", new Place("bed_canteen", .26f, new Lone("far_gurgle", .13f), new Lone("far_pipe0", .13f)) },
        { "Stairs", new Place("bed_stairs", .36f, new Lone("far_stones", .28f), new Lone("far_iron1", .30f, Hall)) },
        { "Hall", new Place("air", .35f, new Lone("far_iron0", .26f), new Lone("far_stones", .22f)) },
        { "Way", new Place("bed_way", .40f, new Lone("far_stones", .26f), new Lone("far_bell", .22f, Belfry)) },
        { "Terrace", new Place("bed_terrace", .42f, new Lone("far_bell", .42f, Belfry), new Lone("far_mast", .22f, Mast), new Lone("far_iron1", .24f, Sea)) },
        { "Arcade", new Place("bed_arcade", .42f, new Lone("far_sign", .30f), new Lone("far_glass", .30f), new Lone("far_bell", .24f, Belfry)) },
        { "Tram", new Place("bed_tram", .42f, new Lone("far_wire", .34f), new Lone("far_tram", .32f, Rails), new Lone("far_mast", .18f, Mast)) },
        { "Square", new Place("bed_square", .44f, new Lone("far_mast", .32f, Mast), new Lone("far_speaker", .30f, Horn), new Lone("far_bell", .36f, Belfry), new Lone("far_iron0", .24f, Sea)) },
        // Cathedral Heights: the higher, the more wind, and the bell so close that it is heard in the chest
        { "Climb", new Place("bed_terrace", .46f, new Lone("far_bell", .52f, Belfry), new Lone("far_sign", .26f), new Lone("far_iron1", .24f, Shaft)) },
        { "Lane", new Place("bed_way", .44f, new Lone("far_bell", .46f, Belfry), new Lone("far_glass", .24f), new Lone("far_stones", .24f)) },
        { "Ledge", new Place("bed_terrace", .56f, new Lone("far_buoy", .26f, Sea), new Lone("far_bell", .62f, Belfry), new Lone("far_iron0", .28f, Sea)) },
        { "Ringers", new Place("bed_way", .40f, new Lone("far_bell", .56f, Belfry), new Lone("far_stones", .26f), new Lone("far_wire", .20f)) },
        { "Nave", new Place("bed_stairs", .44f, new Lone("far_stones", .30f), new Lone("far_wire", .22f)) },
        { "Close", new Place("bed_terrace", .60f, new Lone("far_bell", .74f, Belfry), new Lone("far_iron1", .30f, Belfry), new Lone("far_mast", .22f, Mast)) },
        { "Harbor", new Place("bed_harbor", .52f, new Lone("far_iron0", .50f, Sea), new Lone("far_iron1", .46f, Sea), new Lone("far_buoy", .30f, Sea)) },
        // Harbor Works: the big crane, the buoys out on the water, and under every roof the iron that still works
        { "Quay", new Place("bed_harbor", .54f, new Lone("far_iron0", .46f, Jib), new Lone("far_buoy", .34f, Buoy), new Lone("far_wire", .24f)) },
        { "Steps", new Place("bed_harbor", .44f, new Lone("far_buoy", .26f, Buoy), new Lone("far_sign", .26f)) },
        { "Shed", new Place("bed_store", .42f, new Lone("far_iron1", .34f), new Lone("far_tin", .30f), new Lone("far_pipe0", .26f), new Lone("far_door1", .26f)) },
        { "Pier", new Place("bed_harbor", .60f, new Lone("far_buoy", .40f, Buoy), new Lone("far_iron0", .42f, Jib)) },
        { "Ship", new Place("bed_harbor", .50f, new Lone("far_gurgle", .30f), new Lone("far_iron1", .36f), new Lone("far_pipe1", .28f), new Lone("far_buoy", .30f, Buoy)) },
        { "Office", new Place("bed_canteen", .24f, new Lone("far_gurgle", .12f), new Lone("far_buoy", .14f, Buoy)) },
        { "Wharf", new Place("bed_harbor", .54f, new Lone("far_iron0", .48f, Jib), new Lone("far_buoy", .32f, Buoy), new Lone("far_glass", .22f)) },
        { "Mole", new Place("bed_harbor", .62f, new Lone("far_iron0", .56f, Jib), new Lone("far_iron1", .50f, Jib), new Lone("far_buoy", .36f, Buoy)) },
        { "Yard", new Place("bed_harbor", .62f, new Lone("far_iron1", .52f, Jib), new Lone("far_buoy", .36f, Buoy)) },
    };

    readonly Dictionary<string, Bed> beds = new Dictionary<string, Bed>(); World world; AudioSource lone; Lone last; Vector3 from; float wait = 12, loud;

    /// Something awake is close: then only what belongs to the fight is heard.
    static bool Fight { get { foreach (var f in Foe.All) if (f.awake && !f.Ending && (f.Pos - Rig.Eye).sqrMagnitude < 20 * 20) return true; return false; } }

    AudioSource Make(string n, float space) { var g = new GameObject(n); g.transform.SetParent(transform, false); var s = g.AddComponent<AudioSource>(); s.playOnAwake = false; s.spatialBlend = space; s.dopplerLevel = 0; return s; }

    void Update()
    {
        if (AudioListener.pause) return; if (!world) { world = FindAnyObjectByType<World>(); if (!world) return; } float d = Mathf.Min(Time.unscaledDeltaTime, .05f);
        // For a moment nobody knows the room (see World.Peek): then everything stays as it is. The city beyond the gates sounds like the square
        var room = world.now; if (room != null && !string.IsNullOrEmpty(room.name)) { if (!places.TryGetValue(room.name, out var p)) p = places["Square"]; Blend(p, d); Rare(p, d); }
        if (lone && lone.isPlaying) { lone.transform.position = Rig.Eye + (from - Rig.Eye).normalized * 8; lone.volume = loud * Options.Effects; }
    }

    /// One area fades into the next, as loud in the middle as at both ends.
    void Blend(Place p, float d)
    {
        if (!beds.ContainsKey(p.bed)) { var c = Sound.Clip(p.bed); var b = new Bed { vol = p.vol }; if (c) { b.source = Make(p.bed, 0); b.source.clip = c; b.source.loop = true; b.source.volume = 0; } beds[p.bed] = b; }
        foreach (var e in beds)
        {
            var b = e.Value; if (!b.source) continue; bool on = e.Key == p.bed; b.level = Mathf.MoveTowards(b.level, on ? 1 : 0, d * .45f); b.source.volume = Mathf.Sin(b.level * Mathf.PI / 2) * b.vol * Options.Effects;
            if (on && !b.source.isPlaying) { b.source.time = Random.value * b.source.clip.length * .95f; b.source.Play(); } else if (b.level <= 0 && b.source.isPlaying) b.source.Stop();
        }
    }

    /// Every 20 to 60 seconds, never the same twice in a row and never during a fight.
    void Rare(Place p, float d)
    {
        if ((wait -= d) > 0) return; if (Fight) { wait = 8; return; } wait = Random.Range(20f, 60f); var l = p.lone[Random.Range(0, p.lone.Length)]; if (l == last) l = p.lone[(System.Array.IndexOf(p.lone, l) + 1) % p.lone.Length]; last = l;
        var c = Sound.Clip(l.clip); if (!c) return; if (!lone) { lone = Make("far off", 1); lone.minDistance = 10; lone.maxDistance = 60; }
        float a = Random.value * Mathf.PI * 2; from = l.from ?? Rig.Eye + new Vector3(Mathf.Cos(a), Random.Range(-.05f, .25f), Mathf.Sin(a)) * 60; loud = l.vol * Random.Range(.75f, 1f); lone.clip = c; lone.pitch = Random.Range(.92f, 1.05f); lone.transform.position = Rig.Eye + (from - Rig.Eye).normalized * 8; lone.volume = loud * Options.Effects; lone.Play();
    }
}
