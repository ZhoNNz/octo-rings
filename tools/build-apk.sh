#!/usr/bin/env bash
# Octo Rings Android: copies the web game into the app and builds it with Gradle
# (AdMob rewarded ads + energy notifications need the Google libraries).
# Outputs build/octo-rings.apk (to install) and build/octo-rings.aab (for Google Play).
# Needs: Android SDK, Gradle 8.9+, KEYSTORE and KS_PASS in the environment.
set -euo pipefail
OUT=build
mkdir -p "$OUT/www"
find "$OUT/www" -mindepth 1 -delete
cp index.html manifest.webmanifest icon-512.png icon-192.png icon-180.png "$OUT/www/"
cp -r assets "$OUT/www/"
gradle -p android --no-daemon assembleRelease bundleRelease
cp android/app/build/outputs/apk/release/app-release.apk "$OUT/octo-rings.apk"
cp android/app/build/outputs/bundle/release/app-release.aab "$OUT/octo-rings.aab"
ls -la "$OUT/octo-rings.apk" "$OUT/octo-rings.aab"
