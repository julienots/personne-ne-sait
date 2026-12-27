package studio.superessence.personnenesait;

import android.app.Activity;
import android.content.Context;
import android.content.res.AssetFileDescriptor;
import android.graphics.Color;
import android.media.AudioManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;

/** Coque du jeu : une WebView plein écran qui sert les fichiers embarqués, sans aucun accès réseau. */
public final class MainActivity extends Activity {
    private static final String HOST = "jeu.local";
    private FrameLayout root;
    private WebView web;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        setVolumeControlStream(AudioManager.STREAM_MUSIC);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        root = new FrameLayout(this);
        root.setBackgroundColor(Color.BLACK);
        setContentView(root);
        if (Build.VERSION.SDK_INT >= 33) {
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0, this::back);
        }
        build();
        immersive();
    }

    private void build() {
        web = new WebView(this);
        web.setBackgroundColor(Color.BLACK);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);
        web.setHapticFeedbackEnabled(false);
        web.setLongClickable(true);
        web.setOnLongClickListener(v -> true);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setTextZoom(100);
        s.setSupportZoom(false);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        web.addJavascriptInterface(new Bridge(this), "Natif");
        web.setWebViewClient(new Client());
        root.addView(web, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        web.loadUrl("https://" + HOST + "/index.html");
    }

    private void immersive() {
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
            WindowInsetsController c = getWindow().getDecorView().getWindowInsetsController();
            if (c != null) {
                c.hide(WindowInsets.Type.systemBars());
                c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
            }
        } else {
            getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                    | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        }
    }

    @Override public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        if (focus) immersive();
    }

    private void back() {
        if (web == null) { moveTaskToBack(true); return; }
        web.evaluateJavascript("window.onAndroidBack?onAndroidBack():false", r -> {
            if (!"true".equals(r)) moveTaskToBack(true);
        });
    }

    @Override public void onBackPressed() { back(); }

    @Override protected void onPause() {
        if (web != null) {
            web.evaluateJavascript("window.onAndroidPause&&onAndroidPause()", null);
            web.onPause();
        }
        super.onPause();
    }

    @Override protected void onResume() {
        super.onResume();
        if (web != null) {
            web.onResume();
            web.evaluateJavascript("window.onAndroidResume&&onAndroidResume()", null);
        }
        immersive();
    }

    @Override protected void onDestroy() {
        if (web != null) { root.removeView(web); web.destroy(); web = null; }
        super.onDestroy();
    }

    /** Vibration courte demandée par le jeu. */
    static final class Bridge {
        private final Vibrator vib;
        Bridge(Context c) { vib = (Vibrator) c.getSystemService(Context.VIBRATOR_SERVICE); }
        @JavascriptInterface public void vibre(int ms) {
            if (vib == null || !vib.hasVibrator()) return;
            int d = Math.max(1, Math.min(ms, 400));
            if (Build.VERSION.SDK_INT >= 26) vib.vibrate(VibrationEffect.createOneShot(d, VibrationEffect.DEFAULT_AMPLITUDE));
            else vib.vibrate(d);
        }
    }

    private final class Client extends WebViewClient {
        private final Map<String, String> types = new HashMap<>();
        Client() {
            types.put("html", "text/html"); types.put("js", "text/javascript"); types.put("css", "text/css");
            types.put("json", "application/json"); types.put("webp", "image/webp"); types.put("png", "image/png");
            types.put("svg", "image/svg+xml"); types.put("woff2", "font/woff2"); types.put("ogg", "audio/ogg");
            types.put("glb", "model/gltf-binary"); types.put("bin", "application/octet-stream");
        }

        @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest q) {
            Uri u = q.getUrl();
            String p = u.getPath();
            if (HOST.equals(u.getHost()) && p != null && !p.contains("..")) {
                String f = p.equals("/") ? "index.html" : p.substring(1);
                String ext = f.substring(f.lastIndexOf('.') + 1);
                String t = types.containsKey(ext) ? types.get(ext) : "application/octet-stream";
                boolean text = t.startsWith("text/") || ext.equals("json") || ext.equals("svg");
                try {
                    InputStream in = getAssets().open("www/" + f);
                    Map<String, String> h = new HashMap<>();
                    h.put("Cache-Control", "no-store");
                    return new WebResourceResponse(t, text ? "utf-8" : null, 200, "OK", h, in);
                } catch (IOException e) { /* réponse 404 ci-dessous */ }
            }
            return new WebResourceResponse("text/plain", "utf-8", 404, "Absent", new HashMap<>(), new ByteArrayInputStream(new byte[0]));
        }

        @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest q) {
            return !HOST.equals(q.getUrl().getHost());
        }

        // Moteur d'affichage tué par le système (mémoire) : on relance, la sauvegarde est sur disque.
        @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
            root.removeView(v);
            v.destroy();
            web = null;
            build();
            return true;
        }
    }
}
