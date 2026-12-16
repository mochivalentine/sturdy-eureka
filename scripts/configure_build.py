#!/usr/bin/env python3
"""Validate and adapt known RF Gradle configuration; fail if it drifts."""
import re
import sys
from pathlib import Path
root = Path(sys.argv[1])
repo = sys.argv[2]
if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
    raise SystemExit("Invalid GitHub repository name")
android = root / "src/android"
gradle = android / "app/build.gradle.kts"
s = gradle.read_text()
def exactly(pattern, data):
    hits = re.findall(pattern, data, re.M)
    if len(hits) != 1:
        raise SystemExit(f"Cannot determine build dependency from {pattern}: {hits}")
    return hits[0]
platform = exactly(r'^\s*compileSdkVersion\s*=\s*"(android-[\d.]+)"', s)
ndk = exactly(r'^\s*ndkVersion\s*=\s*"([\d.]+)"', s)
agp = exactly(r'id\("com.android.application"\) version "([\d.]+)"',
              (android / "build.gradle.kts").read_text())
# The pinned upstream CI explicitly installs the required CMake version.
cmake = exactly(r'sdkmanager\s+"cmake;([\d.]+)"', (root / ".github/workflows/build.yml").read_text())
if platform == "android-37":
    platform = "android-37.0"  # SDK package identifier; leave compileSdkVersion unchanged.
old = 'val abiFilter = listOf("arm64-v8a", "x86_64")'
if s.count(old) != 1:
    raise SystemExit("Unexpected ABI config; refusing to change it")
gradle.write_text(s.replace(old,'val abiFilter = listOf("arm64-v8a")'))
# Prevent the optional in-app updater from offering an incompatible official APK.
updater = android / "app/src/main/java/org/citra/citra_emu/features/updatechecker/UpdateChecker.kt"
u = updater.read_text()
old = 'private const val REPOSITORY = "rfandango/azahar-rf"'
if u.count(old) != 1:
    raise SystemExit("Upstream update checker changed; manual review required")
updater.write_text(u.replace(old, f'private const val REPOSITORY = "{repo}"'))
settings = android / "settings.gradle.kts"
s = settings.read_text()
old = """pluginManagement {
    repositories {
        gradlePluginPortal()
        google()
        mavenCentral()
    }
}"""
new = """pluginManagement {
    resolutionStrategy {
        eachPlugin {
            if (requested.id.id in setOf("com.android.application", "com.android.library")) {
                requested.version?.let { version ->
                    useModule("com.android.tools.build:gradle:$version")
                }
            }
        }
    }
    repositories {
        google()
        mavenCentral {
            content {
                excludeGroupByRegex("com[.]android([.].*)?")
                excludeGroupByRegex("androidx([.].*)?")
            }
        }
        gradlePluginPortal {
            content {
                excludeGroupByRegex("com[.]android([.].*)?")
                excludeGroupByRegex("androidx([.].*)?")
            }
        }
    }
}"""
if s.count(old) != 1:
    raise SystemExit("Gradle plugin repository configuration changed; manual review required")
settings.write_text(s.replace(old, new))
print(f"SDK_PLATFORM={platform}\nNDK_VERSION={ndk}\nCMAKE_VERSION={cmake}\nAGP_VERSION={agp}\nBUILD_TOOLS=35.0.0")
