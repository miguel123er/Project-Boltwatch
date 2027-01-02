using System;
using UnityEngine;

/// The four stats and everything they change. All numbers for builds live here; without a level the hero is exactly the one of the first fight.
public static class Traits
{
    public const int Count = 4, Max = 5;
    public static readonly string[] Names = { "Strength", "Endurance", "Dexterity", "Intellect" };
    public static int[] Fitted = new int[Count];
    static int Str => Fitted[0]; static int End => Fitted[1]; static int Dex => Fitted[2]; static int Int => Fitted[3];
    public static int Total => Str + End + Dex + Int;

    /// What the next level costs in bolts, after this many.
    public static int Cost(int levels) => 40 + 20 * levels;

    public static float Health => 100 + 4 * Total;                     // every level helps a little
    public static float Damage => 1 + .08f * Str;
    public static float Strain => (1 + .06f * Str) * (Gear.Two(Gear.Mason) ? Gear.Sooner : 1);
    public static float Stamina => 100 + 10 * End;
    public static float Guard => (1 - .07f * End) * (Gear.Two(Gear.Drummer) ? Gear.Guard : 1);                       // stamina a blocked hit costs
    public static float Sprint => 5.7f * (1 + .035f * Dex) * (Gear.Heavy ? Gear.HeavySprint : 1);
    public static float RollCost => (20 - 1.6f * Dex - (Gear.Two(Gear.Courier) ? Gear.Nimble : 0)) * (Gear.Heavy ? Gear.HeavyRoll : 1);
    public static float Window => 1 + .15f * Dex;                      // time to answer with a counter
    public static bool Jolt => Int > 0 || Gear.Two(Gear.Polisher);      // that armor alone gives it at its weakest
    public static float JoltDamage => 8 + 5 * Coil;
    public static float JoltStrain => 14 + 7 * Coil;
    public static float JoltFill => 1.5f + .5f * Coil;                  // percent of the coil that comes back every second
    public static float JoltReach => 3.1f + .25f * Coil; static int Coil => Mathf.Max(1, Int);

    public static string Says(int i, int n)
    {
        n = Mathf.Max(n, 1);
        switch (i)
        {
            case 0: return $"Your swings hit {8 * n}% harder and buckle robots {6 * n}% sooner. Heavy weapons need it to swing at full speed.";
            case 1: return $"{10 * n} more stamina, and a blocked hit costs {7 * n}% less of it.";
            case 2: return $"Sprint {3.5f * n:0.#}% faster, roll for {1.6f * n:0.#} less stamina, and {15 * n}% more time to counter. Long weapons need it to swing at full speed.";
            default: return $"The jolt: hits charge the coil on your wrench, and it fills slowly by itself. A full one shocks everything within {3.1f + .25f * n:0.0} m. Your riveter hits {8 * n}% harder.";
        }
    }
}

/// What a run remembers. Written when you clock in, find something, break a robot or open something for good.
[Serializable]
public class Save
{
    public const int Version = 3;
    public int version = Version, place, bolts, falls, pile; public bool woman; public float px, py, pz, seconds; public int[] fitted = new int[Traits.Count]; public string[] done = { }; public int owned = Gear.First, arms, arm, offs, off; public int[] worn = Gear.Start(), dry = new int[Gear.Sets];      // dry: pulls in a row that gave no armor, for every robot
    public static Save Now = new Save(); public static bool OnDisk = true;         // the test bot keeps it in memory
    public static string Folder;      // the test bot sets its own
    static string File => System.IO.Path.Combine(Folder ?? Application.persistentDataPath, "save.json");

    public bool Has(string what) => Array.IndexOf(done, what) >= 0;
    public void Add(string what) { if (Has(what)) return; Array.Resize(ref done, done.Length + 1); done[done.Length - 1] = what; }
    /// Falling leaves every bolt where it happened. What still lay somewhere from the time before is halved and lies there too.
    public void Drop(Vector3 at) { pile = bolts + pile / 2; bolts = 0; px = at.x; py = at.y; pz = at.z; }
    /// Before 0.8 a bolt was a level. Each one not yet fitted turns into what its level costs now.
    void Change() { int had = bolts, at = 0; foreach (int f in fitted) at += f; bolts = 0; for (int i = 0; i < had; i++) bolts += Traits.Cost(at + i); version = Version; }
    public static bool Exists => OnDisk && System.IO.File.Exists(File);
    /// A new game keeps the old save beside the new one.
    public static void Keep() { if (!Exists) return; try { System.IO.File.Copy(File, File + ".before", true); } catch (Exception e) { Debug.LogWarning("Old save not kept: " + e.Message); } }
    static bool unsaved; public static bool Unsaved => unsaved;
    public static void Fresh() { Now = new Save(); Traits.Fitted = Now.fitted; }
    public static void Load()
    {
        if (unsaved && OnDisk) { Traits.Fitted = Now.fitted; return; }       // the disk was full or locked: what is in memory is newer
        Fresh(); if (!Exists) return;
        try { var s = JsonUtility.FromJson<Save>(System.IO.File.ReadAllText(File)); if (s == null || s.version < 1 || s.version > Version) { Aside(); return; } if (s.fitted == null || s.fitted.Length != Traits.Count) Array.Resize(ref s.fitted, Traits.Count); if (s.done == null) s.done = new string[0]; for (int i = 0; i < s.done.Length; i++) if (s.done[i] == "CityBolt_cradle") s.done[i] = "CityBolt_home"; if (s.version < 2) s.Change(); /* before 0.10 there was no armor: an old game goes on in the first set */ if (s.version < 3) { s.owned = Gear.First; s.worn = Gear.Start(); s.version = Version; } Now = s; Traits.Fitted = s.fitted; if (!Gear.Fits(s.worn)) s.worn = Gear.Start(); }
        catch (Exception e) { Debug.LogWarning("Save not readable: " + e.Message); Aside(); }
    }
    /// A save this version can't read is kept beside the new one instead of being written over.
    static void Aside() { Fresh(); try { System.IO.File.Move(File, File + ".unread-" + DateTime.Now.ToString("yyyyMMdd-HHmmss")); } catch (Exception e) { Debug.LogWarning("Save not moved: " + e.Message); } }
    public static void Write()
    {
        if (!OnDisk) return; try { var t = File + ".new"; System.IO.File.WriteAllText(t, JsonUtility.ToJson(Now, true)); if (System.IO.File.Exists(File)) System.IO.File.Replace(t, File, null); else System.IO.File.Move(t, File); unsaved = false; } catch (Exception e) { unsaved = true; Debug.LogWarning("Save not written: " + e.Message); }
    }
}
