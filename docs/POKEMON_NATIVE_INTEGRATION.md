# Pokémon Native integration audit — Legends: Arceus

Date: 2026-12-18
Working branch: `integration/arceus-lumiose-lab`
Base: `main`

## Scope and preservation rules

- Preserve the upstream Arceus Native engine and its GPL-3.0-or-later licensing.
- Do not copy game content, keys, shaders, or copyrighted assets into this repository.
- Keep Arceus diagnostics and session records isolated under an Arceus-specific identity; never mix them with Z-A, Galar, Paldea, or global Lab records.
- Do not change Vulkan defaults or graphics quality until device evidence supports the change. Stability is the priority.

## Findings verified in source

### Native engine and controls

- `dm/android/app/jni/android_main.c` owns native input routing, lifecycle, settings bridge, performance data and Vulkan-host integration.
- `dm/android/app/jni/touch_ui.c` already defines the touch controls and routes them to the game's controller state.
- Arceus-specific touch behavior is enabled through the game profile: field gestures, edge-run, ride swipe, ZL/ZR aiming and throwing, Satchel/map HUD interactions, and contextual controls.
- `dm/android/app/jni/touch_menu.c` already implements touch selection for Arceus menus by reading the game's UI panes and moving the native menu cursor. It contains build-specific guards and throttled scans to avoid scanning during loading.
- `dm/android/app/java/com/nxnative/GameActivity.java` handles controller visibility, performance overlay, clean screenshot capture and Android activity lifecycle.
- `dm/android/app/java/com/nxnative/GameMenu.java` contains the in-game settings UI and touch-layout/test entry points.
- Therefore, the existing Arceus buttons are not blank placeholders. Do not duplicate or replace them before validating the current mapping on-device.

### Mali-G615 reference

- The repository contains `dm/gfx/tests/simdev/profiles/mali-g615-mc6-r44p1.json`, a Vulkan capability profile for Mali-G615 MC6 / Arm r44p1.
- This is a simulation/reference profile, not proof of runtime compatibility on the user's Infinix device. Real-device Vulkan enumeration, driver identity, rendering and frame-time tests remain required.
- README compatibility notes say Mali was not validated by the upstream maintainer; treat PanVK and the system driver as separate test configurations, not assumed fixes.

## Integration work remaining

1. **Session contract and bridge: implemented in this branch.** Reuses the existing version-1 Lab protocol, with Arceus Title ID and package/build metadata.
2. **Per-game storage and exports: implemented in the Lab branch, pending build/device validation.** Completed Native sessions export independent JSON files under `Download/Lumiose Graphics Lab/Games/<Game>_<TitleID>/`. Lab retains up to 20 sessions per game/Title ID and port package, and stale sessions are marked `INTERRUPTED` and exported when the provider starts or the Lab history is opened after 30 seconds without a heartbeat. The internal SQLite database remains shared for compatibility; per-game isolation is enforced in retention and exported report paths.
3. Add diagnostics for renderer/driver identity, memory pressure, thermal state, shader/cache events, and user-supplied frame captures. Present/dispatch traces are not yet sent by this bridge. Do not claim automated visual anomaly detection until image analysis is implemented and validated.
4. Validate every touch action against the game's actual HUD/menu and the current main-build profile. Include field movement, camera, A/B/X/Y, L/R, ZL/ZR, D-pad, +/−, menu, Satchel, map, ride switching, throwing, and menu selection.
5. **Source-contract regression checks added** in `dm/android/tools/tests/t_graphics_lab_bridge.py` for Activity/JNI wiring, provider methods, heartbeat cadence, retry, stale-session recovery, telemetry, and background execution. Android lifecycle/provider round-trip tests, game-isolation tests, and crash/restart tests remain pending.
6. Build a debug APK and run device validation before publishing any APK or declaring the integration complete.
7. Update the installed Lumiose Graphics Lab to a build that includes LabIntegrationProvider (the current Lab source branch contains it) before on-device session validation.

## Validation status

- Repository fork and `main` branch confirmed.
- Working branch created from `main`.
- Source files and Mali-G615 reference profile inspected.
- No source changes to the engine or controls in this audit commit.
- Added `GraphicsLabBridge.java`: best-effort `ContentResolver.call()` session client, asynchronous worker, automatic retry, 5-second FPS heartbeat, lightweight Android memory/thermal telemetry, stale-session reconnection, and session close. Lab unavailability does not block gameplay.
- Connected `GameActivity` to start the Arceus session after the game activity is ready and close it on activity destruction.
- Updated the APK manifest template with one consolidated `<queries>` block that declares the Lab ContentProvider authority (and preserves any setup-source package queries), required for reliable provider discovery under Android package visibility rules.
- The bridge uses the existing Lab protocol authority and sends the Arceus Title ID from `GameSettings.game()`; Lab identifies the caller by its signing certificate and stores sessions by package and Title ID. The Lab branch now exports each session to a separate per-game folder and retains records per game; the internal SQLite database remains shared.
- Native PRESENT_TRACE / DISPATCH_TRACE transfer is not enabled in this Arceus change. Heartbeats include frame count, FPS, system-available memory, native heap allocation, and Android thermal status when supported; these are public Android process/device metrics, not GPU VRAM measurements.
- Corrected the fork's build default to Arceus Title ID `01001F5010DFA000`; the inherited script previously defaulted to Galar, which could silently build the wrong game when invoked without `GAME`. Rewrote `docs/BUILDING.md` with Arceus-specific instructions and output path. This is a source/documentation correction only; no build has been run.
- Added the source-contract regression script `dm/android/tools/tests/t_graphics_lab_bridge.py`; it has not yet been executed in this environment. APK build, Java/native compilation, provider round-trip, Android lifecycle tests, and physical-device validation are still pending. GitHub Actions runs triggered by the Lab commits terminated before any job steps or runner assignment, so they do not provide a compile result.
