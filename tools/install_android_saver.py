from pathlib import Path
import re

package = "com.stylecut.editor"
java_dir = Path("android/app/src/main/java") / Path(*package.split("."))
java_dir.mkdir(parents=True, exist_ok=True)

plugin = r"""package com.stylecut.editor;

import android.content.ContentValues;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;
import android.util.Base64;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.io.ByteArrayOutputStream;
import java.io.OutputStream;

@CapacitorPlugin(name = "FileSaver")
public class FileSaverPlugin extends Plugin {
    private ByteArrayOutputStream pendingData;
    private String pendingName;
    private String pendingMime;

    @PluginMethod
    public synchronized void beginSave(PluginCall call) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) {
            call.reject("Lưu trực tiếp vào Downloads cần Android 10 trở lên.");
            return;
        }
        String name = call.getString("fileName");
        if (name == null || name.trim().isEmpty()) {
            call.reject("Thiếu tên file.");
            return;
        }
        pendingName = name;
        pendingMime = call.getString("mimeType", "application/octet-stream");
        pendingData = new ByteArrayOutputStream();
        JSObject result = new JSObject();
        result.put("ready", true);
        call.resolve(result);
    }

    @PluginMethod
    public synchronized void appendSaveChunk(PluginCall call) {
        if (pendingData == null) {
            call.reject("Phiên lưu video chưa được khởi tạo.");
            return;
        }
        String encoded = call.getString("data");
        if (encoded == null || encoded.isEmpty()) {
            call.reject("Phần dữ liệu video bị trống.");
            return;
        }
        try {
            String clean = encoded.trim();
            int comma = clean.indexOf(',');
            if (clean.startsWith("data:") && comma >= 0) clean = clean.substring(comma + 1);
            clean = clean.replaceAll("\\s", "");
            byte[] bytes = Base64.decode(clean, Base64.DEFAULT);
            pendingData.write(bytes);
            JSObject result = new JSObject();
            result.put("accepted", true);
            result.put("bytes", pendingData.size());
            call.resolve(result);
        } catch (Exception error) {
            call.reject("Lỗi giải mã một phần video: " + error.getMessage(), error);
        }
    }

    @PluginMethod
    public synchronized void finishSave(PluginCall call) {
        if (pendingData == null || pendingData.size() == 0) {
            call.reject("Không có dữ liệu video để lưu.");
            return;
        }
        Uri uri = null;
        try {
            ContentValues values = new ContentValues();
            values.put(MediaStore.MediaColumns.DISPLAY_NAME, pendingName);
            values.put(MediaStore.MediaColumns.MIME_TYPE, pendingMime);
            values.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/StyleCut");
            values.put(MediaStore.MediaColumns.IS_PENDING, 1);
            uri = getContext().getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values);
            if (uri == null) throw new IllegalStateException("Android không tạo được file trong Downloads.");
            try (OutputStream output = getContext().getContentResolver().openOutputStream(uri)) {
                if (output == null) throw new IllegalStateException("Không mở được file đích.");
                pendingData.writeTo(output);
                output.flush();
            }
            ContentValues ready = new ContentValues();
            ready.put(MediaStore.MediaColumns.IS_PENDING, 0);
            getContext().getContentResolver().update(uri, ready, null, null);
            JSObject result = new JSObject();
            result.put("saved", true);
            result.put("uri", uri.toString());
            result.put("fileName", pendingName);
            result.put("bytes", pendingData.size());
            pendingData = null;
            pendingName = null;
            pendingMime = null;
            call.resolve(result);
        } catch (Exception error) {
            if (uri != null) {
                try { getContext().getContentResolver().delete(uri, null, null); } catch (Exception ignored) {}
            }
            call.reject("Không lưu được video vào Downloads: " + error.getMessage(), error);
        }
    }

    @PluginMethod
    public synchronized void abortSave(PluginCall call) {
        pendingData = null;
        pendingName = null;
        pendingMime = null;
        call.resolve();
    }
}
"""
(java_dir / "FileSaverPlugin.java").write_text(plugin, encoding="utf-8")

main = Path("android/app/src/main/java") / Path(*package.split(".")) / "MainActivity.java"
if not main.exists():
    candidates = list(Path("android/app/src/main/java").rglob("MainActivity.java"))
    if len(candidates) != 1:
        raise SystemExit("Cannot locate generated MainActivity.java.")
    main = candidates[0]
content = main.read_text(encoding="utf-8")
if "FileSaverPlugin" not in content:
    content = content.replace(
        "import com.getcapacitor.BridgeActivity;",
        "import com.getcapacitor.BridgeActivity;\nimport com.stylecut.editor.FileSaverPlugin;"
    )
    pattern = r"public class MainActivity extends BridgeActivity\s*\{\s*\}"
    replacement = """public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(android.os.Bundle savedInstanceState) {
        registerPlugin(FileSaverPlugin.class);
        super.onCreate(savedInstanceState);
    }
}"""
    content, count = re.subn(pattern, replacement, content, count=1)
    if count != 1:
        raise SystemExit("Cannot patch Capacitor MainActivity registration.")
    main.write_text(content, encoding="utf-8")
print("Installed chunked Android MediaStore saver.")
