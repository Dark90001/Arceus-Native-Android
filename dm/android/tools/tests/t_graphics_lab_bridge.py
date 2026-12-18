#!/usr/bin/env python3
# Source-level regression checks for the Arceus -> Lumiose Graphics Lab bridge.
# These checks guard wiring and protocol invariants; they do not replace Android builds or device tests.
# Run: python3 dm/android/tools/tests/t_graphics_lab_bridge.py
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
JAVA = ROOT / "dm/android/app/java/com/nxnative"
NATIVE = ROOT / "dm/android/app/jni/android_main.c"

bridge = (JAVA / "GraphicsLabBridge.java").read_text(encoding="utf-8")
activity = (JAVA / "GameActivity.java").read_text(encoding="utf-8")
native = NATIVE.read_text(encoding="utf-8")

checks = fails = 0
def check(ok, message):
    global checks, fails
    checks += 1
    fails += not ok
    print(("✓ " if ok else "✗ ") + message)

check('new GraphicsLabBridge(this, GameActivity::nativeFrames)' in activity
      and 'graphicsLabBridge.start();' in activity,
      "GameActivity starts the bridge with the native frame counter")
check('graphicsLabBridge.close();' in activity,
      "GameActivity closes the bridge during destruction")
check('private static native long nativeFrames();' in activity
      and 'Java_com_nxnative_GameActivity_nativeFrames' in native,
      "native frame counter has a matching JNI implementation")
check('com.nxnative.pokemonlegendsza.mali.graphicslab.integration' in bridge,
      "bridge targets the Lumiose Graphics Lab provider authority")
check('call("session_start", data)' in bridge
      and 'call("session_heartbeat", data)' in bridge
      and 'call("session_end", data)' in bridge,
      "start, heartbeat and end use the versioned provider protocol")
check('HEARTBEAT_MS = 5000L' in bridge
      and 'postDelayed(this, HEARTBEAT_MS)' in bridge,
      "heartbeat is scheduled every five seconds")
check('RETRY_START_MS = 15000L' in bridge
      and 'postDelayed(this::attemptStart, RETRY_START_MS)' in bridge,
      "missing or unavailable Lab provider is retried")
check('"UNKNOWN_SESSION".equals(error)' in bridge
      and 'handler.removeCallbacks(heartbeat)' in bridge
      and 'attemptStart();' in bridge,
      "a stale session is replaced instead of remaining disconnected")
check('putLong("frame_count", frames)' in bridge
      and 'putDouble("fps", fps)' in bridge,
      "heartbeat reports presented frames and calculated FPS")
check('"memory_available_bytes"' in bridge
      and '"memory_total_bytes"' in bridge
      and '"native_heap_allocated_bytes"' in bridge
      and '"thermal_status"' in bridge,
      "heartbeat includes Android memory, native heap and thermal telemetry")
check('worker.execute(() -> sendHeartbeat(frames, fps))' in bridge
      and 'worker.shutdown();' in bridge,
      "provider calls run off the UI thread and worker shuts down on close")
check('PRESENT_TRACE' not in bridge and 'DISPATCH_TRACE' not in bridge,
      "bridge does not claim to transmit unavailable Vulkan traces")

print(f"{checks} checks, {fails} failed")
sys.exit(fails != 0)
