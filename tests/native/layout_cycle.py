"""Wayland panel lifecycle with a private process supervisor in place of systemd."""
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import time

from scripts import caiodock, panel_layout as layout


def wait_for(condition):
    deadline = time.monotonic() + 15
    while not condition():
        if time.monotonic() >= deadline:
            raise TimeoutError("nested service not ready")
        time.sleep(0.15)


class Shell:
    unit = "orla-fixture.service"
    process = None

    def __init__(self, log):
        self.log = log
        self.runtime = layout.NativeRuntime(self.unit, runner=self.command)

    def spawn(self, *args):
        return subprocess.Popen(args, stdout=self.log, stderr=self.log)

    def start(self, *, fresh=False, fixture=False):
        assert self.process is None
        self.process = self.spawn("/usr/bin/plasmashell", "--no-respawn")
        wait_for(self.runtime._has_bus_owner)
        # First login creates the default panel. Its order is persisted on exit.
        if fresh:
            time.sleep(3)
            return

        # The transaction has its own ordering stage. A just-added applet
        # can legitimately have index -1 until that stage assigns it a slot.
        if not fixture:
            return

        def ready():
            state = self.runtime.inspect("Virtual-0", allow_uninitialized=True)
            return len(state["screenIds"]) == 2 and all(
                w["index"] >= 0 for panel in state["panels"] for w in panel["widgets"])

        time.sleep(0.6)
        wait_for(ready)

    def stop(self):
        assert self.process.poll() is None
        self.process.terminate()
        code = self.process.wait(15)
        assert code in (0, -15), code
        self.process = None

    def sample(self, label, duration=8):
        proc = Path("/proc") / str(self.process.pid)

        def ticks():
            fields = (proc / "stat").read_text().rsplit(")", 1)[1].split()
            return int(fields[11]) + int(fields[12])

        time.sleep(3)
        initial = ticks()
        start = time.monotonic()
        time.sleep(duration)
        usage = (ticks() - initial) / os.sysconf("SC_CLK_TCK") / (time.monotonic() - start)
        memory = (proc / "smaps_rollup").read_text().splitlines()
        pss = next(int(line.split()[1]) for line in memory if line.startswith("Pss:"))
        assert self.runtime._bus_pid() == self.process.pid
        print(label, "plasmashell: CPU %.2f%% of one core, PSS %.1f MiB" % (usage * 100, pss / 1024))
        return usage * 100, pss / 1024

    def command(self, argv, **kwargs):
        if Path(argv[0]).name != "systemctl":
            return subprocess.run(argv, **kwargs)
        assert argv[1] == "--user" and argv[3] == self.unit
        if argv[2] == "start":
            self.start()
        elif argv[2] == "stop":
            self.stop()
        else:
            assert argv[2] == "show"
        pid = self.process.pid if self.process else 0
        status = dict(LoadState="loaded", Type="dbus", BusName="org.kde.plasmashell",
                      CanStart="yes", CanStop="yes", RefuseManualStart="no", RefuseManualStop="no",
                      Result="success", NRestarts=0, MainPID=pid, ActiveState="active" if pid else "inactive",
                      ExecStart="{ path=/usr/bin/plasmashell ; argv[]=/usr/bin/plasmashell --no-respawn ; }")
        return subprocess.CompletedProcess(argv, 0, "\n".join(f"{k}={v}" for k, v in status.items()), "")


def compare_idle(shell):
    """Alternate paired fresh shells. Only the second panel differs between runs."""
    runtime = shell.runtime
    baseline = None
    samples = {False: [], True: []}
    previous = False
    for dock in (False, True, True, False, False, True):
        shell.start(fixture=True)
        inventory = runtime.inspect("Virtual-0")
        if baseline is None:
            baseline = inventory
            assert len(baseline["panels"]) == 1 and baseline["screenIds"] == [0, 1]
        if previous != dock:
            if dock:
                runtime._script("var p=new Panel; p.screen=screenForConnector('Virtual-1'); p.location='bottom';"
                                "p.height=88; var w=p.addWidget('org.caiodock.dock'); print(JSON.stringify({dock:w.id}));")
            else:
                target = next(panel for panel in inventory["panels"] if panel["screen"] == 1)
                assert [w["type"] for w in target["widgets"]] == ["org.caiodock.dock"]
                runtime._script("panelById(" + str(target["id"]) + ").remove(); print(JSON.stringify({ok:true}));")
            time.sleep(2)
            shell.stop()
            shell.start(fixture=True)
        inventory = runtime.inspect("Virtual-0")
        assert all(p in inventory["panels"] for p in baseline["panels"])
        assert len(inventory["panels"]) == 1 + int(dock)
        if dock:
            secondary = next(panel for panel in inventory["panels"] if panel["screen"] == 1)
            assert [w["type"] for w in secondary["widgets"]] == ["org.caiodock.dock"]
        time.sleep(5)
        samples[dock].append(shell.sample("with dock" if dock else "baseline", duration=20))
        assert runtime.inspect("Virtual-0") == inventory
        shell.stop()
        previous = dock
    pairs = [[b - a for a, b in zip(base, dock)] for base, dock in zip(samples[False], samples[True])]
    cpu, memory = (statistics.median(series) for series in zip(*pairs))
    print(json.dumps({"baseline": samples[False], "withDock": samples[True],
                      "pairedMedianDelta": [cpu, memory]}))
    # A local regression signal, not a portable hardware requirement.
    if cpu > 0.30 or memory > 65:
        print("Review idle cost against the reference in docs/validation/stable-qualification.md")


def run(shell):
    runtime = shell.runtime
    appearance = sys.argv[1:] == ["--appearance"]
    width, height, count = ("1920", "1080", "1") if appearance else ("1440", "900", "2")
    compositor = shell.spawn("kwin_wayland", "--virtual", "--width", width, "--height", height,
                             "--output-count", count, "--socket", "wayland-test")
    wait_for(lambda: Path("/run/orla/wayland-test").is_socket())
    time.sleep(0.7)
    if compositor.poll() is not None or "Found no render device" in Path(shell.log.name).read_text(errors="replace"):
        raise RuntimeError("KWin needs a working render node")
    if appearance:
        for scale in ("1", "1.5"):
            subprocess.run(["kscreen-doctor", "output.Virtual-0.scale." + scale], check=True, timeout=10)
            for style in ("Fusion", "org.kde.desktop"):
                print("Appearance", style, scale)
                subprocess.run([sys.executable, "-B", "tests/native/appearance_cycle.py", scale],
                               env=dict(os.environ, QT_QUICK_CONTROLS_STYLE=style), check=True, timeout=45)
        assert compositor.poll() is None
        return
    shell.spawn("/usr/libexec/kactivitymanagerd")
    subprocess.run(["gdbus", "wait", "--session", "--timeout", "10", "org.kde.ActivityManager"], check=True)
    subprocess.run(["kscreen-doctor", "output.Virtual-1.scale.1.5", "output.Virtual-1.position.1440,0"], check=True)
    if sys.argv[1:] == ["--notifications"]:
        from notification_cycle import exercise
        exercise(shell)
        assert compositor.poll() is None
        return
    data = Path(os.environ["XDG_DATA_HOME"])
    shutil.copytree("bar", data / "plasma/plasmoids/org.orla.bar")
    caiodock.install(caiodock.build(Path.cwd(), Path("/tmp")))
    shell.start(fresh=True)
    print("Plasma", runtime.preflight())
    store = layout.FileStore(Path(os.environ["XDG_CONFIG_HOME"]), Path(os.environ["XDG_STATE_HOME"]) / "orla/layouts")
    shell.stop()
    if sys.argv[1:] == ["--idle"]:
        compare_idle(shell)
        assert caiodock.uninstall() and compositor.poll() is None
        return
    shell.start(fixture=True)
    shell.sample("default panels")
    runtime._script("var p=new Panel; p.screen=screenForConnector('Virtual-1'); p.location='bottom';"
                    "p.height=88; var w=p.addWidget('org.caiodock.dock'); print(JSON.stringify({dock:w.id}));")
    time.sleep(2)
    shell.stop()
    shell.start(fixture=True)
    inv = runtime.inspect("Virtual-0")
    assert inv["screenIds"] == [0, 1] and len(inv["panels"]) == 2
    secondary = runtime.inspect("Virtual-1")["selectedScreen"]
    print("displays", inv["selectedScreen"], secondary)
    assert secondary["geometry"]["width"] == 960 and inv["selectedScreen"]["geometry"]["width"] == 1440
    dock = next(p for p in inv["panels"] if p["screen"] == secondary["id"])
    assert [w["type"] for w in dock["widgets"]] == ["org.caiodock.dock"]
    shell.sample("default plus dock")
    # Exercise output loss without touching the host or restarting Plasma.
    subprocess.run(["kscreen-doctor", "output.Virtual-1.disable"], check=True)
    def screen_count():
        return runtime._script("print(JSON.stringify({count:screenCount}));")["count"]

    wait_for(lambda: screen_count() == 1)
    try:
        single = runtime.inspect("Virtual-0", allow_uninitialized=True)
    except layout.LayoutError as exc:
        if exc.facts["code"] != "INVENTORY_MISMATCH":
            raise
        print("refused inventory of detached panel")
    else:
        assert single["screenIds"] == [0]
    subprocess.run(["kscreen-doctor", "output.Virtual-1.enable", "output.Virtual-1.scale.1.5",
                    "output.Virtual-1.position.1440,0"], check=True)
    wait_for(lambda: screen_count() == 2)
    wait_for(lambda: runtime.inspect("Virtual-0", allow_uninitialized=True) == inv)
    assert runtime.inspect("Virtual-1")["selectedScreen"] == secondary
    assert runtime._bus_pid() == shell.process.pid
    print("virtual output restored with original dock, scale and panel order")
    panel = next(p for p in inv["panels"] if p["screen"] == inv["selectedScreen"]["id"])
    manifest = json.loads(Path("layouts/mac-inspired-topbar.json").read_text())
    reuse = {key: next(w["id"] for w in panel["widgets"] if w["type"] == layout.MODULE_IDS[key])
             for key in ("clock", "tray")}
    manifest.update(screen={"connector": "Virtual-0"}, replacePanelIds=[panel["id"]], reuseWidgetIds=reuse)
    for update in (False, True):
        plan = layout.build_plan(manifest, inv)
        receipt = layout.apply_layout(plan, runtime, store)
        print("apply", receipt["phase"], receipt["owned"]["widgets"])
        if update:
            revision = layout.build_update_plan(receipt, runtime, store)
            receipt = layout.update_layout(revision, runtime, store)
            print("update", receipt["phase"], receipt["owned"]["widgets"])
            shell.sample("Orla bar plus dock")
        assert dock in runtime.inspect("Virtual-0")["panels"]
        assert receipt["phase"] == "COMMITTED"
        receipt = layout.disable_layout(receipt, runtime, store)
        print("disable", receipt["phase"])
        assert receipt["phase"] == "DISABLED" and runtime.inspect("Virtual-0")["panels"] == [dock]
        receipt = layout.restore_layout(receipt, runtime, store)
        print("restore", receipt["phase"])
        assert receipt["phase"] == "RESTORED" and runtime.inspect("Virtual-0") == inv
    shell.stop()
    if not caiodock.uninstall():
        raise RuntimeError("uninstall did not remove the dock")
    assert compositor.poll() is None


if __name__ == "__main__":
    if (not __debug__ or os.getuid() != 1001 or Path.home() != Path("/home/test")
            or Path.cwd() != Path("/src") or Path("/run/user").exists()
            or os.environ.get("XDG_RUNTIME_DIR") != "/run/orla" or not Path("/run/orla/fixture").is_file()):
        raise SystemExit("Use bash tests/native/run_layout_cycle.sh in the checkout")
    with open("/tmp/private-log", "w") as log:
        try:
            run(Shell(log))
        except Exception:
            print(Path(log.name).read_text(errors="replace")[-2600:])
            raise
