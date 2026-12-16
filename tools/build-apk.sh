#!/usr/bin/env bash
# Octo Rings APK: Gradle'sız, Android build-tools ile doğrudan derleme.
set -euo pipefail
SDK="${ANDROID_HOME:-$ANDROID_SDK_ROOT}"
BT="$SDK/build-tools/$(ls "$SDK/build-tools" | sort -V | tail -1)"
PLAT="$SDK/platforms/$(ls "$SDK/platforms" | sort -V | tail -1)/android.jar"
echo "build-tools: $BT"; echo "platform: $PLAT"
OUT=build; rm -rf "$OUT"; mkdir -p "$OUT/www" "$OUT/gen" "$OUT/classes" "$OUT/dex"
cp index.html manifest.webmanifest icon-512.png icon-192.png icon-180.png "$OUT/www/"; cp -r assets "$OUT/www/"
"$BT/aapt2" compile --dir android/res -o "$OUT/res.zip"
"$BT/aapt2" link -o "$OUT/base.apk" -I "$PLAT" --manifest android/AndroidManifest.xml \
  -A "$OUT/www" --java "$OUT/gen" "$OUT/res.zip" --min-sdk-version 24 --target-sdk-version 34 \
  --version-code "${VERSION_CODE:-1}" --version-name "${VERSION_NAME:-1.0}"
javac -source 11 -target 11 -nowarn -cp "$PLAT" -d "$OUT/classes" $(find "$OUT/gen" android/src -name '*.java')
"$BT/d8" --release --lib "$PLAT" --min-api 24 --output "$OUT/dex" $(find "$OUT/classes" -name '*.class')
(cd "$OUT/dex" && zip -q -j ../base.apk classes.dex)
"$BT/zipalign" -f -p 4 "$OUT/base.apk" "$OUT/aligned.apk"
"$BT/apksigner" sign --ks "$KEYSTORE" --ks-pass env:KS_PASS --ks-key-alias octo --out "$OUT/octo-rings.apk" "$OUT/aligned.apk"
"$BT/apksigner" verify "$OUT/octo-rings.apk"
ls -la "$OUT/octo-rings.apk"
