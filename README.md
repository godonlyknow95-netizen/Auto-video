# StyleCut Android build

This project packages StyleCut 1.2 as an Android app using Capacitor 6.

## Build APK with GitHub Actions
1. Extract this ZIP.
2. Upload the extracted files and folders to the root of your GitHub repository (keep `.github/workflows/build-apk.yml`).
3. Open the repository's **Actions** tab.
4. Select **Build StyleCut APK** and wait for the run to finish.
5. Download the `stylecut-apk` artifact ZIP from the completed run; inside is `app-debug.apk`.

The app processes selected media locally in the WebView. Video export support depends on the Android WebView codecs available on the device.
