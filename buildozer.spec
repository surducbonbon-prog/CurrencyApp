[app]
title = Currency Exchange
package.name = currencyexchange
package.domain = org.personal
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy,openssl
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

[buildozer]
log_level = 2
warn_on_root = 0
