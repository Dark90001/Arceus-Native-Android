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
2. **Per-game storage and exports: pending.** The current provider stores a shared session database with Title ID/package columns; Lab still needs dedicated per-game report folders or databases and per-game views, as requested for the ecosystem.
3. Add diagnostics for renderer/driver identity, memory pressure, thermal state, shader/cache events, and user-supplied frame captures. Present/dispatch traces are not yet sent by this bridge. Do not claim automated visual anomaly detection until image analysis is implemented and validated.
4. Validate every touch action against the game's actual HUD/menu and the current main-build profile. Include field movement, camera, A/B/X/Y, L/R, ZL/ZR, D-pad, +/−, menu, Satchel, map, ride switching, throwing, and menu selection.
5. Add tests for session lifecycle, game isolation, missing Lab, Lab unavailable, and crash/restart recovery.
6. Build a debug APK and run device validation before publishing any APK or declaring the integration complete.
7. Update the installed Lumiose Graphics Lab to a build that includes LabIntegrationProvider (the current Lab source branch contains it) before on-device session validation.

## Validation status

- Repository fork and `main` branch confirmed.
- Working branch created from `main`.
- Source files and Mali-G615 reference profile inspected.
- No source changes to the engine or controls in this audit commit.
- Added `GraphicsLabBridge.java`: best-effort `ContentResolver.call()` session client, asynchronous worker, automatic retry, 5-second FPS heartbeat, and session close. Lab unavailability does not block gameplay.
- Connected `GameActivity` to start the Arceus session after the game activity is ready and close it on activity destruction.
- Updated the APK manifest template with one consolidated `<queries>` block that declares the Lab ContentProvider authority (and preserves any setup-source package queries), required for reliable provider discovery under Android package visibility rules.
- The bridge uses the existing Lab protocol authority and sends the Arceus Title ID from `GameSettings.game()`; Lab identifies the caller by its signing certificate and stores sessions by package and Title ID. This is logical game separation; dedicated per-game export folders/database files still need implementation in Lab.
- Native PRESENT_TRACE / DISPATCH_TRACE transfer is not enabled in this Arceus change; only session metadata and FPS/frame-count heartbeats are sent.
- APK build, Java/native compilation, provider round-trip, and physical-device validation are still pending.
