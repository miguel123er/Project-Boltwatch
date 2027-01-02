using UnityEngine;

/// Bolts are what the city runs on: every robot is held together by them, and whoever levels up at a punch clock pays with them.
public static class Loot
{
    public const int Polisher = 10, Courier = 12, Drummer = 25, Scuff = 3, Mason = 300, Marshal = 600, Stevedore = 800, Bellringer = 1000, Find = 40; public const float Pull = 2.5f;
    public static int Worth(Small p, bool pulled) => Mathf.RoundToInt((p is Drummer ? Drummer : p is Courier ? Courier : p is Marshal ? Marshal : p is Stevedore ? Stevedore : p is Bellringer ? Bellringer : p is Scuff ? Scuff : Polisher) * (pulled ? Pull : 1));
}
