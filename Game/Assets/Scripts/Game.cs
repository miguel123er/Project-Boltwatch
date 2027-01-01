using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

/// Runs one fight: title, play, pause, loss and win.
public class Game : MonoBehaviour
{
    public Hero hero; public Mason mason; public Rig rig; public Hud hud; public Sound sound; public Transform gate, speaker; public Color ambSky, ambSide, ambGround;
    public enum State { Title, Play, Paused, Lost, Won } [HideInInspector] public State state; [HideInInspector] public float time; public static int tries = 1; static bool seenTitle;
    public Bot bot; float since, lockHint = 6; bool usingPad; Vector3 gateShut;

    void Awake()
    {
        Shader.SetGlobalColor("_AmbSky", ambSky); Shader.SetGlobalColor("_AmbSide", ambSide); Shader.SetGlobalColor("_AmbGround", ambGround);
        Time.maximumDeltaTime = .05f; Application.targetFrameRate = -1; QualitySettings.vSyncCount = 1; hero.foe = mason; hero.rig = rig; hero.view = rig.transform; mason.hero = hero; mason.rig = rig; rig.hero = hero; rig.foe = mason; gateShut = gate.position;
        Bot.Setup(this); Stats.Begin(this); sound.Init(speaker.position); mason.Happened += On; state = seenTitle || bot ? State.Play : State.Title; seenTitle = true; Cursor.lockState = bot ? CursorLockMode.None : CursorLockMode.Locked; Cursor.visible = false;
    }

    void On(string e)
    {
        if (bot) bot.Note(e); Stats.Note(e);
        if (e == "awake") { Sound.Mood("fight"); hero.locked = true; }
        if (e == "loose") Sound.Duck(true); if (e == "recovered" || e == "unbolt") Sound.Duck(false); if (e == "phase2") Sound.Mood("fury");
        if (e == "final") Sound.Mood("quiet");
        if (e == "dead") { state = State.Won; since = 0; Stats.End("won"); Sound.At("release", hero.Pos, .8f); Sound.At("gate", gate.position, .9f); }
    }

    void Update()
    {
        float dt = Mathf.Min(Time.deltaTime, .05f); var pad = bot ? bot.Think(dt) : Pad.Read(dt); usingPad = pad.usingPad; since += bot ? dt : Time.unscaledDeltaTime;
        if (state == State.Paused)
        {
            if (pad.pause) Pause(false); var k = Keyboard.current; var g = Gamepad.current;
            if (k != null && k.minusKey.wasPressedThisFrame || g != null && g.dpad.down.wasPressedThisFrame) Sound.Master -= .1f; if (k != null && k.equalsKey.wasPressedThisFrame || g != null && g.dpad.up.wasPressedThisFrame) Sound.Master += .1f;
            if (k != null && k.tKey.wasPressedThisFrame || g != null && g.buttonNorth.wasPressedThisFrame) { Pause(false); Again(mason.awake && !mason.Ending); return; }
            if (k != null && k.xKey.wasPressedThisFrame || g != null && g.selectButton.wasPressedThisFrame) { Application.Quit(); return; }
            hud.Card("Paused", PauseText(), 1); hud.Veil(.72f); return;
        }
        if (pad.pause && state != State.Lost) { Pause(true); return; }
        if (state == State.Title)
        {
            hud.Veil(Mathf.Lerp(1, .70f, since / 1.5f)); hud.Card("The Mason", TitleText(), Mathf.Clamp01(since - .3f)); if (pad.any && since > .6f) { state = State.Play; since = 0; Pad.Eat(); }
            pad = new Pad();
        }
        else if (state == State.Play)
        {
            if (!mason.Gone && mason.awake && !hero.Dead) time += dt; hud.Veil(Mathf.Clamp01(1 - since * 1.4f) * (tries > 1 ? 1 : .55f)); hud.Card("", "", 0);
            if (hero.Dead) { state = State.Lost; since = 0; Stats.End("lost"); Sound.Mood("quiet"); Sound.At("lost", hero.Pos, .7f); if (bot) bot.Note("lost"); }
        }
        else if (state == State.Lost) { pad.move = Vector2.zero; float a = Mathf.Clamp01((since - 1.6f) / 1.2f); hud.Veil(a * .8f); hud.Card("You fell", $"{Tips[(tries - 1) % Tips.Length]}\n\n{K("Space", "A")}  Try again", a); if (since > 1.8f && (pad.any || pad.roll)) { Again(true); return; } }
        else if (state == State.Won)
        {
            gate.position = Vector3.Lerp(gate.position, gateShut + Vector3.up * 3.6f, dt * .7f); float a = Mathf.Clamp01((since - 1.5f) / 1.5f) * Mathf.Clamp01((16 - since) / 2); hud.Veil(a * .74f);
            hud.Card("The floor is quiet", $"Time  {(int)time / 60}:{(int)time % 60:00}        Tries  {tries}        Perfect blocks  {hero.parries}        Hits taken  {hero.hitsTaken}\n\n{K("T", "Y")}  Fight again", a); var k = Keyboard.current; if (!bot && since > 2 && (k != null && k.tKey.wasPressedThisFrame || Gamepad.current != null && Gamepad.current.buttonNorth.wasPressedThisFrame)) { Again(false); return; }
        }
        if (pad.lockOn) hero.locked = !hero.locked && !mason.Ending; hero.pad = state == State.Lost ? new Pad() : pad; hero.Tick(dt); mason.Tick(dt); rig.Tick(pad, dt); if (state == State.Play) Stats.Tick(pad, dt, Time.unscaledDeltaTime);
        hud.Tick(hero, mason, mason.awake && !mason.Gone, state == State.Play, Line(dt), dt);
    }

    static readonly string[] Tips =
    {
        "The Mason goes back to its paving.", "A swing right after a well-timed roll hits harder.", "Its hammer wedges in the stone stacks. So does the Mason.", "It rushes anyone who stops to drink.", "Sometimes it holds a swing back. Roll when the hammer moves."
    };

    public string PauseText() => $"{K("Esc", "Start")}  Continue        {K("T", "Y")}  Start again        {K("X", "Back")}  Quit\nVolume  {Mathf.RoundToInt(Sound.Master * 100)}%        {K("-  and  =", "D-pad down and up")}\n\n{Controls()}";
    public string TitleText() => $"{Controls()}\n\n{K("Press any key", "Press any button")}";

    string Line(float dt)
    {
        if (state == State.Won && since > 16) return $"{K("T", "Y")}  Fight again        {K("Esc", "Start")}  Menu";
        if (state != State.Play) return ""; if (hero.CanUnbolt) return $"{K("E", "A")}  Put the wrench on the bolt"; if (mason.Loose) return "It has buckled. Get in front of it.";
        if (hero.health < 50 && hero.flasks == 3 && !hero.Drinking && !hero.Dead) return $"{K("R", "X")}  Drink a tonic";
        if (mason.awake && !hero.locked && !mason.Ending && (lockHint -= dt) > 0) return $"{K("Q", "Right stick")}  Lock on"; return "";
    }
    string K(string key, string pad) => $"<color=#8FC9B6>{(usingPad ? pad : key)}</color>";
    string Controls() => usingPad ? "<color=#8FC9B6>Left stick</color>  Move          <color=#8FC9B6>Right stick click</color>  Lock on\n<color=#8FC9B6>B</color>  Roll          <color=#8FC9B6>Hold B</color>  Sprint          <color=#8FC9B6>X</color>  Drink tonic\n<color=#8FC9B6>RB</color>  Light swing          <color=#8FC9B6>RT</color>  Heavy swing, hold to charge\n<color=#8FC9B6>LB</color>  Block          Tap LB just before a hit  Perfect block\nLast-moment roll or perfect block, then <color=#8FC9B6>RB</color>  Counter"
        : "<color=#8FC9B6>WASD</color>  Move          <color=#8FC9B6>Q</color>  Lock on          <color=#8FC9B6>R</color>  Drink tonic\n<color=#8FC9B6>Space</color>  Roll          <color=#8FC9B6>Shift</color>  Sprint\n<color=#8FC9B6>Left mouse</color>  Light swing          <color=#8FC9B6>F</color>  Heavy swing, hold to charge\n<color=#8FC9B6>Right mouse</color>  Block          Tap it just before a hit  Perfect block\nLast-moment roll or perfect block, then <color=#8FC9B6>Left mouse</color>  Counter";

    State before; void Pause(bool on) { if (on) { before = state; Stats.Paused(); } state = on ? State.Paused : before; Time.timeScale = on ? 0 : 1; AudioListener.pause = on; if (!on) { hud.Veil(0); hud.Card("", "", 0); } }
    void OnApplicationQuit() => Stats.End("quit");
    void Again(bool lost) { Stats.End("restarted"); Pad.Eat(); tries = lost ? tries + 1 : 1; Time.timeScale = 1; AudioListener.pause = false; SceneManager.LoadScene(0); }
    void OnApplicationFocus(bool f) { if (bot) return; if (f) Cursor.lockState = CursorLockMode.Locked; else if (state == State.Play && !Application.isEditor) Pause(true); }
}
