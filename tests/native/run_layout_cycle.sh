#!/bin/bash
# Run from the checkout. No host home, session bus, displays or network.
set -euo pipefail
cd "$(dirname "$0")/../.."
if [[ ! -r /dev/dri/renderD128 || ! -w /dev/dri/renderD128 ]]; then
  echo "SKIP: optional Wayland qualification needs an accessible render node" >&2
  exit 77
fi
case "$*" in
  ""|--notifications|--appearance) timeout_seconds=240 ;;
  --idle) timeout_seconds=360 ;;
  *) echo "Usage: $0 [--notifications|--appearance|--idle]" >&2; exit 2 ;;
esac
exec 3<<<"test:x:1001:1001:Test:/home/test:/bin/bash"
exec timeout "$timeout_seconds" bwrap --unshare-all --die-with-parent --new-session --uid 1001 --gid 1001 \
  --ro-bind /usr /usr --tmpfs /usr/share/dbus-1/services --symlink usr/lib64 /lib64 --symlink usr/lib /lib --symlink usr/bin /bin \
  --ro-bind /etc /etc --ro-bind-data 3 /etc/passwd --dev /dev --dev-bind /dev/dri/renderD128 /dev/dri/renderD128 --ro-bind /sys /sys --proc /proc --tmpfs /tmp --tmpfs /run --tmpfs /home --dir /var/tmp \
  --ro-bind notifications /src/notifications --ro-bind scripts /src/scripts --ro-bind package /src/package --ro-bind bar /src/bar \
  --ro-bind LICENSE /src/LICENSE --ro-bind layouts /src/layouts --ro-bind tests /src/tests \
  --chdir /src --clearenv --setenv PATH /usr/bin --setenv LANG C.UTF-8 --setenv HOME /home/test \
  --setenv XDG_RUNTIME_DIR /run/orla --setenv XDG_CONFIG_HOME /home/test/.config \
  --setenv XDG_DATA_HOME /home/test/.local/share --setenv XDG_STATE_HOME /home/test/.local/state \
  --setenv XDG_SESSION_TYPE wayland --setenv XDG_CURRENT_DESKTOP KDE --setenv KDE_SESSION_VERSION 6 \
  --setenv QT_FORCE_STDERR_LOGGING 1 --setenv QT_QUICK_BACKEND software --setenv PYTHONPATH /src \
  --setenv WAYLAND_DISPLAY wayland-test --setenv QT_QPA_PLATFORM wayland --setenv PYTHONDONTWRITEBYTECODE 1 \
  /bin/bash -ec '
    mkdir -p -m700 "$XDG_RUNTIME_DIR" "$HOME" "$XDG_CONFIG_HOME" "$XDG_DATA_HOME" "$XDG_STATE_HOME"
    touch "$XDG_RUNTIME_DIR/fixture"
    exec dbus-run-session -- python3 -Bu tests/native/layout_cycle.py "$@"
  ' orla "$@"
