using System;
using UnityEngine;

/// One weapon. Everything is measured against the pipe wrench, which is exactly the one of the first fight.
public class Arm
{
    public string key, name, icon = "", says = ""; public int set = Gear.None;      // the mesh, and the boss it comes from
    public float damage = 1, strain = 1, cost = 1, pace = 1, stop = 1, pitch = 1;      // for every swing: what it does, what stamina it takes, how fast it is, how long it bites, how it sounds
    public int trait, need;                                                            // the attribute, and how much of it, that it takes to swing it at its own pace
    public float root = .30f, tip = .86f, thick = .19f, trail = .74f;                  // the part that hits, in metres from the hand
    public bool timed;                                                                 // a swing that follows in time hits harder, see Hero
    public bool both; public string moves = "";                                        // needs both hands, and the prefix of its own movements (see Tools/art/kit.py)
    public float quake;                                                                // how far the ground shakes where a heavy swing lands
}

/// What the hero can hold: the wrench, and what bosses leave behind. Pulling a bolt is always done with the wrench.
public static class Arms
{
    public static readonly Arm[] All =
    {
        new Arm { key = "Wrench", name = "Pipe wrench" },
        // Like the big hammers of the genre: one blow does what two of the wrench do, and everything around it takes longer and costs more
        new Arm { key = "rammer", name = "Mason's rammer", icon = "arm_rammer", set = Gear.Mason, damage = 1.6f, strain = 1.8f, cost = 1.45f, pace = .78f, stop = 1.35f, pitch = .8f, need = 2, both = true, root = .36f, tip = 1.00f, thick = .27f, trail = .90f, quake = 2.3f, says = "Slow, and hits like a wall. A heavy swing shakes everyone close by." },
        // Long and quick, and nothing special until it is swung the way the Marshal swings it: in time
        new Arm { key = "mace", name = "Marshal's mace", icon = "arm_mace", set = Gear.Marshal, damage = 1.05f, strain = .95f, cost = 1.1f, trait = 2, need = 2, root = .40f, tip = 1.12f, thick = .19f, trail = .98f, timed = true, says = "Long reach. Swing again just as the last blow ends: every swing in time hits harder." },
        // Paired weapons, as the genre does them: two hits for every swing, short reach. Each hit is small, a whole row of them isn't
        new Arm { key = "sticks", name = "Drummer's sticks", icon = "arm_sticks", set = Gear.Drummer, damage = 1.25f, strain = 1.15f, cost = 1.05f, stop = .6f, pitch = 1.1f, trait = 2, need = 2, both = true, moves = "duo", root = .14f, tip = .62f, thick = .18f, trail = .56f, says = "One in each hand. Short, quick, two hits for every swing. A heavy swing is a drum roll." },
    };
    const float Short = .09f;                                                          // pace lost for every level that is missing

    public static int Held; public static Arm Now => All[Held];
    public static float Pace => Now.pace - Short * Mathf.Max(0, Now.need - Traits.Fitted[Now.trait]);
    public static bool Has(int i) => i == 0 || i > 0 && i < All.Length && (Save.Now.arms & 1 << i) != 0;
    public static int Count { get { int n = 0; for (int i = 0; i < All.Length; i++) if (Has(i)) n++; return n; } }
    /// The weapon a boss leaves.
    public static int Of(int set) => Array.FindIndex(All, a => a.set == set && set != Gear.None);
    public static int Next { get { int i = Held; do i = (i + 1) % All.Length; while (!Has(i)); return i; } }
    public static void Hold(int i) { Held = Has(i) ? i : 0; Save.Now.arm = Held; }
    /// What swings in time add, for every one of them in a row.
    public const int Row = 3; public const float InTime = .20f, InTimeStrain = .15f, Early = .12f, Late = .17f;
    /// A swing in the statistics: the wrench keeps its old names.
    public static string Tag(string swing) => Held == 0 ? swing : Now.key + " " + swing;
}
