# Building Arceus Native

Builds the Android app from this source tree. The APK contains the native engine and setup tools, **not** game files, keys, or copyrighted game assets. Use only your own legally obtained game dump and keys.

## Requirements

A Linux PC, or Windows with WSL (Ubuntu), with Git, curl, Python 3, a C/C++ toolchain, make, CMake and Ninja. A JDK is downloaded by the build script if one is not installed.

On Ubuntu:

```sh
sudo apt install git curl python3-venv build-essential cmake ninja-build
```

## Build the Arceus APK

From the repository root:

```sh
bash scripts/build_apk_pc.sh
```

The script defaults to Arceus Title ID `01001F5010DFA000` and writes `ArceusNative.apk` under `~/psa-build/`. To make the profile explicit:

```sh
GAME=01001F5010DFA000 bash scripts/build_apk_pc.sh
```

The first run downloads the Android NDK r27c, Android build-tools/platform, .NET 10, CPython for Android, capstone, LZ4, SPIRV-Cross, and (unless `TURNIP=0`) libadrenotools. The default build includes custom-driver support so the player can select a compatible Vulkan driver such as PanVK from the app's settings. This does not guarantee that a particular driver works on a particular phone.

The APK is signed with a local debug key created under `~/psa-build/debug.keystore`. Keep that file to install later debug builds as updates. These builds are unofficial.

## Device setup

Install the APK, then use its setup screen to select your own Arceus game dump and keys. No game content or keys are supplied by this repository or included in the build.

## Rebuilding only the native engine

After changes to the native host, graphics or Android JNI sources, rebuild the engine for Arceus:

```sh
make -C dm/android -f Makefile.host GAME=01001F5010DFA000 NDK=~/psa-build/android-ndk-r27c lib
```

Then rerun `scripts/build_apk_pc.sh` to package the updated engine and app.
