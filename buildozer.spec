[app]

# Application
title = PC Builder
package.name = pc_builder
package.domain = ru.pcbuilder.app
version = 0.1

# Source
source.dir = ./frontend
source.include_exts = py,kv,png,jpg,jpeg,atlas,json,ttf,otf
source.exclude_dirs = __pycache__,tests,.git,bin,.venv,.mac-venv,.buildozer-venv,data,backend

# Python and dependencies
requirements = python3==3.14.2,hostpython3==3.14.2,kivy==2.3.2,kivymd==2.0.0,requests,materialyoucolor==3.0.3,materialshapes,pycairo,pillow,exceptiongroup,asyncgui,asynckivy,android

# Application resources
presplash.filename = ./data/assets/presplash.png
icon.filename = ./data/assets/icon.png

# Interface
orientation = portrait
fullscreen = 0

# Android permissions
android.permissions = INTERNET

# Android SDK
android.api = 36
android.minapi = 24

# Android NDK
android.ndk = 28c
android.ndk_api = 24

# Architecture
android.archs = arm64-v8a

# Android application settings
android.allow_backup = True

# Build artifacts
android.debug_artifact = apk
android.release_artifact = aab

# python-for-android
p4a.branch = develop
p4a.bootstrap = sdl2
