using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

/// The menus: pages of rows over a darkened picture, for keyboard, mouse and controller.
public class Menu : MonoBehaviour
{
    public class Row { public string label, hint = ""; public Action act, on; public Func<string> value; public Action<int> step; public Func<float> bar; public Action<float> set; }
    public class Page { public string title, text = ""; public Row[] rows; public int pick; public float veil = .38f, wide; }

    readonly List<Page> open = new List<Page>(); Action shut; RectTransform root, panel, knob; Image veil, mark; Text title, text, hint, keys, version; readonly List<Line> lines = new List<Line>(); class Line { public RectTransform box; public Text label, value; public Image back, fill; }
    static readonly Color Cream = new Color(.90f, .87f, .78f), Dim = new Color(.60f, .62f, .57f), Patina = new Color(.56f, .79f, .71f), Ink = new Color(.03f, .045f, .045f);
    Vector2 held; float again; float shown; bool dragging; const float Left = 130, Gap = 68, BarW = 250, ValueX = 560;
    public bool Shown => open.Count > 0; Page Now => open[open.Count - 1];
    /// For the test bot: where the menu stands.
    public string Title => Shown ? Now.title : ""; public string Picked => Shown && Now.rows.Length > 0 ? Now.rows[Now.pick].label : ""; public string Value => Shown && Now.rows[Now.pick].value != null ? Now.rows[Now.pick].value() : "";
    public bool Has(string label) { if (Shown) foreach (var r in Now.rows) if (r.label == label) return true; return false; }

    public void Init(Font font)
    {
        var c = gameObject.AddComponent<Canvas>(); c.renderMode = RenderMode.ScreenSpaceOverlay; c.sortingOrder = 20; var s = gameObject.AddComponent<CanvasScaler>(); s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; s.referenceResolution = new Vector2(1920, 1080); s.matchWidthOrHeight = 1; root = (RectTransform)transform;
        veil = Box(root, Color.black); Fill(veil.rectTransform); var p = Box(root, new Color(Ink.r, Ink.g, Ink.b, .91f)); panel = p.rectTransform; panel.anchorMin = Vector2.zero; panel.anchorMax = new Vector2(0, 1); panel.pivot = new Vector2(0, .5f); panel.anchoredPosition = Vector2.zero; panel.sizeDelta = new Vector2(820, 0);
        var edge = Box(panel, Patina * new Color(1, 1, 1, .55f)).rectTransform; edge.anchorMin = new Vector2(1, 0); edge.anchorMax = Vector2.one; edge.pivot = new Vector2(1, .5f); edge.sizeDelta = new Vector2(4, 0); edge.anchoredPosition = Vector2.zero;
        Text T(Transform on, Vector2 a, Vector2 at, int size, float w, TextAnchor al = TextAnchor.UpperLeft) { var g = new GameObject("text", typeof(RectTransform)); g.transform.SetParent(on, false); var t = g.AddComponent<Text>(); t.font = font; t.fontSize = size; t.alignment = al; t.color = Cream; t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Overflow; t.raycastTarget = false; var r = t.rectTransform; r.anchorMin = r.anchorMax = a; r.pivot = new Vector2(al == TextAnchor.UpperRight ? 1 : 0, a.y > .5f ? 1 : 0); r.anchoredPosition = at; r.sizeDelta = new Vector2(w, size * 1.4f); var d = g.AddComponent<Shadow>(); d.effectColor = new Color(0, 0, 0, .8f); d.effectDistance = new Vector2(2, -2); return t; }
        title = T(panel, new Vector2(0, 1), new Vector2(Left - 6, -96), 140, 1200); title.horizontalOverflow = HorizontalWrapMode.Overflow; text = T(panel, new Vector2(0, 1), new Vector2(Left, -250), 38, 1080); text.lineSpacing = 1.08f; hint = T(panel, Vector2.zero, new Vector2(Left, 118), 38, 640); hint.color = Dim; hint.alignment = TextAnchor.LowerLeft; keys = T(panel, Vector2.zero, new Vector2(Left, 54), 34, 1000); keys.color = Dim;
        version = T(root, new Vector2(1, 0), new Vector2(-40, 30), 34, 400, TextAnchor.UpperRight); version.color = Dim; version.text = Application.version;
        mark = Box(panel, Patina); mark.rectTransform.anchorMin = mark.rectTransform.anchorMax = new Vector2(0, 1); mark.rectTransform.pivot = new Vector2(0, .5f); mark.rectTransform.sizeDelta = new Vector2(10, 44);
        for (int i = 0; i < 9; i++)
        {
            var l = new Line(); var g = new GameObject("row", typeof(RectTransform)); g.transform.SetParent(panel, false); l.box = (RectTransform)g.transform; l.box.anchorMin = l.box.anchorMax = new Vector2(0, 1); l.box.pivot = new Vector2(0, .5f); l.box.sizeDelta = new Vector2(1060, Gap);
            l.label = T(l.box, new Vector2(0, .5f), new Vector2(0, -48), 54, 620); l.value = T(l.box, new Vector2(0, .5f), new Vector2(ValueX, -41), 46, 460); l.back = Box(l.box, new Color(.20f, .25f, .24f)); l.fill = Box(l.box, Patina); foreach (var b in new[] { l.back, l.fill }) { var r = b.rectTransform; r.anchorMin = r.anchorMax = new Vector2(0, .5f); r.pivot = new Vector2(0, .5f); r.anchoredPosition = new Vector2(ValueX, 0); r.sizeDelta = new Vector2(BarW, 16); } lines.Add(l);
        }
        foreach (var t in GetComponentsInChildren<Graphic>(true)) t.raycastTarget = false; root.gameObject.SetActive(false);
    }
    static Image Box(Transform on, Color c) { var g = new GameObject("box", typeof(RectTransform)); g.transform.SetParent(on, false); var i = g.AddComponent<Image>(); i.color = c; return i; }
    static void Fill(RectTransform r) { r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero; }

    /// Opens the first page. Back on that page calls "leave", or does nothing without one.
    public void Show(Page p, Action leave) { open.Clear(); shut = leave; shown = 0; gameObject.SetActive(true); Open(p); }
    public void Open(Page p) { open.Add(p); again = .25f; dragging = false; Draw(false); }
    public void Hide() { open.Clear(); gameObject.SetActive(false); }
    public void Back() { Options.Write(); if (open.Count > 1) { open.RemoveAt(open.Count - 1); Sound.Ui("clank", .14f, 1.5f); Draw(false); } else if (shut != null) { Sound.Ui("clank", .14f, 1.5f); shut(); } }

    public void Tick(Pad pad, float dt)
    {
        if (!Shown) return; shown += dt; if (!Options.Test) Cursor.visible = !pad.usingPad; var page = Now; int n = page.rows.Length, was = page.pick; var nav = pad.nav; bool fresh = false;
        // A held direction repeats, sliders faster than rows
        var dir = Mathf.Abs(nav.y) >= Mathf.Abs(nav.x) ? new Vector2(0, nav.y > .5f ? 1 : nav.y < -.5f ? -1 : 0) : new Vector2(nav.x > .5f ? 1 : nav.x < -.5f ? -1 : 0, 0); if (dir != held) { held = dir; fresh = dir != Vector2.zero; again = .36f; } else if (dir != Vector2.zero && (again -= dt) < 0) { fresh = true; again = dir.x != 0 ? .05f : .11f; }
        if (fresh && dir.y != 0) page.pick = (page.pick + (dir.y > 0 ? n - 1 : 1)) % n;
        int over = -1; if (!pad.usingPad) for (int i = 0; i < n; i++) if (RectTransformUtility.RectangleContainsScreenPoint(lines[i].box, pad.point, null)) over = i;
        if (over >= 0 && (pad.moved || pad.click) && !dragging) page.pick = over; if (page.pick != was) { Sound.Ui("step", .16f, 1.7f); page.rows[page.pick].on?.Invoke(); } var row = page.rows[page.pick];
        if (pad.click && over >= 0 && row.set != null && At(lines[over], pad.point) > -.06f) dragging = true; if (!pad.hold) { if (dragging) { Options.Write(); Sound.Ui("clank", .12f, 2); } dragging = false; }
        if (dragging) row.set(Mathf.Clamp01(At(lines[page.pick], pad.point))); else if (fresh && dir.x != 0 && row.step != null) { row.step((int)dir.x); Sound.Ui("clank", .12f, 2); }
        if (shown > .15f) { if (pad.ok || pad.click && over >= 0 && !dragging) { if (row.act != null) { Sound.Ui("clank", .22f, 1.2f); row.act(); return; } if (row.step != null && row.set == null) { row.step(1); Sound.Ui("clank", .12f, 2); } } else if (pad.back) { Back(); return; } }
        Draw(pad.usingPad);
    }
    /// How far along its bar a point lies: 0 is the left end, 1 the right.
    static float At(Line l, Vector2 p) { RectTransformUtility.ScreenPointToLocalPointInRectangle(l.back.rectTransform, p, null, out var q); return q.x / BarW; }

    void Draw(bool usingPad)
    {
        if (!Shown) return; var page = Now; veil.color = new Color(.02f, .03f, .03f, page.veil); title.text = page.title; title.fontSize = open.Count == 1 && page.title.Length < 12 ? 150 : 110; text.text = page.text; text.lineSpacing = page.text.Split('\n').Length > 13 ? .98f : 1.08f; bool wide = page.text != "" || Array.Exists(page.rows, r => r.value != null); panel.sizeDelta = new Vector2(page.wide > 0 ? page.wide : wide ? 1240 : 820, 0); text.rectTransform.sizeDelta = new Vector2(page.wide > 0 ? page.wide - Left - 30 : 1080, text.rectTransform.sizeDelta.y);
        float top = page.text == "" ? -330 : -250 - text.preferredHeight - 62;
        for (int i = 0; i < lines.Count; i++)
        {
            var l = lines[i]; bool on = i < page.rows.Length; if (l.box.gameObject.activeSelf != on) l.box.gameObject.SetActive(on); if (!on) continue; var r = page.rows[i]; bool me = i == page.pick; l.box.anchoredPosition = new Vector2(Left, top - Gap * i); l.label.text = r.label; l.label.color = me ? Cream : Dim; if (me) mark.rectTransform.anchoredPosition = new Vector2(Left - 34, top - Gap * i);
            bool bar = r.bar != null; l.back.enabled = l.fill.enabled = bar; if (bar) l.fill.rectTransform.sizeDelta = new Vector2(BarW * Mathf.Clamp01(r.bar()), 16); l.value.text = r.value == null ? "" : bar ? r.value() : $"<color=#8FC9B6><</color>  {r.value()}  <color=#8FC9B6>></color>"; l.value.color = me ? Cream : Dim; l.value.rectTransform.anchoredPosition = new Vector2(ValueX + (bar ? BarW + 26 : 0), -41);
        }
        hint.text = page.rows.Length > 0 ? page.rows[page.pick].hint : ""; string K(string a, string b) => $"<color=#8FC9B6>{(usingPad ? b : a)}</color>"; var now = page.rows[page.pick]; keys.text = (page.rows.Length > 1 ? $"{K("W S", "Stick")}  Choose        " : "") + (now.step != null ? $"{K("A D", "Left, right")}  Change        " : $"{K("Enter", "A")}  Select        ") + (open.Count > 1 || shut != null ? $"{K("Esc", "B")}  Back" : "");
    }
}
