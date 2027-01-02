using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

/// Runs the game: title, play, pause, the punch clock, loss and win. Story walks from the lab up to the hall; Fight is the Mason alone.
public class Game : MonoBehaviour
{
    public Hero hero; public Mason mason; public Rig rig; public Hud hud; public Sound sound; public Transform gate, speaker; [HideInInspector] public Lift lift; public World world; public GameObject lab, square; public Float wagon; public int squareFrom; public Spot[] spots; public Small[] robots; public Menu menu; public UnityEngine.Rendering.Volume look; public Transform entrance; public Vector3[] route = { }, viewFrom = { }, viewTo = { }; public string[] viewNames = { }; public Spot Near => near; public Spot Reading => reading;
    public enum State { Title, Play, Paused, Clock, Lost, Won } public enum Mode { Story, Fight } public static Mode mode; [HideInInspector] public State state; [HideInInspector] public float time; public static int tries = 1; static bool seenTitle;
    public Bot bot; float since, lockHint = 6; bool usingPad; Vector3 gateShut, doorShut; Spot near, reading; string toast = "", by = ""; Pile lost; int coming, streak; float streakT; readonly int[] atOpen = new int[Traits.Count]; float toastT; bool urgent; int pick; bool door, first; [HideInInspector] public bool story; static bool again;

    void Awake()
    {
        Time.maximumDeltaTime = .05f; hero.foe = mason; hero.rig = rig; hero.view = rig.transform; mason.hero = hero; mason.rig = rig; rig.hero = hero; rig.foe = mason; gateShut = gate.position; doorShut = entrance.position; foreach (var p in robots) { p.hero = hero; p.rig = rig; p.Happened += e => Small(p, e); }
        Bot.Setup(this); Save.OnDisk = !bot || Bot.Checks; Options.Test = bot; Options.Apply(look); menu.Init(hud.font); Stats.Begin(this); Stats.Fresh(); sound.Init(speaker.position); mason.Happened += On; hero.Jolted += () => { if (story) Stats.Journey("jolt", this); }; global::Small.Haven = false; state = seenTitle && again || bot && !Bot.Checks ? State.Play : State.Title; seenTitle = true;
    }

    void Start() { if (bot && !Bot.Checks) { Save.Fresh(); if (Bot.Square) { Save.Now.Add("Mason"); Save.Now.place = 1; } } else Save.Load(); Enter(bot && !Bot.Checks ? Bot.Lab || Bot.Square ? Mode.Story : Mode.Fight : mode); if (state == State.Title) { Sound.Mood("title"); menu.Show(TitlePage(), null); } Mouse(menu.Shown); }

    /// The punch clocks by the number the save keeps. 0 is the bed the story starts in.
    static readonly string[] Places = { "Home", "Canteen", "Tram stop", "Harbor office", "Cathedral ledge" }; static string PlaceName(int i) => i >= 0 && i < Places.Length ? Places[i] : Places[1];
    /// Puts everything in place for one of the two ways to play.
    public void Enter(Mode m)
    {
        mode = m; story = m == Mode.Story; Gear.Worn = story ? Save.Now.worn : Gear.Nothing(); Arms.Held = story && Arms.Has(Save.Now.arm) ? Save.Now.arm : 0; Offs.Held = story && Offs.Has(Save.Now.off) ? Save.Now.off : 0; hero.Be(Save.Now.woman); Piece.Clear(); lying = null; fitting = false; Canister.Clear(); opening = -1; coming = 0; lost = Pile.Put(lost, Vector3.zero, 0); hud.Caption("", 0); if (mason.Gone) { mason.Up(); gate.position = gateShut; } hero.foe = rig.foe = mason; hero.locked = false; lab.SetActive(story); if (!story) { Traits.Fitted = new int[Traits.Count]; world.Tick(hero.Pos, 0); hero.Rest(); hero.Place(new Vector3(0, .03f, -8.9f), 0); rig.yaw = 0; rig.Snap(); world.Jump(); world.Tick(hero.Pos, 0); Sound.Mood("dread"); return; }
        Traits.Fitted = Save.Now.fitted; var at = Save.Now.place == 0 ? Of("wake") : Of("clock", PlaceName(Save.Now.place)); if (Save.Now.Has("Mason")) { mason.Down(); gate.position = gateShut + Vector3.up * 6.1f; } float yaw = at.transform.eulerAngles.y; hero.Place(at.transform.position + Vector3.up * .03f, yaw); hero.Rest(); rig.yaw = yaw + (at.kind == "clock" ? 30 : 0); rig.pitch = 12; rig.Snap(); world.Jump(); world.Tick(hero.Pos, 0);
        foreach (var s in spots) { s.read = Save.Now.Has("read " + s.title); s.done = (s.kind == "hatch" || s.kind == "bolt" || s.kind == "latch" || s.kind == "float" || s.kind == "stuck") && Save.Now.Has(s.title); if (s.kind == "float") wagon.Put(s.done); if (s.thing && s.kind != "note") s.thing.SetActive(!s.done); if (s.kind == "radio" && !s.voice) s.voice = Sound.Radio(s.transform); } if (Save.Now.pile > 0) lost = Pile.Put(lost, new Vector3(Save.Now.px, Save.Now.py, Save.Now.pz), Save.Now.pile); Lay(); Gates.Set(); if (lift) lift.Set(); Sound.Mood("lab");
    }
    /// The Mason's armor that the hero left behind lies where it came off. Two of its pieces never were on that robot: they wait in the square.
    static readonly (int place, Vector3 at)[] Left = { (1, new Vector3(1.3f, .3f, 1.5f)), (2, new Vector3(-1.3f, .3f, 1.2f)), (0, new Vector3(0, 4.9f, 78.2f)), (3, new Vector3(-12.3f, 4, 44.2f)), (Gear.Weapon, new Vector3(2.6f, .3f, -.9f)), (Gear.Off, new Vector3(-2.6f, .3f, -.9f)) };
    void Lay() { foreach (var (place, at) in Left) if (!Gear.Has(Gear.Mason, place) && (place == 0 || place == 3 || Save.Now.Has("Mason"))) Piece.Put(Gear.Mason, place, at, at, false); var mace = new Vector3(2.4f, 3.6f, 66.4f); if (Save.Now.Has("Marshal") && !Gear.Has(Gear.Marshal, Gear.Weapon)) Piece.Put(Gear.Marshal, Gear.Weapon, mace, mace, false); }
    /// Armor is a find, not a wage: one pull in four or so gives a piece. Every pull without one makes the next likelier, so nobody hunts the same robot forever.
    bool Luck(int set) { var s = Save.Now; if (s.dry == null || s.dry.Length != Gear.Sets) s.dry = new int[Gear.Sets]; bool yes = UnityEngine.Random.value < Gear.Drop + Gear.Dry * s.dry[set]; s.dry[set] = yes ? 0 : s.dry[set] + 1; return yes; }
    /// Pulled whole and with some luck, a robot gives up the next piece of its armor. With nothing new left it has a few more bolts.
    void Shed(int set, int n, Vector3 chest, Vector3 foot)
    {
        if (story && set != Gear.Mason && Gear.Next(set) != Gear.None && !Luck(set)) return;
        if (!story) return; var side = hero.Pos - foot; side.y = 0; side = side.sqrMagnitude > .01f ? side.normalized : Vector3.forward;
        for (int i = 0; i < n; i++) { int p = Gear.Next(set); if (p == Gear.None) { Pay(Gear.Extra, chest); continue; } Piece.Put(set, p, chest, foot + Quaternion.Euler(0, n == 1 ? 75 : i == 0 ? 70 : -70, 0) * side * (set == Gear.Mason ? 2.4f : 1.35f) + Vector3.up * .1f, true); }
    }
    /// What a boss leaves for the hero to fight with.
    void Leave(int set, Vector3 chest, Vector3 foot, int place = Gear.Weapon, float turn = 118, float far = 2.7f) { if (!story || Gear.Has(set, place) || Piece.Lies(set, place)) return; var side = hero.Pos - foot; side.y = 0; side = side.sqrMagnitude > .01f ? side.normalized : Vector3.forward; Piece.Put(set, place, chest, foot + Quaternion.Euler(0, turn, 0) * side * far + Vector3.up * .1f, true); }
    void Take(Piece p, bool on)
    {
        if (p.place == Gear.Off)
        {
            int i = Offs.Of(p.set); var o = Offs.All[i]; Save.Now.offs |= 1 << i; if (on) Offs.Hold(i); hero.load = Offs.Full; Save.Write(); Sound.At("pickup", p.Top, .8f); Sound.At("clank", hero.Pos, .6f, 1.1f); FX.Glint(p.Top); Destroy(p.gameObject); Piece.All.Remove(p); lying = null; held = -1;
            hud.Found(Wardrobe.Of(p.set, p.place).icon, o.name, o.says); Say(!on ? $"{K("G", "D-pad left")}  Take it in the left hand" : Arms.Now.both ? "Your weapon needs both hands. Change it to use this." : $"{K("V", "Left stick click")}  {(i == Offs.Trowel ? "Shove" : "Shoot")}", 7); Stats.Journey("left hand " + o.key + (on ? " in hand" : ""), this); return;
        }
        if (p.place == Gear.Weapon)
        {
            int i = Arms.Of(p.set); var a = Arms.All[i]; Save.Now.arms |= 1 << i; if (on) Arms.Hold(i); Save.Write(); Sound.At("pickup", p.Top, .8f); Sound.At("clank", hero.Pos, .6f, a.pitch); FX.Glint(p.Top); Destroy(p.gameObject); Piece.All.Remove(p); lying = null; held = -1;
            hud.Found(Wardrobe.Of(p.set, p.place).icon, a.name, $"{a.says}\nFull speed from <color=#8FC9B6>{Traits.Names[a.trait]}</color> {a.need}." + (Traits.Fitted[a.trait] < a.need ? $" You have {Traits.Fitted[a.trait]}." : "")); if (!on) Say($"{K("X", "D-pad right")}  Change weapon", 7); Stats.Journey("weapon " + a.key + (on ? " in hand" : ""), this); return;
        }
        int set = p.set, place = p.place; Gear.Take_(set, place); if (on) { Save.Now.worn[place] = set; hero.Dress(); } Save.Write(); Sound.At("pickup", p.Top, .8f); Sound.At("clank", hero.Pos, .5f, on ? .8f : 1.2f); FX.Glint(p.Top); Destroy(p.gameObject); Piece.All.Remove(p); lying = null; held = -1;
        int own = Gear.Owned(set); string two = Gear.Says(set, 2), four = Gear.Says(set, 4); hud.Found(Wardrobe.Of(set, place).icon, Gear.Title(set, place), $"<color=#8FC9B6>{Gear.Trait(set)}</color>   {Gear.Names[set]} {own} of {Gear.Size(set)}\n{(on && Gear.Heavy ? "Too heavy now: costlier rolls, slower sprint." : own < 2 || Gear.Count(set) < 2 ? "Two worn: " + two : "Four worn: " + four)}");
        if (!on && !Save.Now.Has("first armor")) Say("Put it on at any punch clock.", 5); Save.Now.Add("first armor"); Stats.Journey($"armor {Gear.Keys[set]} {Gear.PlaceKeys[place]}{(on ? " on" : "")}", this);
    }
    Piece lying; float held = -1; bool fitting; Spot at; float fitT, aside_;
    Spot Of(string kind, string title = null) { foreach (var s in spots) if (s.kind == kind && (title == null || s.title == title)) return s; throw new System.Exception("No spot " + kind); }
    public void Say(string s, float t = 4, bool first = false) { toast = s; toastT = t; urgent = first; }

    void Small(Small p, string e)
    {
        if (bot) bot.Note(p.Called + " " + e); Stats.Journey(p.Called + " " + e, this); if (e == "felled") by = p.Called; if (e == "seen" && p is Courier && !Save.Now.Has("first courier")) { Save.Now.Add("first courier"); Say("Block its canister at the last moment and it flies back.", 6); } if (e == "seen" && p is Drummer && !Save.Now.Has("first drummer")) { Save.Now.Add("first drummer"); Say("Three taps, then the wave. Roll through it, and hit the drum from the side.", 7); } if (e == "seen" && p is Scuff && !Save.Now.Has("first scuff")) { Save.Now.Add("first scuff"); Say("Scuffs hunt in packs. One wide swing can catch several.", 6); } if (e == "tolls" && p is Bellringer && !Save.Now.Has("first toll")) { Save.Now.Add("first toll"); Say("It cannot see. Roll through the ring and it loses you.", 7); } if (e == "lost" && p is Bellringer && !Save.Now.Has("first lost")) { Save.Now.Add("first lost"); Say("It strikes where it heard you last. Running close by or hitting it gives you away.", 8); } if (e == "hook stuck" && p is Stevedore && !Save.Now.Has("first hook")) { Save.Now.Add("first hook"); Say("Its hook is stuck in the quay. Hit the hook, or run in and hit the crane.", 7); } if (e == "broken" && p is Stevedore) Say("The Stevedore's hook. The chain on the Cathedral Street gate needs one like it.", 8); if (e == "pulled" && !Save.Now.Has("first pull")) { Save.Now.Add("first pull"); Say("Pulled, not broken: more than twice the bolts, and sometimes a piece of its armor.", 6); } if (e == "broken" || e == "pulled") Pay(Loot.Worth(p, e == "pulled"), p.Bone("chest").position); /* Both come with the city, after the Mason: that fight is made for the wrench */ if (e == "pulled" && Save.Now.Has("Mason")) { if (p is Drummer) Leave(Gear.Drummer, p.Bone("chest").position, p.Pos, Gear.Weapon, 0, 1.3f); if (p is Courier) Leave(Gear.Courier, p.Bone("chest").position, p.Pos, Gear.Off, 0, 1.2f); } if (e == "broken" && p is Marshal) Leave(Gear.Marshal, p.Pos + Vector3.up * 1.2f, p.Pos); if (e == "pulled" && !(p is Scuff || p is Marshal || p is Bellringer)) Shed(p is Drummer ? Gear.Drummer : p is Courier ? Gear.Courier : Gear.Polisher, 1, p.Bone("chest").position, p.Pos); if (e == "broken" && !(p is Scuff || p is Marshal) && Save.Now.Has("first pull") && !Save.Now.Has("first scrap")) { Save.Now.Add("first scrap"); if (toastT <= 0) Say("Broken, not pulled: its armor is scrap now.", 5); }
    }

    /// Bolts for the hero. They count at once and are safe in the save, and the number on screen follows as they arrive.
    void Pay(int n, Vector3 from)
    {
        if (!story || n <= 0) return; Save.Now.bolts += n; coming += n; if (!Save.Now.Has("first bolts")) { Save.Now.Add("first bolts"); if (toastT <= 0) Say("Bolts. They buy levels at a punch clock.", 5); } Save.Write();
        Props.Bolts(from, n, hero.transform, v => { if (!this) return; coming -= v; streak = streakT > 0 ? streak + 1 : 0; streakT = .5f; Sound.At("bolt", hero.Pos + Vector3.up, .30f, .95f + .035f * Mathf.Min(streak, 16)); hud.Gain(v); });
    }

    /// Chooses whom the hero faces, from everything awake nearby. The Mason never shares.
    void Target()
    {
        if (!story || hero.Unbolting) return; bool up = mason.awake && !(mason.Gone && (hero.Pos.z < -13 || hero.Pos.z > 13)); Foe best = up ? mason : null, was = hero.foe;
        if (!up)
        {
            float b = 99; var f = rig.transform.forward; f.y = 0;
            foreach (var x in Foe.All) { var v = x.Pos - hero.Pos; if (x.Ending || Mathf.Abs(v.y) > 2.2f) continue; v.y = 0; float d = v.magnitude; if (d > 16) continue; d += Vector3.Angle(f, v) / 40 + (x.awake ? 0 : 6) - (x.Loose ? 3 : 0) - (x == was ? hero.locked ? x.Loose ? 9 : 5 : .6f : 0); if (d < b) { b = d; best = x; } }
            if (best == null) { best = mason; hero.locked = false; } else if (best != was && hero.locked && (!best.awake || Vector3.Distance(best.Pos, hero.Pos) > (best is Courier ? 17 : best is Drummer ? 12 : 9))) hero.locked = false;
        }
        hero.foe = rig.foe = best;
    }
    bool CanLock => !hero.foe.Ending && (!story || hero.foe != mason || mason.awake || Vector3.Distance(mason.Pos, hero.Pos) < 13) && Mathf.Abs(hero.foe.Pos.y - hero.Pos.y) < 2.2f;
    bool Threat { get { foreach (var p in robots) if (p.awake && !p.Ending && Vector3.Distance(p.Pos, hero.Pos) < (p is Stevedore || p is Bellringer ? 30 : p is Courier || p is Marshal ? 16 : p is Drummer ? 13 : 11)) return true; return mason.awake && !mason.Ending; } }

    void Use(Spot s)
    {
        switch (s.kind)
        {
            case "note": s.read = true; Save.Now.Add("read " + s.title); reading = reading == s ? null : s; Sound.At("paper", s.transform.position, .5f); break;
            case "radio": if (s.voice) { s.voice.mute = !s.voice.mute; Sound.At("clank", s.transform.position, .15f, 2); } break;
            case "bolt": s.done = true; s.thing.SetActive(false); Save.Now.Add(s.title); Sound.At("pickup", s.transform.position, .8f); FX.Glint(s.transform.position + Vector3.up * 1.1f); Pay(Loot.Find, s.transform.position + Vector3.up * 1.1f); Say($"A city bolt, worth {Loot.Find} small ones."); Stats.Journey("bolt", this); break;
            case "hatch": if (hero.Pull(s.transform, () => { Sound.At("pop", s.thing.transform.position + Vector3.up, 1); Sound.At("plate", s.thing.transform.position, 1); FX.Burst(s.thing.transform.position + Vector3.up * 1.5f); s.done = true; s.thing.AddComponent<Topple>().Fall(s.transform.forward); FX.Puff(s.transform.position + s.transform.forward * 1.5f, FX.Dust, 30, 2.4f); Save.Now.Add(s.title); Save.Write(); Stats.Journey("hatch", this); })) { } break;
            case "lift": case "call": lift.Use(s); break;
            case "latch":
                if (Vector3.Dot(hero.Pos - s.thing.GetComponent<Renderer>().bounds.center, s.transform.forward) > 0) { Sound.At("clank", s.transform.position + Vector3.up, .4f, .8f); Say("Bolted from the other side."); break; }
                s.done = true; Save.Now.Add(s.title); Save.Write(); Sound.At("ratchet", s.transform.position + Vector3.up, .6f); Say("The gate stays open now."); Stats.Journey("latch " + s.title, this); break;
            case "float": hero.Pull(s.transform, () => { var at = s.thing.GetComponent<Renderer>().bounds.center; Sound.At("pop", at, 1); FX.Burst(at); s.thing.SetActive(false); foreach (var q in spots) if (q.title == s.title) q.done = true; wagon.Roll(); Save.Now.Add(s.title); Save.Write(); Stats.Journey("float", this); Say("The brake is off. City Hall and the square are one walk now.", 7); }); break;
            case "stuck": Sound.At("knock_wood", s.transform.position, .5f, .8f); Say("It runs on clockwork, and its brake is bolted on the far side.", 4, true); break;
            case "clock": ClockIn(s); break;
        }
    }

    void ClockIn(Spot s)
    {
        Sound.At("punch", s.transform.position + Vector3.up * 1.4f, .9f); hero.Rest(); Save.Now.place = Mathf.Max(1, System.Array.IndexOf(Places, s.title)); Save.Now.seconds += time; time = 0; Canister.Clear(); /* what is broken stays broken until the hero falls; the rest goes back to its post */ foreach (var p in robots) if (!p.Ending && (p.awake || p.health < p.maxHealth)) p.Return(); Save.Write(); if (Save.Unsaved) Say("The game could not save. Is the disk full?", 8, true); Stats.Journey("clock", this); state = State.Clock; since = 0; pick = 0; System.Array.Copy(Save.Now.fitted, atOpen, Traits.Count); at = s; reading = null; if (bot) bot.Note("clocked in");
    }
    /// Buys a level, or gives back one bought since the card went into the clock.
    public void Fit(int i, int by)
    {
        var s = Save.Now; int cost = Traits.Cost(Traits.Total), back = Traits.Cost(Traits.Total - 1); if (by > 0 && (s.bolts < cost || s.fitted[i] >= Traits.Max) || by < 0 && s.fitted[i] <= atOpen[i]) { Sound.At("clank", hero.Pos, .25f, .8f); return; } s.fitted[i] += by; s.bolts += by > 0 ? -cost : back; Traits.Fitted = s.fitted; hero.Rest(); Save.Write(); Sound.At(by > 0 ? "buy" : "clank", hero.Pos, .7f, by > 0 ? 1 : 1.3f); if (by > 0) Stats.Journey("level " + Traits.Names[i], this);
    }

    void On(string e)
    {
        if (e == "awake" && story) { Stats.Again(this); Save.Now.seconds += time; time = 0; }
        if (bot) bot.Note(e); Stats.Note(e);
        if (e == "awake") { Sound.Mood("fight"); hero.locked = true; }
        if (e == "loose") Sound.Duck(true); if (e == "recovered" || e == "unbolt") Sound.Duck(false); if (e == "phase2") Sound.Mood("fury");
        if (e == "final") Sound.Mood("quiet");
        if (e == "dead") { if (story) { first = !Save.Now.Has("Mason"); if (first) { Save.Now.Add("Mason"); Pay(Loot.Mason, mason.Bone("chest").position); Shed(Gear.Mason, 2, mason.Pos + Vector3.up * 1.2f, mason.Pos); Leave(Gear.Mason, mason.Pos + Vector3.up * 1.2f, mason.Pos); Leave(Gear.Mason, mason.Pos + Vector3.up * 1.2f, mason.Pos, Gear.Off, -118); } Stats.Journey("mason", this); Save.Now.seconds += time; Save.Write(); } state = State.Won; since = 0; Stats.End("won"); Sound.At("release", hero.Pos, .8f); Sound.At("gate", gate.position, .9f); }
    }

    void Update()
    {
        float dt = Mathf.Min(Time.deltaTime, .05f); if (state != State.Clock) toastT -= dt; var pad = bot ? bot.Think(dt) : Pad.Read(dt); usingPad = pad.usingPad; Hud.JoltKey = usingPad ? "LT" : "C"; Hud.ArmKey = usingPad ? "D-pad right" : "X"; Hud.Armed = story && Arms.Count > 1; Hud.OffHand = story && Offs.Any; Hud.OffKey = usingPad ? "D-pad left" : "G"; since += bot ? dt : Time.unscaledDeltaTime;
        if (menu.Shown) { menu.Tick(pad, bot ? 1f / 60 : Time.unscaledDeltaTime); if (!menu.Shown) return; /* the press that closed the menu belongs to the menu: no swing, no roll, and Escape doesn't open it again */ } if (state == State.Paused) return; if (menu.Shown || state == State.Title) { pad = new Pad { usingPad = pad.usingPad }; }
        if (pad.pause && reading && state == State.Play) { Sound.At("paper", reading.transform.position, .4f, 1.15f); reading = null; return; } // Escape puts the note away first
        if (pad.pause && state != State.Lost && state != State.Clock && !(state == State.Play && hero.Dead)) { Pause(true); return; }
        if (state == State.Title)
        {
            hud.Veil(Mathf.Clamp01(1 - since / 1.8f)); hud.Card("", "", 0);
        }
        else if (state == State.Play)
        {
            if (story ? !hero.Dead : !mason.Gone && mason.awake && !hero.Dead) time += dt; hud.Veil(Mathf.Clamp01(1 - since * 1.4f) * (tries > 1 ? 1 : .55f)); hud.Card("", "", 0);
            if (hero.Dead) { state = State.Lost; since = 0; Stats.End("lost"); if (story) { Save.Now.falls++; int fell = Save.Now.bolts; Save.Now.Drop(hero.Pos); coming = 0; if (fell > 0) { Sound.At("bolts", hero.Pos, .7f); Props.Bolts(hero.Pos + Vector3.up * .8f, fell, null, null); } Stats.Journey("fell to " + (mason.awake ? "mason" : by), this); Save.Now.seconds += time; Save.Write(); } Sound.Mood("quiet"); Sound.At("lost", hero.Pos, .7f); if (bot) bot.Note("lost"); }
        }
        else if (state == State.Lost) { reading = null; pad.move = Vector2.zero; float a = Mathf.Clamp01((since - 1.6f) / 1.2f); hud.Veil(a * .8f); hud.Card("You fell", $"{(story && Save.Now.pile > 0 ? $"{Save.Now.pile} bolts lie where you fell. Fall again on the way, and only half of them are left.\n\n" : "")}{(story && !mason.awake ? LabTip : Tips[(tries - 1) % Tips.Length])}\n\n{K("Space", "A")}  Try again", a); if (since > 1.8f && (pad.any || pad.roll)) { Again(true); return; } }
        else if (state == State.Clock)
        {
            if (menu.Shown) { hud.Clock(-1, null, null, 0, 0, "", ""); hud.Veil(0); } else {
            hud.Veil(Mathf.Min(.55f, since * 3)); if (pad.up) pick = (pick + Traits.Count - 1) % Traits.Count; if (pad.down) pick = (pick + 1) % Traits.Count; if (pad.up || pad.down) Sound.At("step", hero.Pos, .25f, 1.6f); if (pad.more) Fit(pick, 1); if (pad.less) Fit(pick, -1);
            hud.Clock(pick, Save.Now.fitted, atOpen, Save.Now.bolts, Traits.Cost(Traits.Total), Traits.Says(pick, Save.Now.fitted[pick]), $"{K("W S", "D-pad")}  Choose        {K("D", "D-pad")}  Buy        {K("A", "D-pad")}  Take back        {K("Tab", "RB")}  Armor        {K("E", "A")}  Done"); if (pad.swap && since > .3f) { Fitting(true); return; } if (since > .3f && (pad.use || pad.back || pad.roll)) { state = State.Play; since = 5; Pad.Eat(); hud.Clock(-1, null, null, 0, 0, "", ""); hud.Veil(0); } } pad = new Pad();
        }
        else if (state == State.Won)
        {
            float stay = story ? 9 : 16, a = Mathf.Clamp01((since - 1.5f) / 1.5f) * Mathf.Clamp01((stay - since) / 2); hud.Veil(a * .74f);
            hud.Card("The floor is quiet", (story ? "The gate to the city is open.\n" + (first ? $"{Loot.Mason} bolts were in its chest.\n\n" : "\n") : "") + $"Time  {(int)time / 60}:{(int)time % 60:00}        Tries  {tries}        Perfect blocks  {hero.parries}        Hits taken  {hero.hitsTaken}" + (story ? "" : $"\n\n{K("T", "Y")}  Fight again"), a); if (story && since > stay && (!bot || Bot.Checks)) { state = State.Play; since = 5; } var k = Keyboard.current; if (!bot && !story && since > 2 && (k != null && k.tKey.wasPressedThisFrame || Gamepad.current != null && Gamepad.current.buttonNorth.wasPressedThisFrame)) { Again(false); return; }
        }
        world.gateOpen = mason.Gone; if (mason.Gone) gate.position = Vector3.Lerp(gate.position, gateShut + Vector3.up * 6.1f, dt * .7f);
        Target(); if (story && state == State.Play) { Around(pad, dt); Tell(dt); } streakT -= dt; hud.Bolts(story && (state == State.Play || state == State.Won), Save.Now.bolts - coming, dt);
        if (pad.lockOn) hero.locked = !hero.locked && CanLock; hero.pad = state == State.Lost || state == State.Clock ? new Pad() : pad; hero.Tick(dt); bool still = state == State.Clock; /* nobody moves while the card is in the clock */ if (!still && (!story || hero.Pos.z > -38)) mason.Tick(dt); if (story && !still) foreach (var p in robots) if (p.isActiveAndEnabled) p.Tick(dt); if (state == State.Title) Scenery(dt); else { Return(); if (still) pad.zoom = 0; /* up and down choose there */ if (fitting) Turnaround(dt); else rig.Tick(pad, dt); world.Tick(hero.Pos, dt); } if (story) { World.Ground(hero, robots); hero.Wet = world.now.name == "Hall" && hero.Pos.y < -.12f; hud.Small(rig.cam, robots, state == State.Play); } else { hero.Wet = hero.Pos.y < -.12f; }
        entrance.position = Vector3.MoveTowards(entrance.position, doorShut + Vector3.up * (door ? 6.1f : 0), dt * (door ? 2.4f : 9)); hud.Note(reading ? reading.title : "", reading ? reading.text : "", dt); if (state == State.Play) { Stats.Tick(pad, dt, Time.unscaledDeltaTime); if (story) Stats.Room(world.now.name, Time.unscaledDeltaTime, this); }
        hud.Tick(hero, mason, mason.awake && !mason.Gone, state == State.Play, Line(dt), dt, toastT > 0 && Threat && !mason.awake);
    }

    /// What lies around the hero: things to use, the door to the hall, notes left open.
    void Around(Pad pad, float dt)
    {
        near = null; busy = false; if (Threat) foreach (var s in spots) if (s.kind == "clock" && s.isActiveAndEnabled && Vector3.Distance(s.transform.position, hero.Pos) < 1.4f) busy = true; float b = 99; var look = rig.transform.forward; look.y = 0; if (!hero.Busy && !hero.Dead) foreach (var s in spots) if (s.kind != "wake" && s.isActiveAndEnabled && s.Near(hero.Pos, look, out float d) && (d -= s.kind == "clock" ? .5f : 0) < b && (s.kind != "clock" && s.kind != "hatch" && s.kind != "float" || !Threat)) { b = d; near = s; }
        if (reading && Vector3.Distance(reading.transform.position, hero.Pos) > 3.2f) reading = null; lying = null; float c = 99; if (!hero.Busy && !hero.Dead) foreach (var x in Piece.All) if (x && x.Near(hero.Pos, out float e) && e < c) { c = e; lying = x; } if (lying && near && near.kind != "clock" && Vector3.Distance(near.transform.position, hero.Pos) < c) lying = null; if (!lying) held = -1;
        // A tap takes a piece along, holding the button puts it on right away, as long as nobody is fighting
        if (lying && !hero.CanUnbolt) { near = null; if (pad.use) held = 0; else if (held >= 0) { if (pad.useHeld) { held += dt; if (held > .5f && !Threat) { Take(lying, true); return; } } else { Take(lying, false); return; } } }
        if (pad.arm && hero.Swap()) { Save.Write(); Stats.Journey("holds " + Arms.Now.key, this); } if (pad.armOff && Offs.Any) { if (Arms.Now.both) Say("Your weapon needs both hands.", 3); else if (hero.SwapOff()) { Save.Write(); Stats.Journey("left hand " + (Offs.Held == 0 ? "free" : Offs.Now.key), this); } } if (pad.use && near && !hero.CanUnbolt) Use(near);
        if (lost && lost.Reached(hero.Pos) && !hero.Dead) { int n = Save.Now.pile; Save.Now.pile = 0; var at = lost.transform.position + Vector3.up * .3f; lost = Pile.Put(lost, at, 0); Sound.At("bolts", at, .8f); Say($"{n} bolts, back where they belong.", 4); Stats.Journey("took back " + n, this); Pay(n, at); }
        // Whoever passes the canteen with enough bolts for a level hears about the clock once
        if (!told && world.now.name == "Canteen" && Save.Now.bolts >= Traits.Cost(Traits.Total) && Save.Now.place == 0) { told = true; Say("Clock in here to buy a level with your bolts.", 7); }
        bool open = mason.Gone || !mason.awake && hero.Pos.z > -17.5f && hero.Pos.y > -2; if (open != door) { door = open; Sound.At("gate", doorShut + Vector3.up, .6f, door ? 1.3f : 1.8f); if (!door) rig.Shake(.2f); }
        if (!mason.awake || mason.Gone && world.now.name != "Hall") Sound.Mood(world.now.name == "Canteen" || world.Outside ? "quiet" : world.now.name == "Hall" ? "dread" : "lab");
    }

    /// Only about robots the player has met.
    static string LabTip { get { for (int i = 0; i < LabTips.Length; i++) { var s = LabTips[(Save.Now.falls + i) % LabTips.Length]; if (s.ToLower().Contains("drummer") && !Save.Now.Has("first drummer") || s.ToLower().Contains("courier") && !Save.Now.Has("first courier") || s.ToLower().Contains("scuff") && !Save.Now.Has("first scuff")) continue; return s; } return LabTips[LabTips.Length - 1]; } }
    static readonly string[] LabTips = { "A drummer's barrel is hard in front. Hit the skins at its sides.", "Roll through a drummer's wave, or block it at the last moment.", "While a drummer plays, two others attack at once. Take it out first.", "Couriers can't aim while you hit them. Get close.", "A courier runs empty after four shots.", "Pull a courier's bolt up in the city and its launching tube is yours.", "Back up when scuffs close in, then sweep them from the front.", "Block a leaping scuff at the last moment and it falls apart.", "The polishers take turns. Watch the one that raises its disc.", "Hit a polisher until it buckles, then pull its bolt.", "When a polisher spins up, step aside. You can't block that one.", "A polisher that hasn't seen you takes the first hit badly.", "A courier hits whoever stands in its way. Keep another robot between you and it.", "Pulling a robot's bolt pays two and a half times as much as breaking it." };
    static readonly string[] Tips =
    {
        "The Mason goes back to its paving.", "A swing right after a well-timed roll hits harder.", "Its hammer wedges in the stone stacks. So does the Mason.", "It rushes anyone who stops to drink.", "Sometimes it holds a swing back. Roll when the hammer moves."
    };

    bool told, busy;
    // ---- menus
    Menu.Page TitlePage()
    {
        var l = new System.Collections.Generic.List<Menu.Row>(); var n = Save.Now; bool has = Save.Exists; int levels = 0; foreach (int f in n.fitted) levels += f;
        if (has) l.Add(new Menu.Row { label = "Continue", hint = $"{PlaceName(n.place)}, {(int)n.seconds / 60} min played, level {levels + 1}, {n.bolts} bolts", act = () => { Enter(Mode.Story); Stats.Journey("continue", this); Go(); } });
        l.Add(new Menu.Row { label = has ? "New game" : "Begin", hint = has ? "From the start, without your levels" : "Under City Hall, 2069", act = () => { if (!has) { menu.Open(WhoPage()); return; } menu.Open(new Menu.Page { title = "New game", text = "This starts the story over. Your levels, your bolts and your place in the city are gone.", rows = new[] { new Menu.Row { label = "Keep my game", act = menu.Back }, new Menu.Row { label = "Start over", act = () => menu.Open(WhoPage()) } } }); } });
        l.Add(new Menu.Row { label = "Straight to the Mason", hint = "The fight on its own, without levels", act = () => { Enter(Mode.Fight); Go(); } }); l.Add(new Menu.Row { label = "Settings", hint = "Sound, picture, camera and controls", act = () => menu.Open(Settings()) }); l.Add(new Menu.Row { label = "Credits", act = () => menu.Open(Credits()) }); l.Add(new Menu.Row { label = "Quit", hint = "Back to the desktop", act = Application.Quit });
        return new Menu.Page { title = "Boltwatch", rows = l.ToArray(), veil = .12f };
    }
    /// The choice before a new game, with the hero standing at home beside it.
    const string Who = "Who goes up?"; bool woman; Light mirror;
    Menu.Page WhoPage()
    {
        void See(bool w) { woman = w; Gear.Worn = Gear.Start(); Arms.Held = Offs.Held = 0; hero.Be(w); } Menu.Row One(string n, bool w) => new Menu.Row { label = n, hint = "Only the look and the voice differ. You can change it any time in the settings.", on = () => See(w), act = () => { See(w); Fresh(); } };
        See(true); return new Menu.Page { title = Who, rows = new[] { One("Woman", true), One("Man", false), new Menu.Row { label = "Back", act = () => { Gear.Worn = Save.Now.worn; Arms.Held = Arms.Has(Save.Now.arm) ? Save.Now.arm : 0; Offs.Held = Offs.Has(Save.Now.off) ? Save.Now.off : 0; hero.Dress(); menu.Back(); } } }, veil = .06f };
    }
    void Mirror(float dt)
    {
        var at = Of("wake").transform; var f = at.forward; if (!mirror) { mirror = new GameObject("mirror light").AddComponent<Light>(); mirror.type = LightType.Point; mirror.color = new Color(1, .86f, .68f); mirror.intensity = 2.6f; mirror.range = 6; }
        mirror.enabled = true; hero.Place(at.position + Vector3.up * .03f, at.eulerAngles.y - 14); var eye = at.position + f * 3.1f + Vector3.up * 1.25f; mirror.transform.position = at.position + f * 2 + at.right * 1.1f + Vector3.up * 2.1f; rig.Portrait(eye, Quaternion.LookRotation(-f) * Quaternion.Euler(3, -15, 0)); world.Tick(hero.Pos, dt);
    }

    /// Changing armor at a punch clock: the list on the left, the hero turning on the right, back first.
    void Fitting(bool on)
    {
        fitting = on; if (on) { fitT = 0; aside_ = View(); hud.Clock(-1, null, null, 0, 0, "", ""); hud.Veil(0); menu.Show(ArmorPage(), () => Fitting(false)); Mouse(true); return; }
        menu.Hide(); Mouse(false); if (mirror) mirror.enabled = false; Pad.Eat(); since = .31f; float y = at.transform.eulerAngles.y; hero.Place(at.transform.position + Vector3.up * .03f, y); rig.yaw = y + 30; rig.Snap(); Save.Write();
    }
    /// From behind the hero, or from as little to the side as it takes to see the legs past a table.
    float View()
    {
        float best = 0, far = 0; foreach (float a in new[] { 0f, 20, -20, 40, -40, 60, -60, 80, -80 }) { var back = Quaternion.Euler(0, a, 0) * -at.transform.forward; float d = 3.3f; foreach (float h in new[] { .45f, .8f, 1.2f }) if (Physics.SphereCast(at.transform.position + Vector3.up * h, .2f, back, out var hit, 3.3f, 1 << 6)) d = Mathf.Min(d, hit.distance); if (d > far + .15f) { far = d; best = a; } if (d > 3.1f) break; } return best;
    }
    void Turnaround(float dt)
    {
        fitT += dt; var f = Quaternion.Euler(0, aside_, 0) * at.transform.forward; var p = at.transform.position; if (!mirror) { mirror = new GameObject("mirror light").AddComponent<Light>(); mirror.type = LightType.Point; mirror.color = new Color(1, .86f, .68f); } mirror.enabled = true; mirror.intensity = 2.2f; mirror.range = 6;
        hero.Place(p + Vector3.up * .03f, at.transform.eulerAngles.y + aside_ + Mathf.Max(0, fitT - 2) * 26); var from = p + Vector3.up * 1.2f; float d = Physics.SphereCast(from, .22f, -f, out var hit, 3.3f, 1 << 6) ? Mathf.Max(1.6f, hit.distance) : 3.3f; var eye = from - f * d; mirror.transform.position = p - f * Mathf.Min(2, d * .7f) + Vector3.Cross(Vector3.up, f) * .9f + Vector3.up * 2.2f; rig.Portrait(eye, Quaternion.LookRotation(f) * Quaternion.Euler(3, -20.5f, 0)); rig.cam.fieldOfView = Mathf.Lerp(62, 40, Mathf.InverseLerp(1.6f, 3.1f, d));
    }
    Menu.Page ArmorPage()
    {
        var page = new Menu.Page { title = "Armor", veil = 0, wide = 1120 }; var worn = Save.Now.worn; string G(string s) => $"<color=#8FC9B6>{s}</color>"; string Dim(string s, bool on) => on ? s : $"<color=#70756F>{s}</color>";
        // Always the same five lines, so the rows below stay where they are
        void Tell(int i)
        {
            int w = Gear.Weight, c = Gear.Carry, cut = Mathf.RoundToInt((1 - Gear.Take) * 1000); string line = $"Weight {w} of {c}: " + (Gear.Heavy ? "heavy. Costlier rolls, slower sprint." : "light enough to move as usual.") + "\n" + (cut > 0 ? $"Blows do {cut / 10f:0.#}% less to you." : "Blows do their full damage.") + "\n";
            int set = i < Gear.Places ? worn[i] : Main(); if (set == Gear.None) line += Dim("Nothing worn here.", false) + "\n\n"; else if (set == Gear.Breaker) line += G("Breaker") + $"   {Gear.Count(set)} of 3 worn\nPipe and scrap from the lab. Light, and nothing more.\n"; else line += G($"{Gear.Names[set]}, {Gear.Trait(set)}") + $"   {Gear.Count(set)} of 4 worn\n" + Dim("Two:  " + Gear.Says(set, 2), Gear.Two(set)) + "\n" + Dim("Four:  " + Gear.Says(set, 4), Gear.Four(set)); page.text = line;
            if (i < Gear.Places) { int have = 0; for (int s = 0; s < Gear.Sets; s++) if (Gear.Exists(s, i) && Gear.Has(s, i)) have++; page.rows[i].hint = have == 0 ? "You have nothing for this yet. Pull a robot's bolt." : set == Gear.None ? "" : Gear.Title(set, i); }
        }
        int Main() { int best = Gear.None, n = 0; for (int s = 0; s < Gear.Sets; s++) if (Gear.Count(s) > n) { n = Gear.Count(s); best = s; } return best; }
        void Done(int i) { hero.Dress(); hero.Rest(); Sound.At("clank", hero.Pos, .35f, .9f); Tell(i); }
        void Next(int i, int d) { int s = worn[i]; do { s += d; if (s >= Gear.Sets) s = Gear.None; if (s < Gear.None) s = Gear.Sets - 1; } while (s != Gear.None && !(Gear.Exists(s, i) && Gear.Has(s, i))); worn[i] = s; Done(i); }
        // Everything the hero has of one robot, all at once
        void Whole(int d) { int s = Main(); if (s == Gear.None) s = d > 0 ? -1 : Gear.Sets; for (int k = 0; k < Gear.Sets; k++) { s = (s + d + Gear.Sets) % Gear.Sets; if (Gear.Owned(s) > 0) break; } for (int i = 0; i < Gear.Places; i++) if (Gear.Exists(s, i) && Gear.Has(s, i)) worn[i] = s; else if (s == Gear.Breaker && i == 0) worn[i] = Gear.None; Done(Gear.Places); }
        var rows = new System.Collections.Generic.List<Menu.Row>(); for (int k = 0; k < Gear.Places; k++) { int i = k; rows.Add(new Menu.Row { label = Gear.PlaceNames[i], value = () => worn[i] == Gear.None ? "Nothing" : Gear.Names[worn[i]], step = d => Next(i, d), on = () => Tell(i) }); }
        rows.Add(new Menu.Row { label = "Whole set", hint = "Puts on everything you have of one robot", value = () => { int m = Main(); return m == Gear.None ? "Nothing" : Gear.Count(m) == Gear.Size(m) ? Gear.Names[m] : "Mixed"; }, step = Whole, on = () => Tell(Gear.Places) }); rows.Add(new Menu.Row { label = "Back to the clock", act = menu.Back, on = () => Tell(Gear.Places) }); page.rows = rows.ToArray(); Tell(0); return page;
    }

    void Fresh() { Save.Keep(); Save.Fresh(); Save.Now.woman = woman; Save.Write(); Enter(Mode.Story); opening = 0; Stats.Journey("start", this); Go(); }
    void Go() { menu.Hide(); Mouse(false); state = State.Play; since = 0; Pad.Eat(); }
    Menu.Page PausePage()
    {
        bool fight = mason.awake && !mason.Ending; var l = new System.Collections.Generic.List<Menu.Row> { new Menu.Row { label = "Continue", act = () => Pause(false) }, new Menu.Row { label = "Settings", hint = "Sound, picture, camera and controls", act = () => menu.Open(Settings()) }, new Menu.Row { label = "Controls", act = () => menu.Open(Keys()) } };
        l.Add(new Menu.Row { label = !story ? "Start again" : Save.Now.place == 0 ? "Back to the start" : "Back to the last clock", hint = story ? "You keep what you have found. The robots go back to work." : "The fight from the beginning", act = () => { Pause(false); Again(fight); } });
        l.Add(new Menu.Row { label = "Title screen", hint = story ? "You go on from the last clock next time" : "", act = () => { Pause(false); ToTitle(); } }); l.Add(new Menu.Row { label = "Quit", hint = story ? "You go on from the last clock next time" : "Back to the desktop", act = Application.Quit }); return new Menu.Page { title = "Paused", rows = l.ToArray(), veil = .45f };
    }
    static Menu.Row Slide(string label, string hint, System.Func<float> get, System.Action<float> set, float lo, float hi, float step, System.Func<float, string> says) => new Menu.Row { label = label, hint = hint, value = () => says(get()), bar = () => Mathf.InverseLerp(lo, hi, get()), step = d => set(Mathf.Round(get() / step + d) * step), set = k => set(Mathf.Round(Mathf.Lerp(lo, hi, k) / step) * step) };
    static Menu.Row Turn(string label, string hint, System.Func<bool> get, System.Action<bool> set) => new Menu.Row { label = label, hint = hint, value = () => get() ? "On" : "Off", step = d => set(!get()) };
    Menu.Page Settings() => new Menu.Page { title = "Settings", rows = new[] { new Menu.Row { label = "Sound", act = () => menu.Open(SoundPage()) }, new Menu.Row { label = "Picture", act = () => menu.Open(PicturePage()) }, new Menu.Row { label = "Camera and controls", act = () => menu.Open(CameraPage()) }, new Menu.Row { label = "Show the controls", act = () => menu.Open(Keys()) }, new Menu.Row { label = "Hero", hint = "Only the look and the voice differ", value = () => Save.Now.woman ? "Woman" : "Man", step = d => { Save.Now.woman = !Save.Now.woman; hero.Be(Save.Now.woman); if (Save.Exists) Save.Write(); } }, new Menu.Row { label = "Back", act = menu.Back } } };
    Menu.Page SoundPage() => new Menu.Page { title = "Sound", rows = new[] { Slide("Volume", "", () => Options.Master, v => Options.Master = v, 0, 1, .05f, Options.Percent), Slide("Music", "", () => Options.Music, v => Options.Music = v, 0, 1, .05f, Options.Percent), Slide("Effects", "", () => Options.Effects, v => Options.Effects = v, 0, 1, .05f, Options.Percent), new Menu.Row { label = "Put back as it was", hint = "The sound settings the game comes with", act = () => Options.Defaults("volume", "music", "effects") }, new Menu.Row { label = "Back", act = menu.Back } } };
    Menu.Page PicturePage()
    {
        var sizes = Options.Sizes(); int window = Options.Window, size = Mathf.Max(0, sizes.FindIndex(s => s.x == Screen.width && s.y == Screen.height)); int was = window, had = size;
        return new Menu.Page { title = "Picture", veil = .18f, rows = new[] {
            new Menu.Row { label = "Window", hint = "Takes effect with \"Use this size\"", value = () => Options.Windows[window], step = d => window = (window + d + 3) % 3 }, new Menu.Row { label = "Size", hint = "Takes effect with \"Use this size\"", value = () => $"{sizes[size].x} x {sizes[size].y}", step = d => size = (size + d + sizes.Count) % sizes.Count }, new Menu.Row { label = "Use this size", act = () => Options.Show(window, sizes[size]) },
            Turn("VSync", "No torn picture, and never more frames than the screen can show", () => Options.VSync, v => Options.VSync = v), new Menu.Row { label = "Frame limit", hint = "Only without VSync", value = () => Options.Limit == 0 ? "None" : Options.Limit + "", step = d => { int i = System.Array.IndexOf(Options.Limits, Options.Limit); Options.Limit = Options.Limits[(i + d + Options.Limits.Length) % Options.Limits.Length]; } },
            Slide("Brightness", "The city is meant to be dark. Raise this if you can't see the floor.", () => Options.Brightness, v => Options.Brightness = v, 0, 1, .05f, Options.Percent), Turn("Lightning", "Soft flashes in the clouds outside", () => Options.Flashes, v => Options.Flashes = v), new Menu.Row { label = "Put back as it was", hint = "VSync, frame limit, brightness and lightning", act = () => Options.Defaults("vsync", "limit", "brightness", "flashes") }, new Menu.Row { label = "Back", act = menu.Back } } };
    }
    Menu.Page CameraPage() => new Menu.Page { title = "Camera and controls", rows = new[] { Slide("Field of view", "", () => Options.Fov, v => Options.Fov = v, 48, 80, 1, v => Mathf.RoundToInt(v) + ""), Slide("Camera distance", "In the game: mouse wheel, or up and down on the D-pad", () => Options.Zoom, v => Options.Zoom = v, Options.Nearest, Options.Farthest, .05f, Options.Percent), Slide("Mouse speed", "", () => Options.MouseSpeed, v => Options.MouseSpeed = v, .2f, 3, .1f, Options.Times), Slide("Stick speed", "", () => Options.StickSpeed, v => Options.StickSpeed = v, .4f, 2, .1f, Options.Times), Turn("Invert up and down", "Push up to look down", () => Options.InvertY, v => Options.InvertY = v), Slide("Camera shake", "", () => Options.Shake, v => Options.Shake = v, 0, 1, .1f, Options.Percent), Turn("Button hints", "Reminders such as \"Lock on\" and \"Drink a tonic\"", () => Options.Hints, v => Options.Hints = v), new Menu.Row { label = "Put back as it was", act = () => Options.Defaults("fov", "zoom", "mouse", "stick", "invert", "shake", "hints") }, new Menu.Row { label = "Back", act = menu.Back } } };
    Menu.Page Keys() => new Menu.Page { title = "Controls", text = Controls(), rows = new[] { new Menu.Row { label = "Back", act = menu.Back } } };
    Menu.Page Credits() => new Menu.Page { title = "Credits", text = "<color=#8FC9B6>A game by</color>  Miguel\n\n<color=#8FC9B6>Code, models, animation, writing and sound made with</color>\nClaude by Anthropic\n\n<color=#8FC9B6>Some of the hero's movement</color>\nHuman Melee Animations and Human Basic Motions\nby Kevin Iglesias\n\n<color=#8FC9B6>Lettering</color>  Jersey 15 by The Soft Type Project Authors\n<color=#8FC9B6>Code review, first drawings of heroes and armor</color>  Codex by OpenAI\n<color=#8FC9B6>Engine</color>  Unity", rows = new[] { new Menu.Row { label = "Back", act = menu.Back } } };
    void Mouse(bool free) { if (bot) { Cursor.lockState = CursorLockMode.None; return; } Cursor.lockState = free ? CursorLockMode.None : CursorLockMode.Locked; Cursor.visible = free; }

    /// Behind the title: the city, as the hero has never seen it.
    System.Collections.Generic.List<Renderer> aside;
    void Scenery(float dt)
    {
        if (menu.Title == Who) { Mirror(dt); return; } if (mirror) mirror.enabled = false;
        int i = System.Array.IndexOf(viewNames, "sq_title"); if (i < 0) i = 0; if (!lab.activeSelf) lab.SetActive(true);
        // Nobody sweeps right in front of the lens
        if (aside == null) { aside = new System.Collections.Generic.List<Renderer>(); foreach (var p in robots) if (Vector3.Distance(p.Pos, viewFrom[i]) < 9) foreach (var r in p.GetComponentsInChildren<Renderer>(true)) if (r.enabled) { r.enabled = false; aside.Add(r); } }
        rig.Drift(viewFrom[i], viewTo[i], since); world.Tick(viewFrom[i] - Vector3.up, dt);
    }
    void Return() { if (mirror) mirror.enabled = false; if (aside == null) return; foreach (var r in aside) if (r) r.enabled = true; aside = null; }

    // ---- the first minute: three lines while the player already walks
    float opening = -1; static readonly string[] Opening = { "Boltwatch, 2069. The lab under City Hall.", "Twenty-four years of borrowed light, old books and stories about the sky.", "Tonight someone goes up to look for it." };
    void Tell(float dt)
    {
        if (opening < 0) return; opening += dt; float t = opening - 1.2f; const float each = 5.2f; int i = Mathf.FloorToInt(t / each); if (i >= Opening.Length || reading) { opening = -1; hud.Caption("", 0); return; } if (t < 0) return; float u = t - i * each; hud.Caption(Opening[i], Mathf.Clamp01(u / .8f) * Mathf.Clamp01((each - .3f - u) / .8f));
    }

    string Line(float dt)
    {
        if (state == State.Won && since > 16) return $"{K("T", "Y")}  Fight again        {K("Esc", "Start")}  Menu";
        if (state != State.Play) return ""; if (urgent && toastT > 0) return toast; if (lying && !hero.CanUnbolt && !hero.Busy) return $"{K("E", "A")}  Take the {Gear.Title(lying.set, lying.place)}" + (Threat ? "" : $"        Hold {K("E", "A")}  {(lying.place >= Gear.Weapon ? "Take it in hand" : "Put it on")}"); if (near && !hero.CanUnbolt && !hero.Busy) { string u = K("E", "A"); if (near.kind == "note") return reading == near ? $"{u}  Put it back" : $"{u}  Read"; return near.kind == "hatch" || near.kind == "float" ? $"{u}  Put the wrench on the bolt" : near.kind == "stuck" ? $"{u}  Push the float" : near.kind == "bolt" ? $"{u}  Take the city bolt" : near.kind == "latch" ? $"{u}  Draw the bolt" : near.kind == "lift" ? $"{u}  Ride the lift {(lift.Up ? "down" : "up")}" : near.kind == "call" ? $"{u}  Call the lift" : near.kind == "clock" ? $"{u}  Clock in" : $"{u}  Radio"; } if (hero.CanUnbolt) return $"{K("E", "A")}  Put the wrench on the bolt"; if (hero.foe.Loose) return "It has buckled. Get in front of it."; if (toastT > 0) return toast; if (busy) return "Not while a robot is after you";
        if (!Options.Hints) return ""; if (hero.health < 50 && hero.flasks == 3 && !hero.Drinking && !hero.Dead) return $"{K("R", "X")}  Drink a tonic";
        if (hero.foe.awake && !hero.locked && !hero.foe.Ending && (lockHint -= dt) > 0) return $"{K("Q", "Right stick")}  Lock on"; return "";
    }
    string K(string key, string pad) => $"<color=#8FC9B6>{(usingPad ? pad : key)}</color>";
    string Controls()
    {
        string R(string key, string pad, string what) => $"{K(key, pad)}  {what}\n"; return R("WASD", "Left stick", "Move") + R("Shift", "Hold B", "Sprint") + R("Space", "B", "Roll") + R("Left mouse", "RB", "Light swing") + R("F", "RT", "Heavy swing, hold to charge") + R("Right mouse", "LB", "Block, just before a hit: perfect block") + R("Q", "Right stick click", "Lock on") + R("R", "X", "Drink a tonic") + R("E", "A", "Use things, pull a bolt, read. Hold: put armor on") + R("Mouse wheel", "D-pad", "Camera closer or further away") + R("C", "Left trigger", "The jolt, once Intellect has a level")
            + (Arms.Count > 1 ? R("X", "D-pad right", "Change weapon") : "") + (Offs.Any ? R("G", "D-pad left", "Change what the left hand holds") + R("V", "Left stick click", "Use it: shove or shoot. Or block and swing heavily") : "") + "\nRoll or block at the last moment, then swing: the counter." + (Arms.Count > 1 ? "" : "\nA perfect block sends a courier's canister back.");
    }

    State before; public void Pause(bool on) { if (on) { before = state; Stats.Paused(); reading = null; } state = on ? State.Paused : before; Time.timeScale = on ? 0 : 1; AudioListener.pause = on; if (on) { menu.Show(PausePage(), () => Pause(false)); hud.Hide(true); } else { menu.Hide(); hud.Hide(false); Options.Write(); Pad.Eat(); } Mouse(on); }
    void OnApplicationQuit() => Stats.End("quit");
    public void Again(bool lost) { again = true; Stats.End("restarted"); Pad.Eat(); tries = lost ? tries + 1 : 1; Time.timeScale = 1; AudioListener.pause = false; SceneManager.LoadScene(0); }
    /// Back to the title, where the other way to play can be chosen.
    public void ToTitle() { Again(false); again = false; mode = Mode.Story; seenTitle = true; }
    void OnApplicationFocus(bool f) { if (bot) return; if (f) Mouse(menu.Shown); else if (state == State.Play && !Application.isEditor) Pause(true); }
}
