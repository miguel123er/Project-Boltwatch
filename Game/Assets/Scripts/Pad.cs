using UnityEngine;
using UnityEngine.InputSystem;

/// Everything the player can ask for in one frame. The test bot fills the same struct.
public struct Pad
{
    public Vector2 move, look; public bool useHeld, swap, arm, off, armOff, light, heavy, heavyHeld, block, roll, sprint, heal, use, lockOn, pause, any, jolt, up, down, less, more, back, ok, click, hold, moved; public Vector2 nav, point; public float zoom; public bool usingPad;
    static bool lastPad; static float rollHeld; static bool eat;
    /// Ignores the button that closed a menu until it is let go, so it doesn't also roll.
    public static void Eat() => eat = true;

    public static Pad Read(float dt)
    {
        var p = new Pad(); var k = Keyboard.current; var m = Mouse.current; var g = Gamepad.current;
        if (k != null)
        {
            p.move = new Vector2((k.dKey.isPressed ? 1 : 0) - (k.aKey.isPressed ? 1 : 0), (k.wKey.isPressed ? 1 : 0) - (k.sKey.isPressed ? 1 : 0));
            p.roll = k.spaceKey.wasPressedThisFrame; p.sprint = k.leftShiftKey.isPressed; p.heal = k.rKey.wasPressedThisFrame; p.use = k.eKey.wasPressedThisFrame; p.useHeld = k.eKey.isPressed; p.swap = k.tabKey.wasPressedThisFrame; p.arm = k.xKey.wasPressedThisFrame; p.off = k.vKey.wasPressedThisFrame; p.armOff = k.gKey.wasPressedThisFrame;
            p.lockOn = k.qKey.wasPressedThisFrame; p.pause = k.escapeKey.wasPressedThisFrame; p.heavy = k.fKey.wasPressedThisFrame; p.heavyHeld = k.fKey.isPressed; p.any = k.anyKey.wasPressedThisFrame; p.jolt = k.cKey.wasPressedThisFrame; p.back = p.pause;
            p.up = k.wKey.wasPressedThisFrame || k.upArrowKey.wasPressedThisFrame; p.down = k.sKey.wasPressedThisFrame || k.downArrowKey.wasPressedThisFrame; p.less = k.aKey.wasPressedThisFrame || k.leftArrowKey.wasPressedThisFrame; p.more = k.dKey.wasPressedThisFrame || k.rightArrowKey.wasPressedThisFrame;
            p.ok = k.enterKey.wasPressedThisFrame || k.numpadEnterKey.wasPressedThisFrame || p.roll || p.use; p.nav = p.move + new Vector2((k.rightArrowKey.isPressed ? 1 : 0) - (k.leftArrowKey.isPressed ? 1 : 0), (k.upArrowKey.isPressed ? 1 : 0) - (k.downArrowKey.isPressed ? 1 : 0));
            if (p.any || p.move != Vector2.zero) lastPad = false;
        }
        if (m != null)
        {
            p.point = m.position.ReadValue(); p.moved = m.delta.ReadValue().sqrMagnitude > 1; p.hold = m.leftButton.isPressed; p.look = m.delta.ReadValue() * (.085f * Options.MouseSpeed); p.light = m.leftButton.wasPressedThisFrame; p.block = m.rightButton.isPressed || m.rightButton.wasPressedThisFrame; p.lockOn |= m.middleButton.wasPressedThisFrame; p.any |= p.light; p.click = p.light;
            // One notch of the wheel is 1 or 120, depending on the machine
            float w = m.scroll.ReadValue().y; p.zoom = Mathf.Clamp(Mathf.Abs(w) > 6 ? w / 120 : w, -3, 3);
            if (p.light || p.block || p.moved || p.zoom != 0) lastPad = false;
        }
        if (g != null)
        {
            var s = g.leftStick.ReadValue(); var r = g.rightStick.ReadValue(); if (s.magnitude > .2f) { p.move = s; lastPad = true; } if (s.magnitude > .5f) p.nav = s;
            if (r.magnitude > .15f) { p.look += new Vector2(r.x * 190, r.y * 120) * (dt * Options.StickSpeed); lastPad = true; }
            p.light |= g.rightShoulder.wasPressedThisFrame; p.heavy |= g.rightTrigger.wasPressedThisFrame; p.heavyHeld |= g.rightTrigger.isPressed; p.block |= g.leftShoulder.isPressed || g.leftShoulder.wasPressedThisFrame;
            // A tap rolls, holding sprints
            bool e = g.buttonEast.isPressed; rollHeld = e ? rollHeld + dt : rollHeld; if (g.buttonEast.wasReleasedThisFrame) { p.roll |= rollHeld < .25f && !eat; rollHeld = 0; } if (!e) eat = false; p.sprint |= e && rollHeld >= .25f;
            p.heal |= g.buttonWest.wasPressedThisFrame; p.use |= g.buttonNorth.wasPressedThisFrame || g.buttonSouth.wasPressedThisFrame; p.useHeld |= g.buttonNorth.isPressed || g.buttonSouth.isPressed; p.swap |= g.rightShoulder.wasPressedThisFrame; p.lockOn |= g.rightStickButton.wasPressedThisFrame; p.pause |= g.startButton.wasPressedThisFrame; p.jolt |= g.leftTrigger.wasPressedThisFrame; p.arm |= g.dpad.right.wasPressedThisFrame; p.armOff |= g.dpad.left.wasPressedThisFrame; p.off |= g.leftStickButton.wasPressedThisFrame; p.back |= p.pause || g.buttonEast.wasPressedThisFrame;
            p.up |= g.dpad.up.wasPressedThisFrame; p.down |= g.dpad.down.wasPressedThisFrame; p.less |= g.dpad.left.wasPressedThisFrame; p.more |= g.dpad.right.wasPressedThisFrame; p.zoom += (g.dpad.up.wasPressedThisFrame ? 1 : 0) - (g.dpad.down.wasPressedThisFrame ? 1 : 0); p.ok |= g.buttonSouth.wasPressedThisFrame; p.nav += new Vector2((g.dpad.right.isPressed ? 1 : 0) - (g.dpad.left.isPressed ? 1 : 0), (g.dpad.up.isPressed ? 1 : 0) - (g.dpad.down.isPressed ? 1 : 0));
            bool b = g.buttonSouth.wasPressedThisFrame || g.buttonEast.wasPressedThisFrame || g.buttonWest.wasPressedThisFrame || g.buttonNorth.wasPressedThisFrame || g.rightShoulder.wasPressedThisFrame || g.startButton.wasPressedThisFrame || g.leftShoulder.wasPressedThisFrame || g.rightTrigger.wasPressedThisFrame || g.leftTrigger.wasPressedThisFrame || g.dpad.up.wasPressedThisFrame || g.dpad.down.wasPressedThisFrame || g.dpad.left.wasPressedThisFrame || g.dpad.right.wasPressedThisFrame || g.leftStickButton.wasPressedThisFrame || g.rightStickButton.wasPressedThisFrame;
            if (b || p.block && g.leftShoulder.isPressed) lastPad = true; p.any |= b;
        }
        if (Options.InvertY) p.look.y = -p.look.y; p.move = Vector2.ClampMagnitude(p.move, 1); p.usingPad = lastPad; return p;
    }
}
