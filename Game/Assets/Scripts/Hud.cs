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
        Ring(); Purse();
        for (int i = 0; i < small.Length; i++) { var g1 = Row("small"); var s1 = Bar(g1, Vector2.zero, Vector2.zero, 130, 8, Blood, out var l1); var s2 = Bar(g1, Vector2.zero, new Vector2(0, -12), 130, 5, Steel, out var l2); l1.enabled = l2.enabled = false; small[i] = g1; smallHp[i] = s1; smallStrain[i] = s2; g1.SetActive(false); }
        noteBack = Box("note", root, new Vector2(1, .5f), new Vector2(-780, 40), new Vector2(710, 460), new Color(.80f, .76f, .64f, .96f)); noteHead = Label(noteBack.transform, new Vector2(.5f, 1), new Vector2(0, -56), 50, TextAnchor.MiddleCenter, 620); noteBody = Label(noteBack.transform, new Vector2(0, 1), new Vector2(46, -108), 44, TextAnchor.UpperLeft, 618); foreach (var t1 in new[] { noteHead, noteBody }) { t1.color = new Color(.14f, .16f, .15f); t1.GetComponent<Shadow>().enabled = false; } noteBody.lineSpacing = 1.1f; noteBack.gameObject.SetActive(false);
        veil = Box("veil", root, new Vector2(.5f, .5f), Vector2.zero, Vector2.zero, Color.black); Fill(veil.rectTransform);
        var g = new GameObject("card", typeof(RectTransform)); g.transform.SetParent(root, false); card = g.AddComponent<CanvasGroup>(); Fill((RectTransform)g.transform); title = Label(g.transform, new Vector2(.5f, .5f), new Vector2(0, 150), 110, TextAnchor.MiddleCenter, 1700); sub = Label(g.transform, new Vector2(.5f, .5f), new Vector2(0, -120), 44, TextAnchor.MiddleCenter, 1500); sub.lineSpacing = 1.25f; ((RectTransform)sub.transform).sizeDelta = new Vector2(1500, 420);
        caption = Label(root, new Vector2(.5f, 0), new Vector2(0, 150), 50, TextAnchor.MiddleCenter, 1500);
        // The punch card: four rows of holes, one for every level
        punch = Box("punch card", root, new Vector2(.5f, .5f), new Vector2(-520, 20), new Vector2(1040, 720), new Color(.80f, .76f, .64f, 1)).gameObject; var ink = new Color(.14f, .16f, .15f); Text Ink1(Vector2 a, Vector2 at, int size, TextAnchor al, float w) { var t = Label(punch.transform, a, at, size, al, w); t.color = ink; t.GetComponent<Shadow>().enabled = false; return t; }
        Box("stripe", punch.transform, new Vector2(0, 1), new Vector2(0, -60), new Vector2(1040, 104), new Color(.31f, .47f, .43f)); punchHead = Ink1(new Vector2(0, 1), new Vector2(44, -28), 56, TextAnchor.UpperLeft, 600); punchHead.color = Lime; punchHead.text = "Night shift"; punchFree = Ink1(new Vector2(1, 1), new Vector2(-230, -58), 40, TextAnchor.MiddleCenter, 400); punchFree.color = Lime;
        for (int i = 0; i < Traits.Count; i++)
        {
            rows[i] = Box("row", punch.transform, new Vector2(0, 1), new Vector2(24, -176 - 92 * i), new Vector2(992, 84), Color.clear); var t = Ink1(new Vector2(0, 1), new Vector2(48, -152 - 92 * i), 46, TextAnchor.UpperLeft, 400); t.text = Traits.Names[i];
            for (int j = 0; j < Traits.Max; j++) { Box("hole edge", punch.transform, new Vector2(0, 1), new Vector2(520 + 92 * j, -176 - 92 * i), new Vector2(56, 56), new Color(.52f, .49f, .40f)); holes[i, j] = Box("hole", punch.transform, new Vector2(0, 1), new Vector2(526 + 92 * j, -176 - 92 * i), new Vector2(44, 44), ink); }
        }
        punchSays = Ink1(new Vector2(0, 1), new Vector2(48, -540), 42, TextAnchor.UpperLeft, 944); punchCost = Ink1(new Vector2(0, 1), new Vector2(48, -652), 44, TextAnchor.UpperLeft, 944); punchKeys = Label(punch.transform, new Vector2(.5f, 0), new Vector2(0, -44), 38, TextAnchor.MiddleCenter, 1400); punch.SetActive(false);
        // A piece of armor just taken: its picture, its name, whose it is and what it does
        foundBack = Box("found", root, new Vector2(1, 0), new Vector2(-760, 452), new Vector2(700, 188), Ink); foundPic = new GameObject("picture", typeof(RectTransform)).AddComponent<RawImage>(); foundPic.transform.SetParent(foundBack.transform, false); var fr = foundPic.rectTransform; fr.anchorMin = fr.anchorMax = new Vector2(0, .5f); fr.pivot = new Vector2(0, .5f); fr.anchoredPosition = new Vector2(16, 0); fr.sizeDelta = new Vector2(136, 136);
        foundHead = Label(foundBack.transform, new Vector2(0, 1), new Vector2(172, -14), 46, TextAnchor.UpperLeft, 516); foundLine = Label(foundBack.transform, new Vector2(0, 1), new Vector2(172, -68), 33, TextAnchor.UpperLeft, 510); foundLine.lineSpacing = .95f; foundBack.gameObject.SetActive(false);
        foreach (var t in GetComponentsInChildren<Graphic>(true)) t.raycastTarget = false;
    }
    Image foundBack; RawImage foundPic; Text foundHead, foundLine; float foundT;
    public void Found(Texture pic, string head, string line) { foundPic.texture = pic; foundHead.text = head; foundLine.text = line; foundT = 7; foundBack.gameObject.SetActive(true); }

    GameObject Row(string n) { var g = new GameObject(n, typeof(RectTransform)); g.transform.SetParent(root, false); Fill((RectTransform)g.transform); return g; }
    static void Fill(RectTransform r) { r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero; }
    Image Box(string n, Transform p, Vector2 anchor, Vector2 at, Vector2 size, Color c) { var g = new GameObject(n, typeof(RectTransform)); g.transform.SetParent(p, false); var i = g.AddComponent<Image>(); i.color = c; var r = i.rectTransform; r.anchorMin = r.anchorMax = anchor; r.pivot = new Vector2(0, .5f); r.anchoredPosition = at; r.sizeDelta = size; return i; }
    Image Bar(GameObject p, Vector2 a, Vector2 at, float w, float h, Color c, out Image lag) { Box("back", p.transform, a, at - new Vector2(4, 0), new Vector2(w + 8, h + 8), Ink); lag = Box("lag", p.transform, a, at, new Vector2(w, h), Lime * new Color(1, 1, 1, .7f)); return Box("fill", p.transform, a, at, new Vector2(w, h), c); }
    Text Label(Transform p, Vector2 a, Vector2 at, int size, TextAnchor align, float w) { var g = new GameObject("text", typeof(RectTransform)); g.transform.SetParent(p, false); var t = g.AddComponent<Text>(); t.font = font; t.fontSize = size; t.alignment = align; t.color = Lime; t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Overflow; var r = t.rectTransform; r.anchorMin = r.anchorMax = a; r.pivot = new Vector2(align == TextAnchor.UpperLeft ? 0 : .5f, align == TextAnchor.UpperLeft ? 1 : .5f); r.anchoredPosition = at; r.sizeDelta = new Vector2(w, size * 1.4f); var s = g.AddComponent<Shadow>(); s.effectColor = new Color(0, 0, 0, .8f); s.effectDistance = new Vector2(2, -2); return t; }
    static void Size(Image i, float full, float k) => i.rectTransform.sizeDelta = new Vector2(full * Mathf.Clamp01(k), i.rectTransform.sizeDelta.y);

    public void Tick(Hero h, Mason m, bool boss, bool playing, string line, float dt, bool high)
    {
        // A hint in the middle of a fight stands high in the picture, clear of the feet and of whatever runs over the ground
        var end = new Vector2(.5f, high ? 1 : 0); float y = high ? -250 : 229; prompt.rectTransform.anchorMin = prompt.rectTransform.anchorMax = promptBack.rectTransform.anchorMin = promptBack.rectTransform.anchorMax = end; prompt.rectTransform.anchoredPosition = new Vector2(0, y + 1);
        heroRow.SetActive(playing); bossRow.SetActive(boss && playing); float k = h.health / h.maxHealth, f = m.health <= 1.01f ? 0 : m.health / m.maxHealth; hpShown = Mathf.Max(k, Mathf.MoveTowards(hpShown, k, dt * .35f)); foeShown = Mathf.Max(f, Mathf.MoveTowards(foeShown, f, dt * .25f));
        Size(hp, 430, k); Size(hpLag, 430, hpShown); Size(st, 350, h.stamina / Traits.Stamina); Size(foeHp, 840, f); Size(foeLag, 840, foeShown); Size(foeStrain, 840, m.strain / Foe.StrainMax); foeStrain.color = m.Loose ? Color.Lerp(Steel, Color.white, Mathf.PingPong(Time.time * 4, 1)) : Steel;
        if (foundT > 0 && ((foundT -= dt) <= 0 || !playing)) { foundT = 0; foundBack.gameObject.SetActive(false); } Coil(h, dt); flasks.text = "Tonic  " + h.flasks + (Armed ? $"\n<size=34><color=#8FC9B6>{ArmKey}</color>  {Arms.Now.name}{(h.Tempo > 0 ? $"   <color=#F2D27A>in time {h.Tempo}</color>" : "")}</size>" : "") + OffLine(h); prompt.text = line; promptBack.enabled = line != ""; float pw = prompt.preferredWidth + 60; promptBack.rectTransform.sizeDelta = new Vector2(pw, 64); promptBack.rectTransform.anchoredPosition = new Vector2(-pw / 2, y); hurt.color = new Color(.35f, .05f, .05f, k < .3f && playing ? .10f + .05f * Mathf.Sin(Time.time * 4) : 0);
    }
    public static string OffKey = "G"; public static bool OffHand;      // something for the left hand
    static string OffLine(Hero h)
    {
        if (!OffHand) return ""; string s = Arms.Now.both ? "<color=#70756F>Both hands full</color>" : Offs.Gun ? $"{Offs.Now.name}   {(h.Dry > 0 ? "<color=#D0685C>" : h.load >= .99f ? "<color=#F2D27A>" : "<color=#70756F>")}{(int)(h.load + .01f)} of {Offs.Full}</color>" : Offs.Held == 0 ? "<color=#70756F>Left hand free</color>" : Offs.Now.name; return $"\n<size=34><color=#8FC9B6>{OffKey}</color>  {s}</size>";
    }
    /// The jolt's coil, bottom left: a ring that fills clockwise with every hit, and lights up with its key beside it when it is full.
    RectTransform ring; Image coil, coilBack, coilBolt; Text coilKey; float coilShown, coilPop; bool coilFull; public static string JoltKey = "C", ArmKey = "X"; public static bool Armed;      // more than one weapon to choose from
    void Ring()
    {
        const int n = 48; Sprite Draw(System.Func<float, float, bool> on, int w) { var t = new Texture2D(w, w, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; for (int y = 0; y < w; y++) for (int x = 0; x < w; x++) t.SetPixel(x, y, on(x - w / 2f + .5f, y - w / 2f + .5f) ? Color.white : Color.clear); t.Apply(); return Sprite.Create(t, new Rect(0, 0, w, w), Vector2.one / 2, 1); }
        var disc = Draw((x, y) => x * x + y * y < 23.6f * 23.6f, n); var band = Draw((x, y) => { float r = Mathf.Sqrt(x * x + y * y); return r < 21.6f && r > 15.4f; }, n); string[] art = { "....##..", "...##...", "..##....", ".######.", "....##..", "...##...", "..##....", ".##.....", ".#......" }; var bolt = Draw((x, y) => { int c = Mathf.FloorToInt(x + 4), r = Mathf.FloorToInt(4.5f - y); return r >= 0 && r < art.Length && c >= 0 && c < 8 && art[r][c] == '#'; }, 12);
        coilBack = Box("coil", heroRow.transform, Vector2.zero, new Vector2(64, 136), new Vector2(144, 144), Ink); coilBack.sprite = disc; ring = coilBack.rectTransform; ring.pivot = new Vector2(.5f, .5f); ring.anchoredPosition = new Vector2(136, 136);
        Image In(string what, Sprite s, float size, Color c) { var i = Box(what, ring, new Vector2(.5f, .5f), Vector2.zero, new Vector2(size, size), c); i.rectTransform.pivot = new Vector2(.5f, .5f); i.rectTransform.anchoredPosition = Vector2.zero; i.sprite = s; return i; }
        In("groove", band, 144, new Color(.22f, .28f, .27f, .9f)); coil = In("charge", band, 144, Patina); coil.type = Image.Type.Filled; coil.fillMethod = Image.FillMethod.Radial360; coil.fillOrigin = (int)Image.Origin360.Top; coil.fillClockwise = true; coilBolt = In("bolt", bolt, 72, Patina); coilKey = Label(heroRow.transform, Vector2.zero, new Vector2(136, 222), 42, TextAnchor.MiddleCenter, 260);
    }
    void Coil(Hero h, float dt)
    {
        bool on = Traits.Jolt; ring.gameObject.SetActive(on); coilKey.enabled = on && h.coil >= 100; if (!on) { coilShown = 0; coilFull = false; return; }
        float to = h.coil / 100; coilShown = to < coilShown ? to : Mathf.MoveTowards(coilShown, to, dt * 1.6f); coil.fillAmount = coilShown; bool full = h.coil >= 100; if (full && !coilFull) coilPop = 1; coilFull = full; coilPop = Mathf.Max(0, coilPop - dt * 2.4f);
        var bright = Color.Lerp(new Color(.62f, .90f, .84f), Color.white, .5f + .5f * Mathf.Sin(Time.time * 5)); coil.color = full ? bright : new Color(.42f, .62f, .57f); coilBolt.color = full ? bright : new Color(.38f, .46f, .44f); ring.localScale = Vector3.one * (1 + .22f * coilPop * coilPop); ring.anchoredPosition = new Vector2(136 + (h.Dud > 0 ? Mathf.Sin(Time.time * 70) * 9 * h.Dud / .4f : 0), 136); coilKey.text = $"<color=#8FC9B6>{JoltKey}</color>  Jolt";
    }
    /// The hero's bolts, top right, with what has just come in beside them.
    GameObject purse; Image nut; Text purseN, purseUp; float shownBolts, upT, hop; int up; bool counted;
    void Purse()
    {
        string[] hex = { "...######...", "..########..", ".##########.", ".###....###.", "###......###", "###......###", "###......###", "###......###", ".###....###.", ".##########.", "..########..", "...######..." }; var t = new Texture2D(12, 12, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; for (int y = 0; y < 12; y++) for (int x = 0; x < 12; x++) t.SetPixel(x, 11 - y, hex[y][x] != '#' ? Color.clear : y < 2 || y < 5 && x < 2 ? new Color(1, .93f, .74f) : y > 9 || x > 10 ? new Color(.60f, .46f, .28f) : new Color(.86f, .70f, .44f)); t.Apply();
        purse = Row("purse"); Box("back", purse.transform, Vector2.one, new Vector2(-236, -66), new Vector2(172, 60), Ink); nut = Box("nut", purse.transform, Vector2.one, new Vector2(-204, -66), new Vector2(36, 36), Color.white); nut.rectTransform.pivot = Vector2.one / 2; nut.sprite = Sprite.Create(t, new Rect(0, 0, 12, 12), Vector2.one / 2, 1);
        purseN = Label(purse.transform, Vector2.one, new Vector2(-176, -43), 46, TextAnchor.UpperLeft, 300); purseUp = Label(purse.transform, Vector2.one, new Vector2(-176, -104), 38, TextAnchor.UpperLeft, 300);
    }
    /// Another few have arrived at the hero's belt.
    public void Gain(int n) { up = upT > 0 ? up + n : n; upT = 1.8f; hop = 1; }
    public void Bolts(bool on, int n, float dt)
    {
        purse.SetActive(on); if (!on) { upT = 0; return; } if (!counted) { counted = true; shownBolts = n; } shownBolts = Mathf.MoveTowards(shownBolts, n, dt * Mathf.Max(60, Mathf.Abs(n - shownBolts) * 7)); upT -= dt; hop = Mathf.Max(0, hop - dt * 5);
        purseN.text = Mathf.RoundToInt(shownBolts).ToString(); nut.rectTransform.localScale = Vector3.one * (1 + .25f * hop); nut.rectTransform.localRotation = Quaternion.Euler(0, 0, -30 * hop); purseUp.text = upT > 0 ? "+" + up : ""; purseUp.color = new Color(.93f, .76f, .44f, Mathf.Clamp01(upT * 2));
    }
    Image aimed; Image noteBack; Text noteHead, noteBody, punchCost, punchHead, punchFree, punchSays, punchKeys; GameObject punch; readonly GameObject[] small = new GameObject[8]; readonly Image[] smallHp = new Image[8], smallStrain = new Image[8], rows = new Image[Traits.Count]; readonly Image[,] holes = new Image[Traits.Count, Traits.Max];
    /// Little bars over the heads of small robots that are awake.
    public void Small(Camera cam, Small[] all, bool on)
    {
        // A courier that takes aim from outside the picture is announced at that edge
        if (!aimed) { aimed = Box("aimed", root, new Vector2(.5f, .5f), Vector2.zero, new Vector2(14, 120), Lime); aimed.raycastTarget = false; } float side = 0; if (on) foreach (var p in all) if (p is Courier q && q.isActiveAndEnabled && q.Aiming) { var v = cam.WorldToViewportPoint(q.Bone("head").position); if (v.z < 0 || v.x < 0 || v.x > 1) side = Vector3.Dot(cam.transform.right, q.Pos - cam.transform.position) < 0 ? -1 : 1; }
        aimed.enabled = side != 0; if (side != 0) { aimed.rectTransform.anchorMin = aimed.rectTransform.anchorMax = new Vector2(side < 0 ? 0 : 1, .5f); aimed.rectTransform.anchoredPosition = new Vector2(side < 0 ? 26 : -40, 0); aimed.color = new Color(.90f, .87f, .78f, .45f + .45f * Mathf.PingPong(Time.time * 5, 1)); }
        int n = 0; float k = root.localScale.x <= 0 ? 1 : root.localScale.x;
        foreach (var p in all)
        {
            if (n >= small.Length || !on || !p.isActiveAndEnabled || !p.awake || p.Ending || p is Marshal || p is Stevedore || p is Bellringer) continue; var s = cam.WorldToScreenPoint(p.Bone("head").position + Vector3.up * .48f); if (s.z < .5f || s.z > 15) continue;
            small[n].SetActive(true); var r = (RectTransform)small[n].transform; r.anchoredPosition = new Vector2(s.x / k - 65, s.y / k); Size(smallHp[n], 130, p.health / p.maxHealth); Size(smallStrain[n], 130, p.strain / Foe.StrainMax); smallStrain[n].color = p.Loose ? Color.Lerp(Steel, Color.white, Mathf.PingPong(Time.time * 4, 1)) : Steel; n++;
        }
        for (; n < small.Length; n++) small[n].SetActive(false);
    }
    public void Note(string head, string body, float dt) { bool on = head != ""; if (on) { noteHead.text = head; noteBody.text = body; noteBack.rectTransform.sizeDelta = new Vector2(710, noteBody.cachedTextGeneratorForLayout.GetPreferredHeight(body, noteBody.GetGenerationSettings(new Vector2(606, 0))) / noteBody.pixelsPerUnit + 158); } if (noteBack.gameObject.activeSelf != on) noteBack.gameObject.SetActive(on); }
    public void Clock(int pick, int[] fitted, int[] before, int free, int cost, string says, string keys)
    {
        bool on = pick >= 0; if (punch.activeSelf != on) punch.SetActive(on); if (!on) return; punchFree.text = free == 1 ? "1 bolt" : free + " bolts"; punchSays.text = says; bool full = fitted[pick] >= Traits.Max; punchCost.text = full ? "This row is full." : free >= cost ? $"The next level costs {cost} bolts." : $"The next level costs {cost} bolts. {cost - free} more to go."; punchCost.color = !full && free >= cost ? new Color(.16f, .38f, .32f) : new Color(.48f, .20f, .15f); punchKeys.text = keys;
        for (int i = 0; i < Traits.Count; i++) { rows[i].color = i == pick ? new Color(.90f, .87f, .76f) : Color.clear; for (int j = 0; j < Traits.Max; j++) holes[i, j].color = j < before[i] ? Patina : j < fitted[i] ? new Color(.84f, .62f, .26f) : i == pick && j == fitted[i] && free >= cost ? Color.Lerp(new Color(.14f, .16f, .15f), new Color(.44f, .40f, .28f), .5f + .5f * Mathf.Sin(Time.time * 5)) : new Color(.14f, .16f, .15f); }
    }
    Text caption; /// A line of the story, low in the picture while the game goes on.
    public void Caption(string s, float alpha) { caption.text = s; caption.color = new Color(.90f, .87f, .78f, alpha); caption.GetComponent<Shadow>().effectColor = new Color(0, 0, 0, .85f * alpha); }
    /// Out of the way while the pause menu is up.
    public void Hide(bool on) => GetComponent<Canvas>().enabled = !on;
    public void Veil(float a) => veil.color = new Color(.02f, .03f, .03f, a);
    public void Card(string a, string b, float alpha) { title.text = a; sub.text = b; card.alpha = alpha; }
}
