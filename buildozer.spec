[app]
title = Money Mood
icon.filename = icon.png
package.name = currencyexchange
package.domain = org.personal
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 2.3
requirements = python3,kivy,openssl,certifi,pyjnius
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
p4a.branch = develop
android.api = 36
android.ndk = 29
android.minapi = 24
android.ndk_api = 24
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.skip_update = True

[buildozer]
log_level = 2
warn_on_root = 0
