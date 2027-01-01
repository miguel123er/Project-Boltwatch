using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

/// Writes one line of numbers per fight to "Play stats/fights.jsonl" beside the game, for balancing. Nothing leaves the PC.
public static class Stats
{
    [Serializable] public class Blow { public string name; public int thrown, hit, blocked, guardBroken, perfectBlocked, dodged, avoided, interrupted; public float damage; }
    [Serializable] public class Swing { public string name; public int thrown, landed; public float damage; }
    [Serializable]
    public class Fight
    {
        public string version, started, player, result, lostTo = ""; public int session, fight, attempt; public bool controller;
        public float seconds, secondsBeforeFight, secondsToFirstPull = -1, heroHealth, masonHealth; public int masonPhase, tonicsLeft, rolls, heals, buckles, pulls, missedPulls, outOfStamina, pauses, counters, baits;
        public float lockedOnShare, sprintShare, blockShare, lowStaminaShare, averageDistance, framesPerSecond, slowestFrameMs; public int slowFrames;
        public List<Blow> mason = new List<Blow>(); public List<Swing> hero = new List<Swing>(); public List<string> log = new List<string>();
    }

    static readonly int session = (int)(DateTimeOffset.UtcNow.ToUnixTimeSeconds() % 100000000); static int count;
    static Fight f; static Game g; static Blow open; static string outcome; static float locked, sprint, block, low, far, real, clock; static int frames; static bool saved = true;
    public static string Folder;      // the test bot sets its own

    public static void Begin(Game game)
    {
        End("left"); g = game; f = new Fight { version = Application.version, session = session, started = DateTime.Now.ToString("s", CultureInfo.InvariantCulture), player = Bot.Style ?? "human", attempt = Game.tries };
        open = null; locked = sprint = block = low = far = real = clock = 0; frames = 0; saved = false;
    }

    /// The walk through the lab is over and the fight begins: start counting from here.
    public static void Again(Game game) { saved = true; Begin(game); }
    /// One line per step of a run, in "journey.jsonl": where, when and in what shape.
    public static void Journey(string what, Game game)
    {
        var line = string.Format(CultureInfo.InvariantCulture, "{{\"version\":\"{0}\",\"session\":{1},\"player\":\"{2}\",\"at\":{3:0},\"what\":\"{4}\",\"health\":{5:0},\"tonics\":{6},\"bolts\":{7},\"fitted\":\"{8}\",\"falls\":{9}}}\n", Application.version, session, Bot.Style ?? "human", Save.Now.seconds + game.time, what, game.hero.health, game.hero.flasks, Save.Now.bolts, string.Join(" ", Traits.Fitted), Save.Now.falls);
        if (Folder != null) Write(Folder, line, "journey.jsonl"); else if (!Write(Path.Combine(Path.GetDirectoryName(Application.dataPath), "Play stats"), line, "journey.jsonl")) Write(Path.Combine(Application.persistentDataPath, "Play stats"), line, "journey.jsonl");
    }

    static string room; static float since; static int drawn; static float slowest;
    /// A new try: nobody left a room, the scene just began again.
    public static void Fresh() => room = null;
    /// One line each time the hero leaves a room: how long they were in it, and how smoothly it ran.
    public static void Room(string name, float frame, Game game)
    {
        if (room != null && room != name && since > 3) Journey(string.Format(CultureInfo.InvariantCulture, "left {0} after {1:0} s, {2:0} frames a second, slowest {3:0} ms", room, since, drawn / since, slowest * 1000), game);
        if (room != name) { room = name; since = slowest = 0; drawn = 0; } since += frame; drawn++; slowest = Mathf.Max(slowest, frame);
    }

    /// Called once per frame of play.
    public static void Tick(Pad pad, float dt, float frame)
    {
        if (saved) return; if (pad.usingPad) f.controller = true; var h = g.hero; var m = g.mason;
        if (!m.awake) { f.secondsBeforeFight += dt; return; } if (m.Ending) return; clock += dt;
        if (h.locked) locked += dt; if (h.Sprinting) sprint += dt; if (h.Blocking) block += dt; if (h.stamina < 15) low += dt; var d = m.Pos - h.Pos; d.y = 0; far += d.magnitude * dt;
        frames++; real += frame; f.slowestFrameMs = Mathf.Max(f.slowestFrameMs, frame * 1000); if (frame > 1 / 30f) f.slowFrames++;
    }

    static void Log(string s) { if (!saved && f.log.Count < 600) f.log.Add(string.Format(CultureInfo.InvariantCulture, "{0:0.0} {1} | hero {2:0} stamina {3:0} mason {4:0}", g.time, s, g.hero.health, g.hero.stamina, g.mason.health)); }

    // ---- the Mason's attacks: each one ends in exactly one outcome
    public static void Attack(string name)
    {
        if (saved) return; Close("avoided"); open = f.mason.Find(x => x.name == name); if (open == null) f.mason.Add(open = new Blow { name = name }); open.thrown++; outcome = null;
    }
    public static void Outcome(Hero.Result r, float damage)
    {
        if (saved || open == null || r == Hero.Result.Missed) return; open.damage += damage; if (r == Hero.Result.Dodged) { outcome = outcome ?? "dodged"; return; }
        outcome = r == Hero.Result.Hit ? "hit" : r == Hero.Result.Blocked ? "blocked" : r == Hero.Result.Broken ? "guardBroken" : "perfectBlocked"; f.lostTo = g.hero.Dead ? open.name : ""; Close(outcome);
    }
    /// The blow is past and can no longer land.
    public static void Over() { if (!saved) Close("avoided"); }
    static void Close(string otherwise)
    {
        if (open == null) return; var o = outcome ?? otherwise; var b = open; open = null; outcome = null;
        if (o == "hit") b.hit++; else if (o == "blocked") b.blocked++; else if (o == "guardBroken") b.guardBroken++; else if (o == "perfectBlocked") b.perfectBlocked++; else if (o == "dodged") b.dodged++; else if (o == "interrupted") b.interrupted++; else b.avoided++; Log(b.name + " " + o);
    }

    // ---- the hero
    static Swing Of(string name) { var s = f.hero.Find(x => x.name == name); if (s == null) f.hero.Add(s = new Swing { name = name }); return s; }
    public static void Swung(string name) { if (!saved) Of(name).thrown++; }
    public static void Landed(string name, float damage) { if (saved) return; var s = Of(name); s.landed++; s.damage += damage; Log(name + " landed"); }
    public static void Healed(float before) { if (saved) return; f.heals++; Log("tonic at " + Mathf.RoundToInt(before)); }
    public static void Tired() { if (!saved) f.outOfStamina++; }
    public static void Paused() { if (!saved) f.pauses++; }

    /// Turning points: awake, loose, unbolt, recovered, final, stuck, crash.
    public static void Note(string e)
    {
        if (saved) return; if (e == "loose") { Close("interrupted"); f.buckles++; } if (e == "unbolt" || e == "final") { f.pulls++; if (f.secondsToFirstPull < 0) f.secondsToFirstPull = g.time; } if (e == "recovered") f.missedPulls++; if (e == "stuck" || e == "crash") f.baits++; Log(e);
    }

    /// Writes the fight. Anything that never started is not worth a line.
    public static void End(string result)
    {
        if (saved || f == null) return; if (!g || !g.mason || !g.mason.awake) { saved = true; return; }
        Close("interrupted"); Log(result); saved = true; var h = g.hero; float t = Mathf.Max(.01f, clock), r = Mathf.Max(.01f, real);
        f.fight = ++count; f.result = result; f.seconds = g.time; f.heroHealth = Mathf.Max(0, h.health); f.masonHealth = g.mason.Ending ? 0 : g.mason.health; f.masonPhase = g.mason.phase; f.tonicsLeft = h.flasks; f.rolls = h.rolls; f.counters = h.counters;
        f.lockedOnShare = locked / t; f.sprintShare = sprint / t; f.blockShare = block / t; f.lowStaminaShare = low / t; f.averageDistance = far / t; f.framesPerSecond = frames / r;
        var line = JsonUtility.ToJson(f) + "\n"; if (Folder != null) { Write(Folder, line); return; }
        if (!Write(Path.Combine(Path.GetDirectoryName(Application.dataPath), "Play stats"), line)) Write(Path.Combine(Application.persistentDataPath, "Play stats"), line);
    }
    static bool Write(string folder, string line, string file = "fights.jsonl") { try { Directory.CreateDirectory(folder); File.AppendAllText(Path.Combine(folder, file), line); return true; } catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { return false; } }
}
