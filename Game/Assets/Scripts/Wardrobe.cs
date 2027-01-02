using System;
using UnityEngine;

/// The pieces as things: how each looks lying on the ground, and its small picture. Filled when the scene is built.
public class Wardrobe : MonoBehaviour
{
    [Serializable] public class Bit { public Mesh mesh; public Material[] mats; public Texture2D icon; }
    public Bit[] bits, arms, offs; static Wardrobe me; void Awake() => me = this;
    public static Bit Of(int set, int place) => place == Gear.Weapon ? me.arms[Arms.Of(set)] : place == Gear.Off ? me.offs[Offs.Of(set)] : me.bits[set * Gear.Places + place];
}
