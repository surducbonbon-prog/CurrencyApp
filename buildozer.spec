name: Build Android APK
on:
  workflow_dispatch:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  build:
    runs-on: ubuntu-24.04
    timeout-minutes: 120
    env:
      BUILD_IMAGE: ghcr.io/kivy/buildozer@sha256:336e5ceb9a94fa317f34df980ea8d6d1c1ec8cbf9077d4188993641ef1210491
    steps:
      - uses: actions/checkout@v4
      - name: Prepare
        run: |
          sudo rm -rf /usr/share/dotnet /usr/local/lib/android /opt/ghc
          mkdir -p work cache
          cp main.py buildozer.spec work/
          python3 -m py_compile main.py
          python3 - <<'PY'
          import configparser
          from pathlib import Path
          p = Path("work/buildozer.spec")
          c = configparser.ConfigParser(interpolation=None)
          c.read(p, encoding="utf-8")
          c["app"].update({
              "p4a.branch": "develop",
              "android.api": "36",
              "android.ndk": "29",
              "android.minapi": "24",
              "android.ndk_api": "24",
              "android.archs": "arm64-v8a, armeabi-v7a",
              "android.accept_sdk_license": "True",
              "requirements": "python3,kivy,openssl"
          })
          c["buildozer"]["warn_on_root"] = "0"
          with p.open("w", encoding="utf-8") as f:
              c.write(f)
          PY
          chmod -R a+rwX work cache
          docker pull "$BUILD_IMAGE"
      - name: Build APK
        run: |
          set -o pipefail
          docker run --rm \
            -v "$PWD/cache:/home/user/.buildozer" \
            -v "$PWD/work:/home/user/hostcwd" \
            "$BUILD_IMAGE" android debug 2>&1 | tee build.log
      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: Currency-Android
          path: work/bin/*.apk
          if-no-files-found: error
      - name: Save build report
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: Build-report
          path: |
            build.log
            work/buildozer.spec
          if-no-files-found: ignore
