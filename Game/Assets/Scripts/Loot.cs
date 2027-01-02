using UnityEngine;

/// Bolts are what the city runs on: every robot is held together by them, and whoever levels up at a punch clock pays with them.
public static class Loot
{
    public const int Polisher = 10, Courier = 12, Drummer = 25, Mason = 300, Marshal = 600, Find = 40; public const float Pull = 2.5f;
    public static int Worth(Small p, bool pulled) => p is Marshal ? Marshal : Mathf.RoundToInt((p is Drummer ? Drummer : p is Courier ? Courier : Polisher) * (pulled ? Pull : 1));
}
