using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

/// Runs the game: title, play, pause, the punch clock, loss and win. Story walks from the lab up to the hall; Fight is the Mason alone.
public class Game : MonoBehaviour
{
    public Hero hero; public Mason mason; public Rig rig; public Hud hud; public Sound sound; public Transform gate, speaker; public World world; public GameObject lab, square; public int squareFrom; public Spot[] spots; public Polisher[] polishers; public Transform entrance; public Vector3[] route = { }, viewFrom = { }, viewTo = { }; public string[] viewNames = { }; public Spot Near => near;
    public enum State { Title, Play, Paused, Clock, Lost, Won } public enum Mode { Story, Fight } public static Mode mode; [HideInInspector] public State state; [HideInInspector] public float time; public static int tries = 1; static bool seenTitle;
    public Bot bot; float since, lockHint = 6; bool usingPad; Vector3 gateShut, doorShut; Spot near, reading; string toast = "", by = ""; float toastT; bool urgent; int pick; bool door, story, first; static bool again;

    void Awake()
    {
        Time.maximumDeltaTime = .05f; Application.targetFrameRate = -1; QualitySettings.vSyncCount = 1; hero.foe = mason; hero.rig = rig; hero.view = rig.transform; mason.hero = hero; mason.rig = rig; rig.hero = hero; rig.foe = mason; gateShut = gate.position; doorShut = entrance.position; foreach (var p in polishers) { p.hero = hero; p.rig = rig; p.Happened += e => Small(p, e); }
        Bot.Setup(this); Save.OnDisk = !bot || Bot.Checks; Stats.Begin(this); sound.Init(speaker.position); mason.Happened += On; state = seenTitle && again || bot && !Bot.Checks ? State.Play : State.Title; seenTitle = true; Cursor.lockState = bot ? CursorLockMode.None : CursorLockMode.Locked; Cursor.visible = false;
    }

    void Start() { if (bot && !Bot.Checks) { Save.Fresh(); if (Bot.Square) { Save.Now.Add("Mason"); Save.Now.place = 1; } } else Save.Load(); Enter(bot && !Bot.Checks ? Bot.Lab || Bot.Square ? Mode.Story : Mode.Fight : mode); }

    /// Puts everything in place for one of the two ways to play.
    void Enter(Mode m)
    {
        mode = m; story = m == Mode.Story; if (mason.Gone) { mason.Up(); gate.position = gateShut; } hero.foe = rig.foe = mason; hero.locked = false; lab.SetActive(story); if (!story) { Traits.Fitted = new int[Traits.Count]; world.Tick(hero.Pos, 0); hero.Rest(); hero.Place(new Vector3(0, .03f, -8.9f), 0); rig.yaw = 0; rig.Snap(); world.Jump(); world.Tick(hero.Pos, 0); Sound.Mood("dread"); return; }
        Traits.Fitted = Save.Now.fitted; var at = Save.Now.place == 0 ? Of("wake") : Of("clock", Save.Now.place == 2 ? "Tram stop" : "Canteen"); if (Save.Now.Has("Mason")) { mason.Down(); gate.position = gateShut + Vector3.up * 3.6f; } float yaw = at.transform.eulerAngles.y; hero.Place(at.transform.position + Vector3.up * .03f, yaw); hero.Rest(); rig.yaw = yaw + (at.kind == "clock" ? 30 : 0); rig.pitch = 12; rig.Snap(); world.Jump(); world.Tick(hero.Pos, 0);
        foreach (var s in spots) { s.done = (s.kind == "hatch" || s.kind == "bolt") && Save.Now.Has(s.title); if (s.thing) s.thing.SetActive(!s.done); if (s.kind == "radio" && !s.voice) s.voice = Sound.Radio(s.transform); } Sound.Mood("lab");
    }
    Spot Of(string kind, string title = null) { foreach (var s in spots) if (s.kind == kind && (title == null || s.title == title)) return s; throw new System.Exception("No spot " + kind); }
    void Say(string s, float t = 4, bool first = false) { toast = s; toastT = t; urgent = first; }

    void Small(Polisher p, string e)
    {
        if (bot) bot.Note("polisher " + e); Stats.Journey("polisher " + e, this); if (e == "felled") by = "polisher"; if (e == "pulled" && !Save.Now.Has("first pull")) { Save.Now.Add("first pull"); Say("Pulled. It won't get up again until you clock in."); }
    }

    /// Chooses whom the hero faces, from everything awake nearby. The Mason never shares.
    void Target()
    {
        if (!story || hero.Unbolting) return; bool up = mason.awake && !(mason.Gone && (hero.Pos.z < -13 || hero.Pos.z > 13)); Foe best = up ? mason : null, was = hero.foe;
        if (!up)
        {
            float b = 99; var f = rig.transform.forward; f.y = 0;
            foreach (var x in Foe.All) { var v = x.Pos - hero.Pos; if (x.Ending || Mathf.Abs(v.y) > 2.2f) continue; v.y = 0; float d = v.magnitude; if (d > 13) continue; d += Vector3.Angle(f, v) / 40 + (x.awake ? 0 : 6) - (x.Loose ? 3 : 0) - (x == was ? hero.locked ? x.Loose ? 9 : 5 : .6f : 0); if (d < b) { b = d; best = x; } }
            if (best == null) { best = mason; hero.locked = false; } else if (best != was && hero.locked && (!best.awake || Vector3.Distance(best.Pos, hero.Pos) > 9)) hero.locked = false;
        }
        hero.foe = rig.foe = best;
    }
    bool CanLock => !hero.foe.Ending && (!story || hero.foe != mason || mason.awake || Vector3.Distance(mason.Pos, hero.Pos) < 13) && Mathf.Abs(hero.foe.Pos.y - hero.Pos.y) < 2.2f;
    bool Threat { get { foreach (var p in polishers) if (p.awake && !p.Ending && Vector3.Distance(p.Pos, hero.Pos) < 11) return true; return mason.awake && !mason.Ending; } }

    void Use(Spot s)
    {
        switch (s.kind)
        {
            case "note": reading = reading == s ? null : s; Sound.At("paper", s.transform.position, .5f); break;
            case "radio": if (s.voice) { s.voice.mute = !s.voice.mute; Sound.At("clank", s.transform.position, .15f, 2); } break;
            case "bolt": s.done = true; s.thing.SetActive(false); Save.Now.Add(s.title); Save.Now.bolts++; Save.Write(); Sound.At("pickup", s.transform.position, .8f); FX.Glint(s.transform.position + Vector3.up * 1.1f); Say("City bolt. Fit it at a punch clock."); Stats.Journey("bolt", this); break;
            case "hatch": if (hero.Pull(s.transform, () => { Sound.At("pop", s.thing.transform.position + Vector3.up, 1); Sound.At("plate", s.thing.transform.position, 1); FX.Burst(s.thing.transform.position + Vector3.up * 1.5f); s.done = true; s.thing.AddComponent<Topple>().Fall(s.transform.forward); FX.Puff(s.transform.position + s.transform.forward * 1.5f, FX.Dust, 30, 2.4f); Save.Now.Add(s.title); Save.Write(); Stats.Journey("hatch", this); })) { } break;
            case "clock": ClockIn(s); break;
        }
    }

    void ClockIn(Spot s)
    {
        Sound.At("punch", s.transform.position + Vector3.up * 1.4f, .9f); hero.Rest(); Save.Now.place = s.title == "Tram stop" ? 2 : 1; Save.Now.seconds += time; time = 0; foreach (var p in polishers) p.Return(); Save.Write(); if (Save.Unsaved) Say("The game could not save. Is the disk full?", 8, true); Stats.Journey("clock", this); state = State.Clock; since = 0; pick = 0; reading = null; if (bot) bot.Note("clocked in");
    }
    /// Moves a bolt in or out of a stat.
    public void Fit(int i, int by)
    {
        var s = Save.Now; if (by > 0 && (s.bolts < 1 || s.fitted[i] >= Traits.Max) || by < 0 && s.fitted[i] < 1) { Sound.At("clank", hero.Pos, .25f, .8f); return; } s.fitted[i] += by; s.bolts -= by; Traits.Fitted = s.fitted; hero.Rest(); Save.Write(); Sound.At(by > 0 ? "ratchet" : "clank", hero.Pos, .7f, by > 0 ? 1.1f : 1.3f);
    }

    void On(string e)
    {
        if (e == "awake" && story) { Stats.Again(this); Save.Now.seconds += time; time = 0; }
        if (bot) bot.Note(e); Stats.Note(e);
        if (e == "awake") { Sound.Mood("fight"); hero.locked = true; }
        if (e == "loose") Sound.Duck(true); if (e == "recovered" || e == "unbolt") Sound.Duck(false); if (e == "phase2") Sound.Mood("fury");
        if (e == "final") Sound.Mood("quiet");
        if (e == "dead") { if (story) { first = !Save.Now.Has("Mason"); if (first) { Save.Now.Add("Mason"); Save.Now.bolts += 2; } Stats.Journey("mason", this); Save.Now.seconds += time; Save.Write(); } state = State.Won; since = 0; Stats.End("won"); Sound.At("release", hero.Pos, .8f); Sound.At("gate", gate.position, .9f); }
    }

    void Update()
    {
        float dt = Mathf.Min(Time.deltaTime, .05f); if (state != State.Clock) toastT -= dt; var pad = bot ? bot.Think(dt) : Pad.Read(dt); usingPad = pad.usingPad; since += bot ? dt : Time.unscaledDeltaTime;
        if (state == State.Paused)
        {
            if (pad.pause) Pause(false); var k = Keyboard.current; var g = Gamepad.current;
            if (k != null && k.minusKey.wasPressedThisFrame || g != null && g.dpad.down.wasPressedThisFrame) Sound.Master -= .1f; if (k != null && k.equalsKey.wasPressedThisFrame || g != null && g.dpad.up.wasPressedThisFrame) Sound.Master += .1f;
            if (k != null && k.tKey.wasPressedThisFrame || g != null && g.buttonNorth.wasPressedThisFrame) { Pause(false); Again(mason.awake && !mason.Ending); return; }
            if (k != null && k.mKey.wasPressedThisFrame || g != null && g.buttonWest.wasPressedThisFrame) { Pause(false); ToTitle(); return; }
            if (k != null && k.xKey.wasPressedThisFrame || g != null && g.selectButton.wasPressedThisFrame) { Application.Quit(); return; }
            hud.Card("Paused", PauseText(), 1); hud.Veil(.72f); return;
        }
        if (pad.pause && state != State.Lost && state != State.Clock && !(state == State.Play && hero.Dead)) { Pause(true); return; }
        if (state == State.Title)
        {
            hud.Veil(Mathf.Lerp(1, .70f, since / 1.5f)); hud.Card("Boltwatch", TitleText(), Mathf.Clamp01(since - .3f));
            if (since > .6f && (pad.alone || pad.fresh || pad.roll || pad.use)) { if (pad.alone) Enter(Mode.Fight); else { if (pad.fresh || !Save.Exists) { Save.Fresh(); Save.Write(); Enter(Mode.Story); hero.GetUp(); Stats.Journey("start", this); } else Stats.Journey("continue", this); } state = State.Play; since = 0; Pad.Eat(); }
            pad = new Pad();
        }
        else if (state == State.Play)
        {
            if (story ? !hero.Dead : !mason.Gone && mason.awake && !hero.Dead) time += dt; hud.Veil(Mathf.Clamp01(1 - since * 1.4f) * (tries > 1 ? 1 : .55f)); hud.Card("", "", 0);
            if (hero.Dead) { state = State.Lost; since = 0; Stats.End("lost"); if (story) { Save.Now.falls++; Stats.Journey("fell to " + (mason.awake ? "mason" : by), this); Save.Now.seconds += time; Save.Write(); } Sound.Mood("quiet"); Sound.At("lost", hero.Pos, .7f); if (bot) bot.Note("lost"); }
        }
        else if (state == State.Lost) { reading = null; pad.move = Vector2.zero; float a = Mathf.Clamp01((since - 1.6f) / 1.2f); hud.Veil(a * .8f); hud.Card("You fell", $"{(story && !mason.awake ? LabTips[Save.Now.falls % LabTips.Length] : Tips[(tries - 1) % Tips.Length])}\n\n{K("Space", "A")}  Try again", a); if (since > 1.8f && (pad.any || pad.roll)) { Again(true); return; } }
        else if (state == State.Clock)
        {
            hud.Veil(Mathf.Min(.55f, since * 3)); if (pad.up) pick = (pick + Traits.Count - 1) % Traits.Count; if (pad.down) pick = (pick + 1) % Traits.Count; if (pad.up || pad.down) Sound.At("step", hero.Pos, .25f, 1.6f); if (pad.more) Fit(pick, 1); if (pad.less) Fit(pick, -1);
            hud.Clock(pick, Save.Now.fitted, Save.Now.bolts, Traits.Says(pick, Save.Now.fitted[pick]), $"{K("W S", "D-pad")}  Choose        {K("A D", "D-pad")}  Take out, fit        {K("E", "A")}  Done"); if (since > .3f && (pad.use || pad.back || pad.roll)) { state = State.Play; since = 5; Pad.Eat(); hud.Clock(-1, null, 0, "", ""); hud.Veil(0); } pad = new Pad();
        }
        else if (state == State.Won)
        {
            float stay = story ? 9 : 16, a = Mathf.Clamp01((since - 1.5f) / 1.5f) * Mathf.Clamp01((stay - since) / 2); hud.Veil(a * .74f);
            hud.Card("The floor is quiet", (story ? "The gate to the city is open.\n" + (first ? "You take two city bolts from its chest.\n\n" : "\n") : "") + $"Time  {(int)time / 60}:{(int)time % 60:00}        Tries  {tries}        Perfect blocks  {hero.parries}        Hits taken  {hero.hitsTaken}" + (story ? "" : $"\n\n{K("T", "Y")}  Fight again"), a); if (story && since > stay && (!bot || Bot.Checks)) { state = State.Play; since = 5; } var k = Keyboard.current; if (!bot && !story && since > 2 && (k != null && k.tKey.wasPressedThisFrame || Gamepad.current != null && Gamepad.current.buttonNorth.wasPressedThisFrame)) { Again(false); return; }
        }
        if (mason.Gone) gate.position = Vector3.Lerp(gate.position, gateShut + Vector3.up * 3.6f, dt * .7f);
        Target(); if (story && state == State.Play) Around(pad, dt);
        if (pad.lockOn) hero.locked = !hero.locked && CanLock; hero.pad = state == State.Lost || state == State.Clock ? new Pad() : pad; hero.Tick(dt); if (!story || hero.Pos.z > -38) mason.Tick(dt); if (story) foreach (var p in polishers) if (p.isActiveAndEnabled) p.Tick(dt); rig.Tick(pad, dt); if (story) { world.Tick(hero.Pos, dt); World.Ground(hero, polishers); hero.Wet = world.now.name == "Hall" && hero.Pos.y < -.12f; hud.Small(rig.cam, polishers, state == State.Play); } else { world.Tick(hero.Pos, dt); hero.Wet = hero.Pos.y < -.12f; }
        entrance.position = Vector3.MoveTowards(entrance.position, doorShut + Vector3.up * (door ? 3.5f : 0), dt * (door ? 1.5f : 5)); hud.Note(reading ? reading.title : "", reading ? reading.text : "", dt); if (state == State.Play) Stats.Tick(pad, dt, Time.unscaledDeltaTime);
        hud.Tick(hero, mason, mason.awake && !mason.Gone, state == State.Play, Line(dt), dt);
    }

    /// What lies around the hero: things to use, the door to the hall, notes left open.
    void Around(Pad pad, float dt)
    {
        near = null; float b = 99; var look = rig.transform.forward; look.y = 0; if (!hero.Busy && !hero.Dead) foreach (var s in spots) if (s.kind != "wake" && s.isActiveAndEnabled && s.Near(hero.Pos, look, out float d) && d < b && (s.kind != "clock" && s.kind != "hatch" || !Threat)) { b = d; near = s; }
        if (reading && Vector3.Distance(reading.transform.position, hero.Pos) > 3.2f) reading = null; if (pad.use && near && !hero.CanUnbolt) Use(near);
        bool open = mason.Gone || !mason.awake && hero.Pos.z > -17.5f && hero.Pos.y > -2; if (open != door) { door = open; Sound.At("gate", doorShut + Vector3.up, .6f, door ? 1.3f : 1.8f); if (!door) rig.Shake(.2f); }
        if (!mason.awake || mason.Gone && world.now.name != "Hall") Sound.Mood(world.now.name == "Canteen" || world.Outside ? "quiet" : world.now.name == "Hall" ? "dread" : "lab");
    }

    static readonly string[] LabTips = { "The polishers take turns. Watch the one that raises its disc.", "Hit a polisher until it buckles, then pull its bolt.", "When a polisher spins up, step aside. You can't block that one.", "A polisher that hasn't seen you takes the first hit badly." };
    static readonly string[] Tips =
    {
        "The Mason goes back to its paving.", "A swing right after a well-timed roll hits harder.", "Its hammer wedges in the stone stacks. So does the Mason.", "It rushes anyone who stops to drink.", "Sometimes it holds a swing back. Roll when the hammer moves."
    };

    public string PauseText() => $"{K("Esc", "Start")}  Continue        {K("T", "Y")}  Start again        {K("M", "X")}  Title screen        {K("X", "Back")}  Quit\nVolume  {Mathf.RoundToInt(Sound.Master * 100)}%        {K("-  and  =", "D-pad down and up")}\n\n{Controls()}";
    public string TitleText() => $"{K("Space", "A")}  {(Save.Exists ? "Continue" : "Begin")}{(Save.Exists ? $"        {K("N", "Y")}  New game" : "")}        {K("M", "X")}  Straight to the Mason\n\n{Controls()}";

    string Line(float dt)
    {
        if (state == State.Won && since > 16) return $"{K("T", "Y")}  Fight again        {K("Esc", "Start")}  Menu";
        if (state != State.Play) return ""; if (urgent && toastT > 0) return toast; if (near && !hero.CanUnbolt && !hero.Busy) { string u = K("E", "A"); if (near.kind == "note") return reading == near ? $"{u}  Put it back" : $"{u}  Read"; return near.kind == "hatch" ? $"{u}  Put the wrench on the bolt" : near.kind == "bolt" ? $"{u}  Take the city bolt" : near.kind == "clock" ? $"{u}  Clock in" : $"{u}  Radio"; } if (hero.CanUnbolt) return $"{K("E", "A")}  Put the wrench on the bolt"; if (hero.foe.Loose) return "It has buckled. Get in front of it."; if (toastT > 0) return toast;
        if (hero.health < 50 && hero.flasks == 3 && !hero.Drinking && !hero.Dead) return $"{K("R", "X")}  Drink a tonic";
        if (Traits.Jolt && hero.coil >= 100 && hero.foe.awake && !hero.foe.Ending) return $"{K("C", "Left trigger")}  Jolt";
        if (hero.foe.awake && !hero.locked && !hero.foe.Ending && (lockHint -= dt) > 0) return $"{K("Q", "Right stick")}  Lock on"; return "";
    }
    string K(string key, string pad) => $"<color=#8FC9B6>{(usingPad ? pad : key)}</color>";
    string Controls() => usingPad ? "<color=#8FC9B6>Left stick</color>  Move          <color=#8FC9B6>Right stick click</color>  Lock on\n<color=#8FC9B6>B</color>  Roll          <color=#8FC9B6>Hold B</color>  Sprint          <color=#8FC9B6>X</color>  Drink tonic\n<color=#8FC9B6>RB</color>  Light swing          <color=#8FC9B6>RT</color>  Heavy swing, hold to charge\n<color=#8FC9B6>LB</color>  Block          Tap LB just before a hit  Perfect block\nLast-moment roll or perfect block, then <color=#8FC9B6>RB</color>  Counter"
        : "<color=#8FC9B6>WASD</color>  Move          <color=#8FC9B6>Q</color>  Lock on          <color=#8FC9B6>R</color>  Drink tonic\n<color=#8FC9B6>Space</color>  Roll          <color=#8FC9B6>Shift</color>  Sprint\n<color=#8FC9B6>Left mouse</color>  Light swing          <color=#8FC9B6>F</color>  Heavy swing, hold to charge\n<color=#8FC9B6>Right mouse</color>  Block          Tap it just before a hit  Perfect block\nLast-moment roll or perfect block, then <color=#8FC9B6>Left mouse</color>  Counter";

    State before; void Pause(bool on) { if (on) { before = state; Stats.Paused(); } state = on ? State.Paused : before; Time.timeScale = on ? 0 : 1; AudioListener.pause = on; if (!on) { hud.Veil(0); hud.Card("", "", 0); } }
    void OnApplicationQuit() => Stats.End("quit");
    public void Again(bool lost) { again = true; Stats.End("restarted"); Pad.Eat(); tries = lost ? tries + 1 : 1; Time.timeScale = 1; AudioListener.pause = false; SceneManager.LoadScene(0); }
    /// Back to the title, where the other way to play can be chosen.
    public void ToTitle() { Again(false); again = false; mode = Mode.Story; }
    void OnApplicationFocus(bool f) { if (bot) return; if (f) Cursor.lockState = CursorLockMode.Locked; else if (state == State.Play && !Application.isEditor) Pause(true); }
}
