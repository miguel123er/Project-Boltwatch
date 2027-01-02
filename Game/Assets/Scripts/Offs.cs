using System;
using UnityEngine;

/// One thing for the other hand.
public class Off { public string key = "", name = "Nothing", icon = "", says = "", moves = ""; public int set = Gear.None; public float root, tip, thick; }

/// What the hero can carry in the left hand next to a weapon that leaves it free. Every number about it is here. With nothing there, nothing changes.
public static class Offs
{
    public static readonly Off[] All =
    {
        new Off(),
        // As in the Souls games, a shield makes holding the block safe, and answering at the last moment harder than with the bare weapon
        new Off { key = "trowel", name = "Mason's trowel", icon = "arm_trowel", moves = "tro", set = Gear.Mason, root = -.34f, tip = .26f, thick = .26f, says = "A shield. Blocked hits cost far less and no longer hurt, but a perfect block has to be closer. It can also shove." },
        // Few shots, and only hitting things up close brings them back: the gun opens a fight, the wrench ends it
        new Off { key = "riveter", name = "Courier's riveter", icon = "arm_riveter", moves = "riv", set = Gear.Courier, root = 0, tip = .385f, thick = .1f, says = "Shoots rivets and spoils a courier's aim. Hits with your weapon load it again. Intellect makes it stronger." },
    };
    public const int None = 0, Trowel = 1, Riveter = 2;
    public const float OneHand = .9f;                                                      // a swing with one hand instead of two
    public const float Guard = .5f, Window = .14f, BashCost = 20, BashHarm = 8, BashStrain = 26;      // the trowel: stamina a blocked hit costs, seconds for a perfect block, and the shove
    public const float ShotStrain = 8, Near = 10, Far = .55f, Small = .34f, Big = 1;       // the riveter: what a far shot has left beyond Near metres, and how much of a rivet a light and a heavy hit load
    public static float ShotHarm => 11 * (1 + .08f * Traits.Fitted[3]);
    public static int Full => 4 + Traits.Fitted[3] / 2;

    public static int Held; public static Off Now => All[Held];
    /// In the left hand right now: some weapons need both.
    public static bool InHand => Held > 0 && !Arms.Now.both;
    public static bool Shield => InHand && Held == Trowel; public static bool Gun => InHand && Held == Riveter;
    public static bool Has(int i) => i == 0 || i > 0 && i < All.Length && (Save.Now.offs & 1 << i) != 0;
    public static bool Any => (Save.Now.offs & ~1) != 0;
    public static int Of(int set) => Array.FindIndex(All, a => a.set == set && set != Gear.None);
    public static int Next { get { int i = Held; do i = (i + 1) % All.Length; while (!Has(i)); return i; } }
    public static void Hold(int i) { Held = Has(i) ? i : 0; Save.Now.off = Held; }
}
