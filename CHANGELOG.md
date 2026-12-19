# Changelog

User-visible changes are recorded here for each published release.

## 0.3.0-beta.1 — 2026-12-19 — First public dock beta

- The dock adds an optional Downloads stack, unread badges for supported
  applications and a top island for live activities and Pomodoro completion.
- The Wayland island follows the dock panel on mixed-scale screens. Orla
  Notifications uses the system palette even when its tray icon is hidden.
- The ZIP adds explicit `update apply`, `update status` and `update rollback`
  commands. A manual package install does not create a rollback point.
- Source components include the desktop update window, Plasma 6.8.4 layout
  support, receipt version checks and a fix for duplicated search buttons
  in newly composed bars. Launcher, bar and Workspace remain experimental.
- [Installation, recovery and validation limits](docs/validation/release-0.3.0-beta.1.md).

## 0.2.11 — 2026-10-25 — Alpha prerelease

This release collects the work merged since 0.2.10 (PRs 117–139). Most of it brings the desktop closer to macOS, and all of it is optional and reversible.

- **macOS-like look in one step.** `scripts/macos_look.py apply` sets, and `restore` undoes:
  - the Orla Plasma theme: frosted top bar, popups, notifications and tooltips with KWin blur. The dock, its popups and its labels use the theme's blur when the theme is active;
  - the Orla window decoration: traffic lights on the left, centered title, rounded top corners;
  - Alt+Tab with large icons and one entry per app, and the Magic Lamp minimize effect;
  - macOS-style notifications (below) and a sparser tray, with brightness and clipboard moved to the overflow arrow;
  - the date beside the time in an Orla top-bar clock. The top bar itself is still source-only.
- **Notifications (experimental, opt-in).** The new Orla Notifications applet (`notifications/`, installed by `scripts/macos_notifications.py install`) shows Plasma's own notifications as macOS-style banners: top right, app icon on the left, newest on top, with close and actions on hover. Clicking its tray icon opens a Notification Center grouped by app, with Do Not Disturb.
  - It replaces KDE's notification applet in the tray, so popups are never doubled. The server, history, actions and Do Not Disturb stay Plasma's.
  - `restore` brings KDE's applet back. If the package is updated with `kpackagetool6`, run `macos_notifications.py install` or `apply` afterwards, because the tray drops an updated applet.
  - Inline replies and file thumbnails are not supported yet.
- **Control Center.**
  - A macOS-style module grid.
  - Power profile choice (CC2-A).
  - Wi-Fi and Bluetooth radios (CC2-B, CC2-C).
  - A Wi-Fi networks page to join (passwords through KDE's agent) and leave networks (CC2-D).
  - A paired-devices page to connect and disconnect Bluetooth devices (CC2-E).
- **Dock.**
  - An optional Trash at the end of the dock.
  - A Now Playing card: album cover, album, progress with elapsed and remaining time, and "Open <player>".
  - Shared AI quota grouped like QuotaLantern's tray menu.
  - Peripheral batteries hide disconnected devices and show device names when the exporter shares them.

**Excluded from these assets.** These remain source-only:

- the C++ launcher;
- Menu Orla, with its recent apps and Force Quit, the managed top-bar layout and therefore the menu-bar clock target;
- the Workspace composition window.

The ZIP now bundles `notifications/`, which `scripts/macos_look.py` and `scripts/macos_notifications.py` install.

**Validation.**
- Portable CI passed on the source commit.
- The macOS look, the notifications, the Control Center pages and Now Playing were exercised on one Plasma 6.7.5 Wayland session at scale 1.45, as recorded in their documents.
- Not yet qualified:
  - other distributions and multiple monitors;
  - the light scheme;
  - installing into a clean user account;
  - a real Spotify session;
  - joining networks or pairing devices beyond the recorded runs.

  See the [release validation](docs/validation/release-0.2.11.md).
- Published as [v0.2.11](https://github.com/caiolombello/orla-desktop/releases/tag/v0.2.11) at 2026-10-25 19:23:53 UTC (`prerelease=true`, `latest=false`) from merge `d363ea726a8139136a013fbc469b7a9295029014` ([PR #140](https://github.com/caiolombello/orla-desktop/pull/140); CI [40225359003](https://github.com/caiolombello/orla-desktop/actions/runs/40225359003) passed).
  - Builds of the PR and of the merge were byte-identical, and anonymous HTTP 200 downloads matched them.
  - The README install path ran with the downloaded ZIP: `doctor`, then `install` over the 0.2.10 dock. The installed files match the `.plasmoid`, and after a plasmashell restart Plasma reported the running dock as 0.2.11 with Orla Notifications still in the tray.
  - A clean-account installation remains unrun.

## 0.2.10 — 2026-10-22 — Alpha prerelease

This release collects the dock work merged since 0.2.9 (PRs 23–114).

- **Control Center.** The optional Control Center (still off by default, enabled in Widgets) now controls things directly:
  - default output volume, mute and output choice;
  - screen brightness;
  - Plasma's Do Not Disturb;
  - default microphone mute.

  Each change counts only after the system service reports it, and a missing service disables only its own card. Opening the popup never changes a setting.
- **New look.** One visual system now covers the dock, popovers and settings: a glass dock slab, glass popovers, rounded settings modules, and light/dark popup schemes that follow the system.
- **Arranging.** Reorder widgets in Widgets settings by dragging their grips (the arrow buttons remain), and reorder pinned apps by dragging them on the dock. Nothing is saved until a valid drop, and Escape cancels. The hover label is anchored to each slot, and month names follow the system language.
- **Appearance.**
  - A compact preset chooser with an opt-in preset catalog.
  - Portable appearance export/import with a reversible preview.
  - Advanced controls collapsed by default.
  - Importing a local theme file into the appearance preview.
- **Profiles and contexts.**
  - Opt-in automatic profile switching by Activity and/or virtual desktop. Off by default; a manual choice still wins.
  - An explicit virtual-desktop switcher in the Contexts tab.
  - Inline profile rename and confirmed profile removal that keeps saved references.
  - Review and removal of individual saved associations.
  - Profiles keep KDE's default application launchers.
- **Calendar.** The calendar can show KDE calendar events. It enables KDE's event plugin only while its popup is open.
- **Optional local modules and add-ons.**
  - Widgets settings explain QuotaLantern, PeriGauge and FalaTrace.
  - The bridge reads only the caches of enabled modules.
  - An experimental, opt-in add-on host can supply peripheral battery and AI quota readings from a separately installed exporter. Install, enable, disable and remove add-ons in Widgets → Add-ons. Add-ons are data files, never code.
- **Helper.** `scripts/orla.py build --output-dir DIR` writes the applet to an explicit directory.

**Excluded from these assets.** These remain source-only and are not in these assets:

- the C++ launcher (aliases, favorites, actions, managed installation and the optional search service);
- Menu Orla and its managed top-bar layout;
- the optional Workspace composition window, including its update view.

The ZIP bundles `scripts/`, but the layout helper also needs the `bar/` and `layouts/` source folders.

**Validation.**
- Portable CI passed on the source commit. Several of these features were also exercised on one Plasma 6.7.5 Wayland session at DPR 2, as recorded in their validation documents.
- Not yet qualified:
  - other distributions and multiple monitors;
  - fractional scaling;
  - installing into a clean user account;
  - real Bluetooth/Wi-Fi hardware.

  Control Center hardware coverage remains partial. See the [release validation](docs/validation/release-0.2.10.md).
- Published as [v0.2.10](https://github.com/caiolombello/orla-desktop/releases/tag/v0.2.10) at 2026-10-23 00:10:45 UTC (`prerelease=true`, `latest=false`) from merge `534011993019e91716779ebaaf5d11f14eb03169` ([PR #115](https://github.com/caiolombello/orla-desktop/pull/115); CI [39871861622](https://github.com/caiolombello/orla-desktop/actions/runs/39871861622) passed).
  - Two builds of the exact merge were byte-identical, and anonymous HTTP 200 downloads matched them.
  - The README install path was run with the downloaded ZIP: `doctor`, then `install` over an existing dock. The installed files match the `.plasmoid`, managed D-Bus services were preserved, and Plasma reported the running dock as 0.2.10.
  - A clean-account installation remains unrun.

## 0.2.9 — 2026-10-11 — Alpha prerelease

- Publish the first experimental Control Center slice: a global, default-off dock button with shared media/battery cards and three explicit KDE settings shortcuts. Independent Source review approved the focused narrow-layout/keyboard correction. Native popup/KCM, service and hardware behavior remain unqualified; CC0 is partial.
- Harden PeriGauge local-cache parsing against malformed `stale`/`hidden` flags. Independent Source/mock review approved this bounded change; real cache, service/daemon and hardware remain untested, so I1 is partial. QuotaLantern typed costs remain unsupported and FalaTrace liveness remains false.
- Integrated at Source commit `a377340b2a37555a57fc87360d45ed68c815ccda` by [PR #22](https://github.com/caiolombello/orla-desktop/pull/22), merged at 2026-10-11 06:08:09 UTC as `3c27fd01b2f3571b6d4eb71d68d8095f9b0bf85a`. Portable CI [38116955839/job 114403627560](https://github.com/caiolombello/orla-desktop/actions/runs/38116955839/job/114403627560) succeeded at 06:06:55 UTC (17 bridge tests, 5.541 s); CI did not run the CC0 QML suite or compile the C++ launcher.
- Published as [v0.2.9](https://github.com/caiolombello/orla-desktop/releases/tag/v0.2.9) at 06:08:41 UTC (`prerelease=true`, `latest=false`). Anonymous HTTP 200 checks confirmed the `.plasmoid`, ZIP and `SHA256SUMS` match the release builds; two candidate builds and one exact-commit build were identical (154 Source files, 124 ZIP entries, 38 applet entries). Installation and native admission remain UNRUN; see [validation](docs/validation/control-center-peripherals-0.2.9.md).


## Unreleased — experimental AI provider compatibility (source only)

- Add an opt-in compatibility panel to the separately built Orla Launcher source. Its fixed local detection can report recognized CLI presence/version for Codex, Claude Code and OpenCode; Ollama is presence-only, and LM Studio is checked through its `lms` CLI when available. All remain disabled; opening the panel does not spawn a client.
- A separate explicit consent action can test only the anonymous Codex protocol handshake for the recognized version. It does not authenticate, reuse sessions, submit personal context, start a model/turn/generation, or report usage. No inference or paid request is part of this slice.
- Controller/helper synthetic tests and bounded independent Source reviews passed. One bounded local run observed Codex `initialize`/`initialized`; configured namespace/network enforcement remains unobserved and native/provider readiness is not established. See the [validation record](docs/validation/ai-provider-source.md).
- Integrated in Source at `579e181a8dbe9b3cc690410cb1c0e9b0398e00db` by [PR #20](https://github.com/caiolombello/orla-desktop/pull/20), merged at 2026-10-11 05:36:17 UTC as `9d286eb2899c8e1c09b36d545eec4048745415f2`; portable CI [38115242191/job 114398735163](https://github.com/caiolombello/orla-desktop/actions/runs/38115242191/job/114398735163) passed at 05:35:40 UTC. CI ran portable Python/QML checks and generated/uploaded a CI Source ZIP artifact; it did not compile the C++/QML launcher or run CTests. There is no standalone AI release: the 0.2.9 ZIP includes only the helper `scripts/ai.py` and `tests/test_ai.py`, and still excludes the launcher C++/QML panel and bar. This packaging does not qualify an AI feature. AI chat/authentication and the selected-text workflow remain future work.

## 0.2.8 — 2026-10-11 — Alpha prerelease

- Add a fourth **Contextos** settings tab with separate Activity and virtual-desktop cards. Opening that tab is the only time the read-only native discovery Loader is active; selectors stage a choice and only explicit bind/remove actions save an association to an existing managed profile.
- Keep Activity and desktop associations in the separate empty-default `contextsJSON` setting. Stable IDs, stale-intent rejection and invalid/future raw-byte preservation avoid silent cleanup or profile/context switching. Associations do not auto-select profiles, switch KDE contexts, apply/cancel appearance previews, or change Pomodoro identity/deadline.
- The pure-core local Qt 6.12.0 run passed 11 tests in 0.201 seconds; the focused dock integration passed 12 tests and its independent adversarial rerun passed 2. Independent Source reviews approved the core and dock integration. The native adapter only observes KDE models. P2 remains partial and W1 switching is unstarted; native plugin construction, KConfig/restart and session behavior remain unqualified.
- Published as [v0.2.8](https://github.com/caiolombello/orla-desktop/releases/tag/v0.2.8) (alpha prerelease, `latest=false`) from source `9e42decd42fc4a9a705dd48e6087b17aaca51d29` (PR 18, merge `c87930bc9881523a390ca492af1e0af6dfc328ca`). CI run [38113776729](https://github.com/caiolombello/orla-desktop/actions/runs/38113776729), job 114394497503, succeeded. Anonymous HTTP 200 checks confirmed exact source-build matches for the `.plasmoid`, ZIP and `SHA256SUMS`; see the [validation record](docs/validation/contexts-0.2.8.md) for hashes. Two release-candidate builds and one exact-commit build matched (139 Source files, 113 ZIP entries, 35 applet entries). Installation remains UNRUN and native admission is false.

## 0.2.7 — 2026-10-11 — Alpha prerelease

- Add an opt-in local toast for completion of a Pomodoro focus or break period. The global Widgets setting is off by default; when enabled, the dock shows a short plain-text message in its own reserved area. KDE notifications remain independent.
- Keep the existing Pomodoro timer, deadline and owner. Invalid or unsupported profile data clears local presentation and uses the existing legacy notice path without rewriting saved profile data. The setting is global; per-profile event rules are not included.
- Published as [v0.2.7](https://github.com/caiolombello/orla-desktop/releases/tag/v0.2.7) from source commit `9ca1792ee3e9c20ad770042d2d441aa1ae6efbce` (PR 16; CI run [38111731691](https://github.com/caiolombello/orla-desktop/actions/runs/38111731691) succeeded). Anonymous downloads of the applet, ZIP and `SHA256SUMS` returned HTTP 200 and matched the exact release build; the [validation record](docs/validation/local-events-0.2.7.md) lists hashes and limits. Installation and native admission remain unverified.
- The 14-check product suite and the existing 9-pass/3-pre-existing-skip offscreen QML suite passed before the compact-boundary correction. After that change, two focused surface tests passed with zero warnings; the full product suite was not rerun. Independent review approved both corrections and additionally checked pointer/geometry behavior at 48 pixels. The synthetic package check also passed after the correction, with exact current event/config bytes and two reproducible builds. Native panel, popup, focus, screen-reader and install/upgrade behavior remain unqualified. See the [local events guide](docs/local-events.md) and [validation record](docs/validation/local-events-0.2.7.md).

## Unreleased — experimental source components

- Add optional Menu Orla (`org.orla.bar`, component version 0.1.0) for Plasma 6.7.x: an Orla icon or text-only label, bounded plain-text active application name, and explicit system/settings/configuration and capability-aware session actions. Keep the application label stable from menu opening through closure; distinguish an unnamed active application from the desktop.
- Isolate the private Plasma session adapter behind a 6.7.x guard, with source/API checks against 6.7.5. Logout, reboot and shutdown request native confirmation; successful dispatch does not prove completion.
- Ten injected mock tests passed with Fusion and KDE styles; independent review repeated ten KDE tests and approved experimental source publication. Four components compiled without errors, without native instantiation. Real dialogs/actions, panel/focus, human gestures and multi-monitor composition remain UNRUN; T1/T2/T3 are open.
- This component is excluded from the 0.2.5–0.2.9 bundles. Manual source installation is described in the [component guide](https://github.com/caiolombello/orla-desktop/blob/main/bar/README.md); no bar installer, panel preset, autostart, Control Center, Global Menu or tray is delivered.


## 0.2.6 — 2026-10-11 — Alpha prerelease

- Add a paste-only experimental `0.1-experimental` JSON theme preview in Appearance. Preview and declared metadata stay in memory; Apply saves only the current profile's normal appearance. No file import, package installation, gallery or stable theme API is included.
- Add an experimental Steam inventory CLI for explicitly supplied roots and indexed libraries. Bound KV1 parsing, filesystem access, worker time and output; report conservative presence candidates and partial/unknown states. Generate only validated URI strings, without launching them. Twenty synthetic tests and independent review passed; real Steam libraries, accounts and handlers remain untested. Obvious path-like names are neutralized, without a general anonymization promise. Dock/provider/search/favorites remain planned; S1 is partial. The 0.2.6 ZIP includes this CLI; published 0.2.5 assets remain unchanged.
- Ten selected portable Qt 6.12 theme checks passed. Independent review approved the eight implementation/test files and 879 adversarial parser cases. The broader local fixture run remains 59 PASS, one baseline TaskManager failure and three native-only SKIP; see [theme validation](docs/validation/theme-consumer-0.2.6.md).
- The optional Menu Orla and standalone launcher remain separate Source components and are excluded from this bundle. Theme file import, stable SDK, Steam dock UI and native popup qualification remain open.

## 0.2.5 — 2026-10-10 — Alpha prerelease

- Add explicit manual dock profiles: initialize Work/Personal/Games from saved preferences without switching, or create and use a custom clone. Preserve the previous flat preferences without automatic migration.
- Save pinned apps, appearance, seven known widgets' order/visibility, calendar-event visibility and current-desktop filtering per profile. Keep the global Pomodoro object/deadline during profile selection; cross-process timer resume remains unqualified.
- Organize settings into Appearance, Widgets and Profiles. Apply or cancel dirty appearance previews before creating/switching; keep Undo scoped to the current profile. Reject invalid/future profile JSON without overwriting it.
- Profile implementation review approved; 49 targeted checks passed with Fusion and KDE styles, and the recorded combined regression passed 123 tests. A private native snapshot proved KConfig Apply/Cancel/disk/restart and one owned remove/re-add cycle. Its metadata is 0.2.4 with frozen profile overlays; it does not qualify the full 0.2.5 release or popup/focus behavior. See [profile validation](docs/validation/profiles-0.2.5.md).
- Include the experimental Linux release-check CLI in the release ZIP. It compares an explicit version against official stable/beta releases with bounded anonymous requests and structured errors; it does not detect the running version or install packages. Seventeen offline tests and independent review passed; see [usage and limits](docs/updates.md).
- Source also includes an experimental standalone Qt Quick launcher using public KRunner application/calculator APIs. Three private CTests and independent review passed. It requires a separate build and remains excluded from the release; global Wayland shortcut/focus, daily use and optional installation remain open.
- P1/C1 remain partial; profile association with Activities/desktops and selection of bar/launcher/event surfaces remain planned.

## 0.2.4 — 2026-10-10 — Alpha

- Add an opt-in system battery widget (off by default), reading only UPower’s aggregate display device. Preserve valid 0%, show absent/unavailable states neutrally, and display power/charging/time only when supplied; PeriGauge peripheral readings remain separate.
- Share one native Plasma MPRIS model across the dock and media controls. Prefer Spotify initially, allow manual session selection, and show bounded plain-text track/artist metadata.
- Gate Play, Pause, Previous and Next by the selected player’s current capabilities; recover selection and focus after a player disappears.
- Battery fixtures (16 tests), media fixtures (12 tests across offscreen/Fusion/KDE styles), and private native MPRIS receiver checks passed. Independent battery, media and dock-wiring reviews have no outstanding findings. The combined regression suite passed all 96 tests.
- A read-only real UPower aggregate probe and a private two-player native MPRIS fixture passed. Real Spotify/audio, the hardware matrix and human panel interaction remain unqualified; M1/B1/C1 remain open. See [validation](docs/validation/battery-media-0.2.4.md).
- This release does not include the launcher; it remains a separate review and delivery.

## 0.2.3 — 2026-10-10 — Alpha

- Preview dock colors, opacity, spacing, corners, icon size and reduced motion; Apply saves the appearance, while Cancel, Escape or closing settings discards the preview.
- Undo the previous applied appearance once per session, or prepare restoration of earlier preferences before applying. Existing settings remain available through a separate appearance override.
- Keep settings readable independently of custom dock colors and constrain the preferences popup to the screen budget; keyboard navigation reveals scrolled fields.
- Include the experimental data-only theme validator, schema, two examples and canonical packer in the contributor bundle. It does not import/apply community theme files yet.
- Independent review and 66 local tests passed. Native panel focus/grabs, real KConfig persistence and the hardware matrix retain their own acceptance gates.

## 0.2.2 — 2026-10-10 — Alpha

- Install and upgrade the dock without optional project-integration dependencies; restore integrations by reinstalling after dependencies are available.
- Report optional D-Bus refresh failures without failing an otherwise successful dock installation; preserve settings and caches.
- Open application context menus with Menu or Shift+F10 and close with Escape.
- Make the synthetic calendar UI test flush pending layouts before inspecting event titles. Native panel popup/focus and multi-monitor qualification remain open.

## 0.2.1 — 2026-10-10 — Alpha

- Introduces the Orla Desktop name and visual identity for the existing Plasma dock.
- Publishes installation, contribution, security, and project-status guidance.
- Retains the existing Plasma package ID and D-Bus integration service for compatibility.
- The optional menu bar, launcher, system controls, notification surfaces, Spotify-specific features, system battery, Steam, automatic updates, and expanded integrations remain planned.
