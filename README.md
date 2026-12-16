# Azahar RF: native PNG bottom border + automatic Obtainium updates

Base: rfandango/azahar-rf tag **333d9c782**, exact commit
`333d9c782c050c277356716372e640d0a415efd4`. ARM64 (AYN Thor).

## One-time setup

1. Extract this ZIP. Put its contents at the ROOT of your GitHub build repository (e.g. your existing `mochivalentine/sturdy-eureka`). Keep the directory names as shown. Do not put the whole extracted folder inside the repository:
   - `.github/workflows/azahar-border-autobuild.yml`
   - `border.patch`
   - `scripts/choose_release.py`
   - `scripts/configure_build.py`
   - `scripts/preserve_official_assets.py`
   Commit them to the default branch. Old pacing/FG patches are not used by this workflow.
2. In repository Settings → Secrets and variables → Actions, confirm the repository secret
   `AZAHAR_KEYSTORE_B64` exists. This is the same secret format as the prior audited RF workflow
   (a base64-encoded keystore, alias `androiddebugkey`, store and key password `android`).
   **If this key already exists, reuse it. Do not rotate it.** Never commit a keystore or its base64 text.
   If none exists, create a private key once on a machine with JDK/keytool:
   ```powershell
   keytool -genkeypair -keystore azahar-border.jks -storetype JKS -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 -storepass android -keypass android -dname "CN=Azahar RF Border"
   [Convert]::ToBase64String([IO.File]::ReadAllBytes((Resolve-Path .\azahar-border.jks))) | Set-Clipboard
   ```
   Paste the clipboard into the repo secret value, save it, and keep the original key file backed up securely. The key is randomly generated; the password is a compatibility setting, not a replacement for protecting the private key.
3. Go to Actions → **Azahar RF PNG border - automatic releases** → Run workflow.
   Enter `333d9c782` for the first build (or leave blank for the newest stable RF release).
   A successful build publishes an actual GitHub Release, not just an Actions artifact.
   GitHub Actions must be enabled and allowed to create releases in this repository.
4. Wait for the first release named `333d9c782-border-r1-vanilla`. The APK is
   `azahar-rf-border-arm64.apk`. The build-info.json release asset records the APK hash,
   signing certificate hash, package, versionCode and exact upstream commit.

## Obtainium

- Add the URL of YOUR GitHub build repository, e.g. `https://github.com/mochivalentine/sturdy-eureka`, not the upstream RF repo.
- Source: GitHub; keep release sorting by date; exclude prereleases.
- If using an existing repo with unrelated releases, set release title filter:
  `^[0-9a-f]{9}-border-r[0-9]+-vanilla$`.
- APK filter: `^azahar-rf-border-arm64\.apk$`.
- The APK versionName matches the GitHub release title/tag. Optional if Obtainium has trouble with hash-based names: Release Date as Version.
- A public release repository is simplest. For a private repo configure Obtainium with a GitHub token that has read access, if supported by your Obtainium version.
- If installed stock RF is signed by RF's own key, Android cannot install this custom APK over it. Export/back up your game saves, settings and other app data before removing the stock build. A matching previous custom certificate allows in-place installation; otherwise one migration is needed. Every later custom release uses the same package and key; the workflow checks certificate continuity and monotonic versionCode.
- Enable Obtainium's background updates if desired. Installation prompts depend on the OS/installer permissions.

## Use the border

Azahar RF → Settings → Layout → Bottom Screen Border (PNG) → choose your file.
Restart the game. Remove Bottom Screen Border clears it. This is a global setting.
The image is copied into app-private storage and survives app restarts and in-place upgrades.
The PNG may be either a full lower-panel canvas or a strip image. The app selects the closer aspect ratio; it clips all drawing strictly to the unused region beneath the actual native bottom screen. It never covers the gameplay area intentionally.
PNG limit: 32 MiB / 16 megapixels. A hidden virtual display, top-only or multi-screen secondary layout, 3D stereo mode and rotated layout do not show the border.
The existing SurfaceView size, native layout, touch handling and rendering remain unchanged. The low-frequency geometry read uses a nonblocking lock and published atomic layout snapshot; no extra emulator draw passes.

## Automation

The default branch workflow polls stable upstream APK releases every 3 hours (GitHub scheduled jobs may be delayed). The latest stable release is selected; intermediate releases published between polls may be skipped. Releases for GPU drivers and prereleases are excluded.
It checks out the exact tag, applies the border patch only if it fits, detects SDK/NDK/CMake settings, retains the matching official ARM64 shader runtime and bundled GPU driver, and builds with the persistent signing key. The official APK hash, APK identity, signature, versionCode and injected asset hashes are verified before publishing.
The internal updater is redirected to the build repository to avoid offering the incompatible official APK.
The workflow never overwrites a published release. If a source change breaks the patch or verification fails, no update is published. The currently installed APK and its data remain untouched. A source change might require a patch refresh; increment BORDER_REVISION if publishing a revised patch for the same upstream release.
Every release includes the exact patch, scripts, and upstream commit information.

## Verification and remaining limitations

- Tested against a clean clone of the exact 333d9c782 commit: git apply --check, actual apply and git diff --check succeeded.
- Inspected matching official APK and verified SHA-256 against GitHub release metadata. Tested extracting and verifying its ARM64 librashader, libc++ and Turnip driver against the real APK.
- Tested Gradle configuration parsing and validated the workflow YAML and bash syntax.
- No Android SDK/NDK is installed in the preparation environment. The full APK has NOT been compiled or tested on the Thor. The first GitHub Action run is the real compiler/package verification; real-device border/touch behavior needs validation.
- The repository has not been modified or deployed from this environment. Upload/commit the files once as above.
