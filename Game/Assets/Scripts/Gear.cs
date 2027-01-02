using UnityEngine;

/// Armor: four robots' sets and the one the hero starts in, each in four places. Every number about it is here. With nothing on, the hero is exactly the one of the first fight.
public static class Gear
{
    public const int Breaker = 0, Mason = 1, Drummer = 2, Courier = 3, Polisher = 4, Sets = 5, Places = 4, None = -1, Extra = 5;      // Extra: bolts for a pull when that robot has nothing new left
    public static readonly string[] Keys = { "breaker", "mason", "drummer", "courier", "polisher" }, Names = { "Breaker", "Mason", "Drummer", "Courier", "Polisher" }, PlaceKeys = { "head", "torso", "arms", "legs" }, PlaceNames = { "Head", "Chest and back", "Forearms", "Legs" };
    static readonly string[][] Titles = { new[] { "", "Breaker's frame", "Breaker's sleeves", "Breaker's shin pipes" }, new[] { "Mason's block helmet", "Mason's stone back", "Mason's hammer arm", "Mason's slab legs" }, new[] { "Drummer's parade helmet", "Drummer's barrel", "Drummer's arm rings", "Drummer's drum boots" }, new[] { "Courier's letter box", "Courier's launch frame", "Courier's pipe sleeves", "Courier's spring legs" }, new[] { "Polisher's globe", "Polisher's machine", "Polisher's coil arm", "Polisher's bellows legs" } };
    public const float Drop = .15f, Dry = .05f;      // the chance of a piece when a bolt is pulled, and what every pull without one adds
    public const int Marshal = Sets;      // no armor, only a weapon
    public const int Weapon = Places;      // a fifth place for what lies on the ground: see Arms
    public const int Off = Places + 1;      // and a sixth for the left hand: see Offs
    public static string Title(int set, int place) => place == Weapon ? Arms.All[Arms.Of(set)].name : place == Off ? Offs.All[Offs.Of(set)].name : Titles[set][place]; public static bool Exists(int set, int place) => set > None && set < Sets && Titles[set][place] != "";
    /// The attribute a set belongs to.
    public static string Trait(int set) => set == Breaker ? "" : Traits.Names[set - 1]; public static int Size(int set) => set == Breaker ? 3 : 4;

    // ---- what is worn, and what it does
    public static int[] Worn = Nothing(); public static int[] Nothing() => new[] { None, None, None, None }; public static int[] Start() => new[] { None, Breaker, Breaker, Breaker };
    public static int Count(int set) { int n = 0; foreach (int w in Worn) if (w == set) n++; return n; }
    public static bool Two(int set) => Count(set) >= 2; public static bool Four(int set) => Count(set) >= 4;
    static readonly float[] Shield = { 0, .04f, .03f, .015f, .02f }; static readonly int[] Heft = { 1, 3, 2, 1, 2 };      // for every piece
    /// What is left of a blow's damage.
    public static float Take { get { float k = 0; foreach (int w in Worn) if (w >= 0) k += Shield[w]; return 1 - k; } }
    public static int Weight { get { int n = 0; foreach (int w in Worn) if (w >= 0) n += Heft[w]; return n; } }
    public static int Carry => 8 + 2 * Traits.Fitted[0]; public static bool Heavy => Weight > Carry; public const float HeavyRoll = 1.3f, HeavySprint = .92f;
    public const float Sooner = 1.08f, Guard = .9f, Nimble = 1.5f, Open = 1.25f; public const int Parry = 25;
    public static string Says(int set, int n)
    {
        switch (set * 10 + n)
        {
            case 12: return "Robots buckle 8% sooner."; case 14: return "Small robots can't stop your heavy swing.";
            case 22: return "A blocked hit costs 10% less stamina."; case 24: return "A perfect block gives 25 stamina back.";
            case 32: return "A roll costs 1.5 less stamina."; case 34: return "A well-timed roll gives its stamina back.";
            case 42: return "The jolt works, even without Intellect."; case 44: return "A shocked robot takes 25% more from the next hit."; default: return "";
        }
    }

    // ---- what the hero owns
    static int Bit(int set, int place) => 1 << set * Places + place; public const int First = 0b1110;
    public static bool Has(int set, int place) => place == Weapon ? Arms.Has(Arms.Of(set)) : place == Off ? Offs.Has(Offs.Of(set)) : (Save.Now.owned & Bit(set, place)) != 0;
    public static int Owned(int set) { int n = 0; for (int p = 0; p < Places; p++) if (Has(set, p)) n++; return n; }
    public static void Take_(int set, int place) => Save.Now.owned |= Bit(set, place);
    /// In this order the pieces come off a robot: what shows most comes first.
    static readonly int[] Order = { 1, 0, 2, 3 };
    /// The next piece of a set the hero neither owns nor has lying in front of them, or None.
    public static int Next(int set) { foreach (int p in Order) if (!Has(set, p) && !Piece.Lies(set, p) && (set != Mason || p == 1 || p == 2)) return p; return None; }
    public static bool Fits(int[] w) { if (w == null || w.Length != Places) return false; for (int p = 0; p < Places; p++) if (w[p] != None && (!Exists(w[p], p) || !Has(w[p], p))) return false; return true; }
}
