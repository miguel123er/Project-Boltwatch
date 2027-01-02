using System.Collections.Generic;
using UnityEngine;

/// What the hero, the camera and the interface need to know about any robot that fights back.
public abstract class Foe : Actor
{
    public const float StrainMax = 100;
    public static readonly List<Foe> All = new List<Foe>();
    public float strain; [HideInInspector] public bool open;      // just shocked by somebody in the Polisher's armor: the next hit does more
    [HideInInspector] public Hero hero; [HideInInspector] public Rig rig; [HideInInspector] public bool awake;
    public System.Action<string> Happened;

    /// How much of every blow, jolt and perfect block adds to the strain. Bosses stand firmer; what the arena does to them (a pillar, their own hook) counts in full.
    protected virtual float Gives => 1;
    protected void Tire(float much) => strain += much * Gives;

    /// It has buckled and its bolt can be pulled.
    public abstract bool Loose { get; }
    public abstract bool Ending { get; }
    public abstract bool Gone { get; }
    public abstract bool Attacking { get; }
    public abstract bool Recovering { get; }
    public virtual bool Unblockable => false;
    /// Seconds until the current attack can hurt, or -1.
    public abstract float Incoming { get; }

    /// How close the hero may stand, how far from it the wrench reaches its bolt, how long its body lies on the floor, and how far the fight may move from its middle (0: anywhere).
    public virtual float Bulk => 1.85f; public virtual float Grip => 2.15f; /* how far beside its middle the bolt sits while it is down */ public virtual float Aside => 0; public virtual float Lying => 1.9f; public virtual float Arena => 0; public virtual Vector3 Middle => Pos;

    public abstract void Tick(float dt);
    public abstract bool Touch(Vector3 a, Vector3 b, float r, out Vector3 at, out string what);
    /// A blow shakes the upper body. Bosses lean with all their weight instead.
    protected virtual bool Jars => true; Jar jar;
    public void Rock(Vector3 way, float much, Vector3 at) { if (!Jars || Ending) return; if (!jar) jar = Jar.On(this); way.y = 0; way = (way.normalized + Flat(Pos - hero.Pos).normalized * .7f).normalized; var arm = Flat(at - Pos); jar.Kick(way, 17 * much, Mathf.Clamp(Vector3.Cross(arm, way).y * 40, -14, 14) * much); }
    public abstract void Struck(float dmg, float str, Vector3 at, bool heavy, string what);
    /// The jolt: little damage, a lot of strain.
    public abstract void Shocked(float dmg, float str);
    public abstract void Unbolt();

    protected virtual void OnEnable() => All.Add(this);
    protected virtual void OnDisable() => All.Remove(this);
    protected static Vector3 Flat(Vector3 v) { v.y = 0; return v; }
}
