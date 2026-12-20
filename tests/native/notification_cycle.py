"""Optional two-output test run by run_layout_cycle.sh --notifications inside bwrap."""
import json
from pathlib import Path
import subprocess
import time

from gi.repository import Gio, GLib

from scripts import macos_notifications as swap


class Banners:
    """Observe the compositor's notification windows, independently of either presenter."""

    def __init__(self):
        self.bus = Gio.bus_get_sync(Gio.BusType.SESSION)
        self.events = []
        self.info = Gio.DBusNodeInfo.new_for_xml("""
            <node><interface name="org.orla.Probe">
            <method name="Observe"><arg type="s" direction="in"/></method>
            </interface></node>""")
        self.bus.register_object("/Test", self.info.interfaces[0], self.receive, None, None)
        path = Path("/tmp/banners.js")
        path.write_text("""
            function observe() {
                const banners = workspace.windowList().filter(w => w.notification || w.criticalNotification);
                callDBus("%s", "/Test", "org.orla.Probe", "Observe",
                         JSON.stringify(banners.map(w => [w.active, w.output.name])));
            }
            workspace.windowAdded.connect(observe);
            workspace.windowRemoved.connect(observe);
            workspace.windowActivated.connect(observe);
            observe();
        """ % self.bus.get_unique_name())
        result = subprocess.check_output([
            "busctl", "--user", "call", "org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting",
            "loadScript", "ss", str(path), "orla-banners"], text=True, timeout=5)
        script = int(result.split()[1])
        assert script >= 0
        subprocess.run(["busctl", "--user", "call", "org.kde.KWin", f"/Scripting/Script{script}",
                        "org.kde.kwin.Script", "run"], check=True, timeout=5)
        self.expect(0)

    def receive(self, connection, sender, path, interface, method, args, reply):
        self.events.append(json.loads(args.unpack()[0]))
        reply.return_value(None)

    def expect(self, count, *, limit=None, dwell=0.4):
        end = time.monotonic() + 15
        stable = None
        while time.monotonic() < end:
            while GLib.MainContext.default().iteration(False):
                pass
            for event in self.events:
                assert len(event) <= (count if limit is None else limit), self.events
                assert not any(active for active, output in event), self.events
            if self.events and len(self.events[-1]) == count:
                stable = stable or time.monotonic()
                if time.monotonic() - stable >= dwell:
                    self.events = self.events[-1:]
                    return
            else:
                stable = None
            time.sleep(0.03)
        raise AssertionError((count, self.events))

    def call(self, method, arguments):
        return self.bus.call_sync("org.freedesktop.Notifications", "/org/freedesktop/Notifications",
                                  "org.freedesktop.Notifications", method, arguments, None,
                                  Gio.DBusCallFlags.NONE, 5000, None).unpack()

    def notify(self, title, replace=0, timeout=30000):
        args = ("Orla fixture", replace, "", title, "Synthetic", [], {}, timeout)
        return self.call("Notify", GLib.Variant("(susssasa{sv}i)", args))[0]

    def close(self, identifier):
        self.call("CloseNotification", GLib.Variant("(u)", (identifier,)))

    def inhibited(self):
        return subprocess.check_output([
            "busctl", "--user", "get-property", "org.freedesktop.Notifications",
            "/org/freedesktop/Notifications", "org.freedesktop.Notifications", "Inhibited"],
            text=True, timeout=5).strip() == "b true"


def exercise(shell):
    apps = Path.home() / ".local/share/applications"
    apps.mkdir(parents=True, exist_ok=True)
    (apps / "org.orla.fixture.desktop").write_text("[Desktop Entry]\nType=Application\nName=Orla fixture\nExec=true\n")
    shell.start(fresh=True)
    print("Plasma", shell.runtime.preflight())
    swap.install()
    initial = swap.evaluate()
    assert initial and all(swap.KDE in tray["extraItems"] for tray in initial.values())
    swapped = swap.apply()
    shell.stop()
    shell.start(fresh=True)
    active = swap.evaluate()
    assert active.keys() == swapped.keys()
    assert all(swap.ORLA in tray["extraItems"] and swap.KDE not in tray["extraItems"]
               for tray in active.values())

    banners = Banners()
    assert not banners.inhibited()
    cookie = banners.call("Inhibit", GLib.Variant("(ssa{sv})", ("org.orla.fixture", "Testing", {})))[0]
    time.sleep(0.5)
    assert banners.inhibited()
    quiet = banners.notify("Quiet")
    banners.expect(0, dwell=1)
    banners.close(quiet)
    banners.call("UnInhibit", GLib.Variant("(u)", (cookie,)))
    time.sleep(0.5)
    assert not banners.inhibited()
    # Plasma may show one inhibition summary after the quiet period.
    banners.expect(0, limit=1, dwell=1)
    print("Inhibition passed")
    first = banners.notify("One")
    banners.expect(1)
    for index in range(12):
        assert banners.notify(f"Revision {index}", first) == first
        banners.expect(1)
    second = banners.notify("Two")
    assert second != first
    banners.expect(2)
    banners.close(second)
    banners.expect(1, limit=2)
    banners.close(first)
    banners.expect(0, limit=1)
    banners.notify("Expires", timeout=1600)
    banners.expect(1)
    banners.expect(0, limit=1)
    print("Orla replacement, stacking, close and expiry passed")

    # A later visibility change must survive switching the presenter back.
    from scripts import menu_bar_tray
    tidy = menu_bar_tray.apply()
    assert any(tidy[key]["hiddenItems"] != active[key]["hiddenItems"] for key in active)
    swap.restore()
    shell.stop()
    shell.start(fresh=True)
    current = swap.evaluate()
    assert all(swap.KDE in current[key]["extraItems"] and swap.ORLA not in current[key]["extraItems"]
               for key in initial)
    for key in initial:
        assert all(item in current[key]["hiddenItems"] for item in menu_bar_tray.TIDY
                   if item in tidy[key]["hiddenItems"])
    menu_bar_tray.restore()
    banners.expect(0)
    native = banners.notify("Native")
    banners.expect(1)
    banners.close(native)
    banners.expect(0, limit=1)
    shell.stop()
    print("KDE presenter restored after restart")
