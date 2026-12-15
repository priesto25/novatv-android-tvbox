[app]
android.sdk_path = /usr/local/lib/android/sdk
android.skip_update = True
android.accept_sdk_license = True
title = NovaTV Stream
package.name = youtube
package.domain = yilmaz.giller
source.dir = .
source.include_exts = py,png,jpg,json,xml
icon.filename = %(source.dir)s/icon.png
version = 1.0.0
requirements = python3==3.11.9,hostpython3==3.11.9,kivy,pyjnius==1.9.0,yt-dlp,requests,urllib3,certifi
orientation = landscape
fullscreen = 1
android.permissions = INTERNET,ACCESS_NETWORK_STATE,WAKE_LOCK,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.api = 34
android.build_tools = 34.0.0
android.minapi = 26
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True
android.manifest.intent_filters = tv_launcher.xml

[buildozer]
log_level = 2
warn_on_root = 0
