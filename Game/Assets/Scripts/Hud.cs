using UnityEngine;
using UnityEngine.UI;

/// Quiet interface: bars, one prompt line and full-screen messages, built in code.
public class Hud : MonoBehaviour
{
    public Font font; RectTransform root; Image promptBack, hp, hpLag, st, foeHp, foeLag, foeStrain, veil, hurt; Text flasks, prompt, title, sub, foeName; GameObject bossRow, heroRow; CanvasGroup card; float hpShown = 1, foeShown = 1;
    static readonly Color Ink = new Color(.05f, .07f, .07f, .80f), Lime = new Color(.84f, .82f, .74f), Patina = new Color(.47f, .65f, .59f), Blood = new Color(.60f, .20f, .18f), Steel = new Color(.68f, .74f, .72f);

    void Awake()
    {
        var c = gameObject.AddComponent<Canvas>(); c.renderMode = RenderMode.ScreenSpaceOverlay; c.sortingOrder = 10; var s = gameObject.AddComponent<CanvasScaler>(); s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; s.referenceResolution = new Vector2(1920, 1080); s.matchWidthOrHeight = 1; root = (RectTransform)transform;
        hurt = Box("hurt", root, new Vector2(.5f, .5f), Vector2.zero, Vector2.zero, Color.clear); Fill(hurt.rectTransform);
        heroRow = Row("hero"); hp = Bar(heroRow, new Vector2(0, 1), new Vector2(64, -56), 430, 20, Blood, out hpLag); st = Bar(heroRow, new Vector2(0, 1), new Vector2(64, -86), 350, 12, Patina, out var full1); full1.enabled = false;
        flasks = Label(heroRow.transform, new Vector2(0, 1), new Vector2(64, -106), 46, TextAnchor.UpperLeft, 600);
        bossRow = Row("boss"); foeHp = Bar(bossRow, new Vector2(.5f, 0), new Vector2(-420, 104), 840, 18, Blood, out foeLag); foeStrain = Bar(bossRow, new Vector2(.5f, 0), new Vector2(-420, 80), 840, 8, Steel, out var full2); full2.enabled = false; Box("name back", bossRow.transform, new Vector2(.5f, 0), new Vector2(-120, 141), new Vector2(240, 44), Ink); foeName = Label(bossRow.transform, new Vector2(.5f, 0), new Vector2(0, 142), 36, TextAnchor.MiddleCenter, 900); foeName.text = "The Mason";
        promptBack = Box("prompt back", root, new Vector2(.5f, 0), new Vector2(-380, 229), new Vector2(760, 64), Ink); prompt = Label(root, new Vector2(.5f, 0), new Vector2(0, 230), 42, TextAnchor.MiddleCenter, 1400);
        veil = Box("veil", root, new Vector2(.5f, .5f), Vector2.zero, Vector2.zero, Color.black); Fill(veil.rectTransform);
        var g = new GameObject("card", typeof(RectTransform)); g.transform.SetParent(root, false); card = g.AddComponent<CanvasGroup>(); Fill((RectTransform)g.transform); title = Label(g.transform, new Vector2(.5f, .5f), new Vector2(0, 150), 110, TextAnchor.MiddleCenter, 1700); sub = Label(g.transform, new Vector2(.5f, .5f), new Vector2(0, -120), 44, TextAnchor.MiddleCenter, 1500); sub.lineSpacing = 1.25f; ((RectTransform)sub.transform).sizeDelta = new Vector2(1500, 420);
        foreach (var t in GetComponentsInChildren<Graphic>(true)) t.raycastTarget = false;
    }

    GameObject Row(string n) { var g = new GameObject(n, typeof(RectTransform)); g.transform.SetParent(root, false); Fill((RectTransform)g.transform); return g; }
    static void Fill(RectTransform r) { r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero; }
    Image Box(string n, Transform p, Vector2 anchor, Vector2 at, Vector2 size, Color c) { var g = new GameObject(n, typeof(RectTransform)); g.transform.SetParent(p, false); var i = g.AddComponent<Image>(); i.color = c; var r = i.rectTransform; r.anchorMin = r.anchorMax = anchor; r.pivot = new Vector2(0, .5f); r.anchoredPosition = at; r.sizeDelta = size; return i; }
    Image Bar(GameObject p, Vector2 a, Vector2 at, float w, float h, Color c, out Image lag) { Box("back", p.transform, a, at - new Vector2(4, 0), new Vector2(w + 8, h + 8), Ink); lag = Box("lag", p.transform, a, at, new Vector2(w, h), Lime * new Color(1, 1, 1, .7f)); return Box("fill", p.transform, a, at, new Vector2(w, h), c); }
    Text Label(Transform p, Vector2 a, Vector2 at, int size, TextAnchor align, float w) { var g = new GameObject("text", typeof(RectTransform)); g.transform.SetParent(p, false); var t = g.AddComponent<Text>(); t.font = font; t.fontSize = size; t.alignment = align; t.color = Lime; t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Overflow; var r = t.rectTransform; r.anchorMin = r.anchorMax = a; r.pivot = new Vector2(align == TextAnchor.UpperLeft ? 0 : .5f, align == TextAnchor.UpperLeft ? 1 : .5f); r.anchoredPosition = at; r.sizeDelta = new Vector2(w, size * 1.4f); var s = g.AddComponent<Shadow>(); s.effectColor = new Color(0, 0, 0, .8f); s.effectDistance = new Vector2(2, -2); return t; }
    static void Size(Image i, float full, float k) => i.rectTransform.sizeDelta = new Vector2(full * Mathf.Clamp01(k), i.rectTransform.sizeDelta.y);

    public void Tick(Hero h, Mason m, bool boss, bool playing, string line, float dt)
    {
        heroRow.SetActive(playing); bossRow.SetActive(boss && playing); float k = h.health / h.maxHealth, f = m.health <= 1.01f ? 0 : m.health / m.maxHealth; hpShown = Mathf.Max(k, Mathf.MoveTowards(hpShown, k, dt * .35f)); foeShown = Mathf.Max(f, Mathf.MoveTowards(foeShown, f, dt * .25f));
        Size(hp, 430, k); Size(hpLag, 430, hpShown); Size(st, 350, h.stamina / 100); Size(foeHp, 840, f); Size(foeLag, 840, foeShown); Size(foeStrain, 840, m.strain / Mason.StrainMax); foeStrain.color = m.Loose ? Color.Lerp(Steel, Color.white, Mathf.PingPong(Time.time * 4, 1)) : Steel;
        flasks.text = "Tonic  " + h.flasks; prompt.text = line; promptBack.enabled = line != ""; float pw = prompt.preferredWidth + 60; promptBack.rectTransform.sizeDelta = new Vector2(pw, 64); promptBack.rectTransform.anchoredPosition = new Vector2(-pw / 2, 229); hurt.color = new Color(.35f, .05f, .05f, k < .3f && playing ? .10f + .05f * Mathf.Sin(Time.time * 4) : 0);
    }
    public void Veil(float a) => veil.color = new Color(.02f, .03f, .03f, a);
    public void Card(string a, string b, float alpha) { title.text = a; sub.text = b; card.alpha = alpha; }
}
