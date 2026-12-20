"""Update the installed Orla Dock from the official releases, and go back.

Trust (chosen by the maintainer on 25/10/2026): HTTPS from the official
repository on GitHub plus the SHA256SUMS published in the same release, the
same trust as the README install path. Artifacts are not signed yet.

  apply     download the newest release of the channel, verify it, keep the
            installed version as a .plasmoid, install, and go back on failure
  rollback  reinstall the version kept by the last apply
  status    installed version and the last update record
"""
from __future__ import annotations

from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile

if __package__:
    from . import caiodock, updates_contract
else:
    import caiodock, updates_contract

REPOSITORY = "caiolombello/orla-desktop"
RELEASE_HOSTS = frozenset(("github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com"))
PLASMOID_LIMIT = 8 * 1024 * 1024
SUMS_LIMIT = 4096
PENDING = ("installing", "recovery_required")


class UpdateError(Exception):
    pass


class UpdateRestored(UpdateError):
    """The attempted update failed, but this operation restored its backup."""


def data_home() -> Path:
    path = Path(os.environ.get("XDG_DATA_HOME", ""))
    return path if path.is_absolute() else Path.home() / ".local/share"


def state_dir() -> Path:
    path = Path(os.environ.get("XDG_STATE_HOME", ""))
    return (path if path.is_absolute() else Path.home() / ".local/state") / "orla" / "dock-update"


@contextmanager
def update_lock():
    folder = state_dir()
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise UpdateError("another dock update is in progress") from exc
        yield
    finally:
        os.close(fd)


def installed_dir(home: Path) -> Path:
    return home / "plasma" / "plasmoids" / caiodock.PACKAGE_ID


def installed_version(home: Path) -> str | None:
    path = installed_dir(home) / "metadata.json"
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 16384:
            return None
        plugin = json.loads(path.read_text(encoding="utf-8"))["KPlugin"]
        if plugin["Id"] != caiodock.PACKAGE_ID:
            return None
        version = plugin["Version"]
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        return None
    return version if updates_contract.parse_version(version) else None


class _ReleaseRedirects(urllib.request.HTTPRedirectHandler):
    """GitHub serves release assets through a redirect; only its HTTPS hosts are followed."""
    def redirect_request(self, request, fp, code, message, headers, url):
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme != "https" or parsed.hostname not in RELEASE_HOSTS:
            raise UpdateError("release download left the official hosts")
        return super().redirect_request(request, fp, code, message, headers, url)


def fetch(url: str, limit: int, timeout: float = 20.0) -> bytes:
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in RELEASE_HOSTS:
        raise UpdateError("not an official release URL")
    opener = urllib.request.build_opener(_ReleaseRedirects())
    try:
        with opener.open(urllib.request.Request(url, headers={"User-Agent": "orla-dock-update"}), timeout=timeout) as reply:
            data = reply.read(limit + 1)
    except UpdateError:
        raise
    except Exception as exc:  # network, TLS, HTTP: one finite error, no server text
        raise UpdateError("release download failed") from exc
    if len(data) > limit:
        raise UpdateError("release file is larger than expected")
    return data


def asset_urls(version: str) -> tuple[str, str]:
    base = f"https://github.com/{REPOSITORY}/releases/download/v{version}/"
    return base + f"orla-dock-{version}.plasmoid", base + "SHA256SUMS"


def checked_sum(sums: bytes, name: str) -> str:
    try:
        text = sums.decode("ascii")
    except UnicodeError as exc:
        raise UpdateError("invalid SHA256SUMS") from exc
    found = [line.split()[0] for line in text.splitlines()
             if re.fullmatch(r"[0-9a-f]{64}  " + re.escape(name), line)]
    if len(found) != 1:
        raise UpdateError("SHA256SUMS does not list the applet exactly once")
    return found[0]


def check_available(installed: str, channel: str) -> dict:
    """The release check, in its own process like the CLI (scripts/updates.py)."""
    script = Path(__file__).resolve().with_name("updates.py")
    try:
        result = subprocess.run([sys.executable, "-I", "-B", str(script), "check", "--installed-version", installed,
                                 "--channel", channel], capture_output=True, text=True, timeout=30)
        return updates_contract.validate_result(json.loads(result.stdout), channel, installed, result.returncode)
    except (ValueError, OSError, subprocess.TimeoutExpired, RecursionError) as exc:
        raise UpdateError("release check failed") from exc


def _plasma_ok(metadata: dict, running: tuple[int, int, int] | None) -> bool:
    minimum = str(metadata.get("X-Plasma-API-Minimum-Version") or "")
    match = re.fullmatch(r"(\d+)\.(\d+)", minimum)
    if not match:
        return False
    return running is not None and running[:2] >= (int(match.group(1)), int(match.group(2)))


def _installed_files(root: Path) -> dict[str, Path]:
    # rglob can suppress errors on unreadable subtrees. A partial inventory is
    # neither a usable rollback copy nor proof of a successful installation.
    files = {}
    pending = [root]
    try:
        while pending:
            folder = pending.pop()
            if not stat.S_ISDIR(folder.lstat().st_mode):
                raise UpdateError("invalid installed dock directory")
            for path in folder.iterdir():
                mode = path.lstat().st_mode
                if stat.S_ISDIR(mode):
                    pending.append(path)
                elif not stat.S_ISREG(mode):
                    raise UpdateError("unexpected link or special file in installed dock")
                elif path.parent.name != "__pycache__" or path.suffix != ".pyc":
                    files[path.relative_to(root).as_posix()] = path
    except OSError as exc:
        raise UpdateError("could not inspect the complete installed dock") from exc
    return files


def _publish(temporary: Path, target: Path) -> None:
    # Commit the backup and recovery marker before allowing KPackage to run.
    with temporary.open("rb") as stream:
        os.fsync(stream.fileno())
    temporary.replace(target)
    fd = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def keep_installed(home: Path, target: Path) -> Path:
    """The installed package as a .plasmoid, so a later install can bring it back."""
    source = installed_dir(home)
    files = _installed_files(source)
    if not files:
        raise UpdateError("installed dock not found")
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.parent.is_symlink():
        raise UpdateError("invalid backup directory")
    with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
        temporary = Path(scratch) / target.name
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED, strict_timestamps=False) as archive:
            for name, path in sorted(files.items()):
                archive.write(path, name)
        metadata, _ = caiodock._archive_metadata(temporary)
        if target.name != f"orla-dock-{metadata['KPlugin']['Version']}.plasmoid":
            raise UpdateError("installed dock changed during backup")
        _publish(temporary, target)
    return target


def _record(record: dict) -> None:
    folder = state_dir()
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        temporary = Path(scratch) / "state.json"
        temporary.write_text(json.dumps(record, sort_keys=True) + "\n", encoding="utf-8")
        _publish(temporary, folder / "state.json")


def read_record() -> dict | None:
    path = state_dir() / "state.json"
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > 16384:
            raise UpdateError("invalid dock update record")
        record = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError, RecursionError) as exc:
        raise UpdateError("invalid dock update record") from exc
    if (not isinstance(record, dict) or record.get("phase") not in (*PENDING, "applied", "rolled_back")
            or not all(updates_contract.parse_version(record.get(key)) for key in ("from", "to"))):
        raise UpdateError("invalid dock update record")
    return record


def _digest(package: Path) -> str:
    digest = hashlib.sha256()
    with package.open("rb") as stream:
        for block in iter(lambda: stream.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def _install_verified(package, home, installer, version):
    installer(package, home)
    if installed_version(home) != version:
        raise UpdateError("unexpected installed version")
    files = _installed_files(installed_dir(home))
    with zipfile.ZipFile(package) as archive:
        expected = [entry.filename for entry in archive.infolist() if not entry.is_dir()]
        if len(files) != len(expected) or files.keys() != set(expected):
            raise UpdateError("installed dock file list differs from the package")
        for entry in archive.infolist():
            if entry.is_dir():
                continue
            path = files[entry.filename]
            if (path.is_symlink() or not path.is_file() or path.stat().st_size != entry.file_size
                    or path.read_bytes() != archive.read(entry)):
                raise UpdateError("installed dock differs from the package")


def _restore(record, home, installer, reason):
    kept = state_dir() / "kept" / f"orla-dock-{record['from']}.plasmoid"
    if record.get("kept") != str(kept) or kept.parent.is_symlink() or kept.is_symlink() or not kept.is_file():
        raise UpdateError("the kept version is missing")
    if "keptSha256" in record and _digest(kept) != record["keptSha256"]:
        raise UpdateError("the kept package changed")
    try:
        metadata, _ = caiodock._archive_metadata(kept)
    except caiodock.PackageError as exc:
        raise UpdateError("invalid kept package") from exc
    if metadata["KPlugin"]["Version"] != record["from"]:
        raise UpdateError("unexpected backup version")
    record.update(phase="recovery_required", reason=reason, at=int(time.time()))
    _record(record)
    try:
        _install_verified(kept, home, installer, record["from"])
    except Exception as exc:
        raise UpdateError("could not restore the previous dock") from exc
    record.update(phase="rolled_back")
    _record(record)


@update_lock()
def apply(channel: str = "beta", *, home: Path | None = None, check=check_available, fetcher=fetch,
          installer=caiodock.install, plasma=caiodock._plasma_version,
          expected_installed=None, expected_target=None) -> dict:
    previous = read_record()
    if previous and previous["phase"] in PENDING:
        raise UpdateError("unfinished update; run `orla.py update rollback` first")
    home = home or data_home()
    current = installed_version(home)
    if current is None:
        raise UpdateError("the dock is not installed for this user; install it from a release first")
    if expected_installed is not None and expected_installed != current:
        raise UpdateError("installed version changed; check again")
    found = check(current, channel)
    if found.get("status") not in ("update_available", "up_to_date", "no_release"):
        raise UpdateError("release check failed")
    if found.get("status") != "update_available":
        return {"status": found.get("status"), "installed": current}
    version = str(found.get("available_version") or "")
    if expected_target is not None and expected_target != version:
        raise UpdateError("available release changed; check again")
    parsed = updates_contract.parse_version(version)
    if not parsed or updates_contract.compare_versions(parsed, updates_contract.parse_version(current)) <= 0:
        raise UpdateError("release check returned an invalid version")
    plasmoid_url, sums_url = asset_urls(version)
    expected = checked_sum(fetcher(sums_url, SUMS_LIMIT), f"orla-dock-{version}.plasmoid")
    data = fetcher(plasmoid_url, PLASMOID_LIMIT)
    if hashlib.sha256(data).hexdigest() != expected:
        raise UpdateError("the downloaded applet does not match SHA256SUMS")
    folder = state_dir()
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        package = Path(scratch) / f"orla-dock-{version}.plasmoid"
        package.write_bytes(data)
        try:
            metadata, _ = caiodock._archive_metadata(package)
        except caiodock.PackageError as exc:
            raise UpdateError("the release applet is invalid") from exc
        if metadata["KPlugin"]["Version"] != version:
            raise UpdateError("the applet's version differs from the release")
        if not _plasma_ok(metadata, plasma()):
            raise UpdateError("this Plasma is older than the release requires")
        if installed_version(home) != current:
            raise UpdateError("installed version changed during download")
        kept = keep_installed(home, folder / "kept" / f"orla-dock-{current}.plasmoid")
        record = {"phase": "installing", "from": current, "to": version, "kept": str(kept),
                  "channel": channel, "at": int(time.time()), "keptSha256": _digest(kept)}
        _record(record)
        try:
            _install_verified(package, home, installer, version)
        except Exception as exc:
            try:
                _restore(record, home, installer, "install_failed")
            except Exception:
                record.update(phase="recovery_required", reason="install_failed")
                _record(record)
                raise UpdateError("update failed; run `orla.py update rollback`") from exc
            raise UpdateRestored("update failed; previous version restored") from exc
    record.update(phase="applied")
    _record(record)
    return {"status": "updated", "from": current, "to": version}


@update_lock()
def rollback(*, home: Path | None = None, installer=caiodock.install, expected_target=None) -> dict:
    home = home or data_home()
    record = read_record()
    if not record or record["phase"] == "rolled_back":
        raise UpdateError("no kept version to go back to")
    if expected_target is not None and expected_target != record["from"]:
        raise UpdateError("backup version changed; check again")
    current = installed_version(home)
    if current != record["to"] and (record["phase"] == "applied" or current not in (None, record["from"])):
        raise UpdateError("installed dock no longer matches this update")
    _restore(record, home, installer, "requested")
    return {"status": "rolled_back", "installed": record["from"]}


def status(*, home: Path | None = None) -> dict:
    return {"installed": installed_version(home or data_home()), "record": read_record()}
