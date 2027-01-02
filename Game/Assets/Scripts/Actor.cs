using System.Collections.Generic;
using UnityEngine;

/// Shared body for the hero and robots: plays a movement, keeps its clock, moves the body and freezes on impact.
[RequireComponent(typeof(CharacterController))]
public abstract class Actor : MonoBehaviour
{
    public TextAsset clipData;
    public Animator anim;
    public float health, maxHealth = 100;
    [HideInInspector] public Clip cur;
    [HideInInspector] public float t, prevT, rate = 1, freeze;
    protected ClipSet clips;
    protected CharacterController cc;
    protected Vector3 push; float fall;
    readonly Dictionary<string, Transform> bones = new Dictionary<string, Transform>();
    Renderer[] skins; MaterialPropertyBlock block; float flash; Color flashColor;
    static readonly int FlashId = Shader.PropertyToID("_Flash");

    public Vector3 Pos => transform.position;
    public bool Dead => health <= 0;
    /// True while the whole body tumbles or lies down and no foot carries it.
    public virtual bool FeetFree => false;

    protected virtual void Awake()
    {
        cc = GetComponent<CharacterController>(); clips = ClipSet.Load(clipData); health = maxHealth; anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
        foreach (var b in anim.GetComponentsInChildren<Transform>()) bones[b.name] = b;
        skins = anim.GetComponentsInChildren<Renderer>(); block = new MaterialPropertyBlock(); block.SetFloat("_Solid", this is Hero ? 1 : 0); block.SetColor("_Rim", new Color(.80f, 1.0f, .98f) * (this is Hero ? 1.5f : this is Mason ? 1.15f : 1.7f)); foreach (var r in skins) r.SetPropertyBlock(block);
    }

    public Transform Bone(string n) => bones[n]; public bool Has(string n) => bones.ContainsKey(n);
    /// A point on a bone: metres along it.
    public Vector3 Along(string bone, float metres) { var b = bones[bone]; return b.position + b.up * metres; }

    protected void Do(string name, float fade = .1f, float speed = 1, float from = 0)
    {
        cur = clips[name]; t = from; prevT = from - .0001f; rate = speed; anim.CrossFadeInFixedTime(name, fade, 0, from);
    }

    protected bool Crossed(float x) => x >= 0 && prevT < x && t >= x;

    /// Advances the clock. Returns the time that really passed for this body (zero while frozen by a hit).
    protected float Step(float dt)
    {
        if (flash > 0) { flash -= dt * 7; Tint(flash > 0 ? flashColor * flash : Color.clear); }
        if (freeze > 0) { freeze -= dt; anim.speed = 0; prevT = t; return 0; }
        anim.speed = rate; prevT = t; t += dt * rate; return dt;
    }

    protected void Move(Vector3 planar, float dt)
    {
        if (dt <= 0) return;
        if (cur != null && cur.move != null && cur.move.Length == 3 && cur.move[1] > cur.move[0])
        {
            float a = Mathf.InverseLerp(cur.move[0], cur.move[1], prevT), b = Mathf.InverseLerp(cur.move[0], cur.move[1], t);
            planar += transform.forward * (cur.move[2] * (b - a) * MoveScale() / dt);
        }
        fall = cc.isGrounded ? -2 : fall - 20 * dt; push = Vector3.Lerp(push, Vector3.zero, 1 - Mathf.Exp(-7 * dt));
        cc.Move((planar + push + Vector3.up * fall) * dt);
    }

    protected virtual float MoveScale() => 1;
    protected void Turn(Vector3 dir, float degrees) { dir.y = 0; if (dir.sqrMagnitude > .0001f) transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(dir), degrees); }
    public void Blink(Color c) { flashColor = c; flash = 1; Tint(c); }
    void Tint(Color c) { foreach (var r in skins) { if (!r) continue; r.GetPropertyBlock(block); block.SetColor(FlashId, c); r.SetPropertyBlock(block); } }

    public static float SegmentDistance(Vector3 p1, Vector3 q1, Vector3 p2, Vector3 q2, out Vector3 on)
    {
        Vector3 d1 = q1 - p1, d2 = q2 - p2, r = p1 - p2; float a = Vector3.Dot(d1, d1), e = Vector3.Dot(d2, d2), f = Vector3.Dot(d2, r), s, u;
        if (a < 1e-6f && e < 1e-6f) { on = p2; return r.magnitude; }
        if (a < 1e-6f) { s = 0; u = Mathf.Clamp01(f / e); }
        else
        {
            float c = Vector3.Dot(d1, r);
            if (e < 1e-6f) { u = 0; s = Mathf.Clamp01(-c / a); }
            else
            {
                float b = Vector3.Dot(d1, d2), den = a * e - b * b; s = den > 1e-6f ? Mathf.Clamp01((b * f - c * e) / den) : 0; u = (b * s + f) / e;
                if (u < 0) { u = 0; s = Mathf.Clamp01(-c / a); } else if (u > 1) { u = 1; s = Mathf.Clamp01((b - c) / a); }
            }
        }
        on = p2 + d2 * u; return Vector3.Distance(p1 + d1 * s, on);
    }
}
