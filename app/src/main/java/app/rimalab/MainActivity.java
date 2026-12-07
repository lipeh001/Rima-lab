package app.rimalab;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.Intent;
import android.content.res.Configuration;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.RenderProcessGoneDetail;

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.util.HashMap;
import java.util.Map;
import java.util.Arrays;
import java.util.Comparator;
import java.util.concurrent.ConcurrentHashMap;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;

public class MainActivity extends Activity {
    // Origem https neutra para a página (o widget do SoundCloud não exige origem específica).
    private static final String BASE = "https://appassets.androidplatform.net/";
    private WebView web;
    private static final int REQ_MIC = 77;
    private PermissionRequest pendingMic;
    private WebView pendingMicWeb;
    private boolean micPermissionInFlight = false;
    private static MainActivity inst;

    // Resolve WebView permission callbacks defensively: a stale Chromium request must
    // never be allowed to crash or close the Android activity after the system dialog.
    private void resolveMicRequest(boolean granted) {
        final PermissionRequest request = pendingMic;
        final WebView owner = pendingMicWeb;
        pendingMic = null;
        pendingMicWeb = null;
        micPermissionInFlight = false;
        if (request == null) return;
        try {
            if (granted && !isFinishing() && !isDestroyed() && owner != null && owner == web) {
                request.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
            } else {
                request.deny();
            }
        } catch (RuntimeException ignored) {
            try { request.deny(); } catch (RuntimeException ignoredAgain) {}
        }
    }

    /** Comando vindo da notificação (tocar/pausar) para dentro da página. */
    static void remote(final String a) {
        final MainActivity m = inst;
        if (m == null || m.web == null) return;
        m.web.post(new Runnable() { @Override public void run() {
            m.web.evaluateJavascript("window.rimaRemote&&rimaRemote('" + a + "')", null);
        }});
    }
    private boolean notifOn() {
        try {
            android.app.NotificationManager nm = (android.app.NotificationManager) getSystemService(NOTIFICATION_SERVICE);
            if (!nm.areNotificationsEnabled()) return false;
            if (android.os.Build.VERSION.SDK_INT >= 26) {
                android.app.NotificationChannel ch = nm.getNotificationChannel(MusicService.CH);
                if (ch != null && ch.getImportance() == android.app.NotificationManager.IMPORTANCE_NONE) return false;
            }
            return true;
        } catch (Exception e) { return false; }
    }
    private void pedirNotifUi() {
        if (android.os.Build.VERSION.SDK_INT >= 33 && checkSelfPermission("android.permission.POST_NOTIFICATIONS") != PackageManager.PERMISSION_GRANTED)
            requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 78);
    }

    // Baixa a forma de onda do SoundCloud (só hosts do SoundCloud) e devolve o texto para a página
    private class Bridge {
        // estado do beat para a notificação: 1 tocando, 0 pausado, -1 nada tocando
        @JavascriptInterface public void mediaState(int st, String title, double duration, double position) {
            android.content.Context c = getApplicationContext();
            // Não publique uma notificação de mídia ao abrir o app ou com o player parado.
            // A notificação persistente existe somente enquanto há reprodução ativa.
            if (st < 0) { c.stopService(new Intent(c, MusicService.class)); return; }
            if (!notifOn()) return;
            try {
                Intent update = new Intent(c, MusicService.class)
                        .putExtra("st", st).putExtra("title", title)
                        .putExtra("duration", (long)(Math.max(0, duration) * 1000d))
                        .putExtra("position", (long)(Math.max(0, position) * 1000d));
                c.startForegroundService(update);
            } catch (Exception e) {}
        }
        @JavascriptInterface public void pedirNotif() {
            runOnUiThread(new Runnable() { @Override public void run() { pedirNotifUi(); } });
        }
        @JavascriptInterface public void fetchText(final String url, final String id) {
            new Thread(new Runnable() { @Override public void run() {
                String out = null;
                try {
                    Uri u = Uri.parse(url);
                    String h = u.getHost() == null ? "" : u.getHost();
                    if ("https".equals(u.getScheme()) && (h.endsWith("sndcdn.com") || h.endsWith("soundcloud.com"))) {
                        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
                        c.setConnectTimeout(5000); c.setReadTimeout(5000);
                        if (c.getResponseCode() == 200) {
                            InputStream in = c.getInputStream();
                            ByteArrayOutputStream o = new ByteArrayOutputStream();
                            byte[] buf = new byte[8192]; int n;
                            while ((n = in.read(buf)) > 0) o.write(buf, 0, n);
                            in.close();
                            out = o.toString("UTF-8");
                        }
                        c.disconnect();
                    }
                } catch (Exception e) {}
                final String js = "window.__zf(" + org.json.JSONObject.quote(id) + "," + (out == null ? "null" : org.json.JSONObject.quote(out)) + ")";
                web.post(new Runnable() { @Override public void run() { web.evaluateJavascript(js, null); } });
            }}).start();
        }

        // ---- Jamendo: catálogo e biblioteca local persistente de beats ----
        private File dirP() { File d = new File(getFilesDir(), "beats"); d.mkdirs(); return d; }
        private File dirT() { File d = new File(getCacheDir(), "beats"); d.mkdirs(); return d; }
        private boolean okId(String id) { return id != null && id.matches("[a-z0-9-]{1,80}"); }
        private boolean okUrl(String url) {
            try { Uri u = Uri.parse(url); String h = u.getHost() == null ? "" : u.getHost(); return "https".equals(u.getScheme()) && (h.equals("jamendo.com") || h.endsWith(".jamendo.com") || h.equals("storage.jamendo.com") || h.endsWith(".storage.jamendo.com")); }
            catch (Exception e) { return false; }
        }
        private HttpURLConnection abrir(String url) throws Exception {
            HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
            c.setConnectTimeout(10000); c.setReadTimeout(30000); c.setInstanceFollowRedirects(true);
            c.setRequestProperty("User-Agent", "RimaLab/1.0 (Android)");
            return c;
        }
        private final Map<String, Object> downloadLocks = new ConcurrentHashMap<String, Object>();
        private static final int TEMP_CACHE_MAX_FILES = 12;
        private static final long TEMP_CACHE_MAX_BYTES = 160L * 1024 * 1024;

        private boolean audioFileOk(File file) {
            return file != null && file.isFile() && file.length() >= 20000;
        }

        private void copyAudioFile(File source, File destination) throws Exception {
            if (!audioFileOk(source)) throw new Exception("cache inválido");
            File part = new File(destination.getParentFile(),
                    destination.getName() + "." + Thread.currentThread().getId() + ".copy.part");
            try (InputStream in = new FileInputStream(source);
                 FileOutputStream out = new FileOutputStream(part)) {
                byte[] buf = new byte[16384];
                int n;
                long total = 0;
                while ((n = in.read(buf)) > 0) {
                    out.write(buf, 0, n);
                    total += n;
                    if (total > 80L * 1024 * 1024) throw new Exception("grande");
                }
            } catch (Exception e) {
                part.delete();
                throw e;
            }
            if (!audioFileOk(part)) {
                part.delete();
                throw new Exception("cópia incompleta");
            }
            if (destination.exists() && !destination.delete()) {
                part.delete();
                throw new Exception("não foi possível substituir o cache");
            }
            if (!part.renameTo(destination)) {
                part.delete();
                throw new Exception("não foi possível concluir a cópia");
            }
            destination.setLastModified(System.currentTimeMillis());
        }

        private void trimTemporaryAudioCache(File keep) {
            File[] files = dirT().listFiles((dir, name) -> name.toLowerCase().endsWith(".mp3"));
            if (files == null || files.length == 0) return;
            Arrays.sort(files, new Comparator<File>() {
                @Override public int compare(File a, File b) {
                    return Long.compare(a.lastModified(), b.lastModified());
                }
            });
            long total = 0;
            int count = 0;
            for (File file : files) {
                if (file.isFile()) {
                    total += file.length();
                    count++;
                }
            }
            for (File file : files) {
                if (count <= TEMP_CACHE_MAX_FILES && total <= TEMP_CACHE_MAX_BYTES) break;
                if (keep != null && file.equals(keep)) continue;
                long size = file.length();
                if (file.delete()) {
                    count--;
                    total -= size;
                }
            }
        }

        private void downloadAudioFile(String id, String url, File destination) throws Exception {
            HttpURLConnection connection = null;
            File part = new File(destination.getParentFile(),
                    id + "." + Thread.currentThread().getId() + ".part");
            try {
                connection = abrir(url);
                int status = connection.getResponseCode();
                if (status != 200) throw new Exception("http " + status);
                long total = 0;
                try (InputStream in = connection.getInputStream();
                     FileOutputStream out = new FileOutputStream(part)) {
                    byte[] buf = new byte[16384];
                    int n;
                    while ((n = in.read(buf)) > 0) {
                        out.write(buf, 0, n);
                        total += n;
                        if (total > 80L * 1024 * 1024) throw new Exception("grande");
                    }
                }
                if (total < 20000 || !audioFileOk(part)) throw new Exception("vazio");
                if (destination.exists() && !destination.delete()) {
                    throw new Exception("não foi possível substituir o beat");
                }
                if (!part.renameTo(destination)) {
                    copyAudioFile(part, destination);
                    part.delete();
                }
                destination.setLastModified(System.currentTimeMillis());
            } catch (Exception e) {
                part.delete();
                throw e;
            } finally {
                if (connection != null) connection.disconnect();
            }
        }

        private void js(final String code) {
            final WebView target = web;
            if (target == null) return;
            target.post(new Runnable() { @Override public void run() {
                if (web == target) target.evaluateJavascript(code, null);
            }});
        }
        // chave (client_id) do Jamendo, guardada em assets/jamendo.txt
        @JavascriptInterface public String chave() {
            try {
                InputStream in = getAssets().open("jamendo.txt");
                ByteArrayOutputStream o = new ByteArrayOutputStream();
                byte[] b = new byte[512]; int n;
                while ((n = in.read(b)) > 0) o.write(b, 0, n);
                in.close();
                for (String l : o.toString("UTF-8").split("\\r?\\n")) {
                    l = l.trim();
                    if (l.startsWith("CLIENT_ID=")) { String k = l.substring(10).trim(); return k.length() > 5 && !k.startsWith("COLE") ? k : ""; }
                }
            } catch (Exception e) {}
            return "";
        }
        @JavascriptInterface public String lista() {
            StringBuilder sb = new StringBuilder("[");
            String[] f = dirP().list();
            if (f != null) for (String n : f) if (n.endsWith(".mp3") && okId(n.substring(0, n.length() - 4))) {
                if (sb.length() > 1) sb.append(',');
                sb.append('"').append(n.substring(0, n.length() - 4)).append('"');
            }
            return sb.append(']').toString();
        }
        @JavascriptInterface public void apagar(String id) { if (okId(id)) new File(dirP(), id + ".mp3").delete(); }
        // busca na API do Jamendo; devolve o texto para window.__jm(estilo, texto)
        @JavascriptInterface public void buscar(final String estilo, final String url) {
            new Thread(new Runnable() { @Override public void run() {
                String out = null;
                try {
                    if (!url.startsWith("https://api.jamendo.com/")) throw new Exception("url");
                    HttpURLConnection c = abrir(url);
                    if (c.getResponseCode() == 200) {
                        InputStream in = c.getInputStream();
                        ByteArrayOutputStream o = new ByteArrayOutputStream();
                        byte[] buf = new byte[8192]; int n;
                        while ((n = in.read(buf)) > 0) o.write(buf, 0, n);
                        in.close();
                        out = o.toString("UTF-8");
                    }
                    c.disconnect();
                } catch (Exception e) {}
                js("window.__jm(" + JSONObject.quote(estilo) + "," + (out == null ? "null" : JSONObject.quote(out)) + ")");
            }}).start();
        }
        // perm=1 salva a faixa na biblioteca local persistente; perm=0 é cache temporário
        @JavascriptInterface public void baixar(final String id, final String url, final int perm) {
            new Thread(new Runnable() { @Override public void run() {
                String st = "erro";
                if (okId(id) && okUrl(url)) {
                    // Uma operação por ID impede que download e prefetch truncem o mesmo arquivo.
                    Object lock = downloadLocks.computeIfAbsent(id, key -> new Object());
                    synchronized (lock) {
                        try {
                            File permanent = new File(dirP(), id + ".mp3");
                            File temporary = new File(dirT(), id + ".mp3");
                            if (audioFileOk(permanent)) {
                                permanent.setLastModified(System.currentTimeMillis());
                                st = "ok";
                            } else if (perm == 1 && audioFileOk(temporary)) {
                                // Promove do cache de sessão para offline sem baixar novamente.
                                copyAudioFile(temporary, permanent);
                                st = "ok";
                            } else {
                                File destination = perm == 1 ? permanent : temporary;
                                if (audioFileOk(destination)) {
                                    destination.setLastModified(System.currentTimeMillis());
                                    st = "ok";
                                } else {
                                    if (destination.exists()) destination.delete();
                                    downloadAudioFile(id, url, destination);
                                    st = "ok";
                                }
                            }
                            if (perm != 1 && "ok".equals(st) && !audioFileOk(permanent)) {
                                trimTemporaryAudioCache(temporary);
                            }
                        } catch (Exception e) {
                            st = "erro";
                        }
                    }
                }
                js("window.__dl(" + JSONObject.quote(id) + "," + JSONObject.quote(st) + "," + perm + ")");
            }}).start();
        }
    }

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        inst = this;
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        createWebView();
    }

    @SuppressLint("SetJavaScriptEnabled")
    private void createWebView() {
        web = new WebView(this);
        // Enquanto a tela está visível, mantenha o renderer do WebView em
        // prioridade vinculada para evitar descarte pelo sistema durante o palco.
        web.setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_BOUND, true);
        web.setBackgroundColor(Color.parseColor("#0B0B0C"));
        setContentView(web);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE);
        s.setLoadWithOverviewMode(true);
        android.webkit.CookieManager.getInstance().setAcceptCookie(true);
        android.webkit.CookieManager.getInstance().setAcceptThirdPartyCookies(web, true);

        web.addJavascriptInterface(new Bridge(), "RimaNative");
        web.setWebChromeClient(new WebChromeClient() {
            // Microfone da calibragem: valida a origem, pede a permissão Android uma vez
            // e trata callbacks cancelados/obsoletos sem derrubar o app.
            @Override public void onPermissionRequest(final PermissionRequest req) {
                if (req == null) return;
                runOnUiThread(new Runnable() { @Override public void run() {
                    if (isFinishing() || isDestroyed() || web == null) {
                        try { req.deny(); } catch (RuntimeException ignored) {}
                        return;
                    }
                    boolean audio = false;
                    for (String resource : req.getResources()) {
                        if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(resource)) audio = true;
                    }
                    Uri origin = req.getOrigin();
                    boolean trustedOrigin = origin != null
                            && "https".equalsIgnoreCase(origin.getScheme())
                            && "appassets.androidplatform.net".equalsIgnoreCase(origin.getHost());
                    if (!audio || !trustedOrigin) {
                        try { req.deny(); } catch (RuntimeException ignored) {}
                        return;
                    }
                    if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                        try { req.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE}); }
                        catch (RuntimeException ignored) { try { req.deny(); } catch (RuntimeException ignoredAgain) {} }
                        return;
                    }
                    if (micPermissionInFlight) {
                        try { req.deny(); } catch (RuntimeException ignored) {}
                        return;
                    }
                    if (pendingMic != null) resolveMicRequest(false);
                    pendingMic = req;
                    pendingMicWeb = web;
                    micPermissionInFlight = true;
                    try {
                        requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, REQ_MIC);
                    } catch (RuntimeException error) {
                        resolveMicRequest(false);
                    }
                }});
            }

            @Override public void onPermissionRequestCanceled(PermissionRequest req) {
                if (req != null && req == pendingMic) resolveMicRequest(false);
            }
        });
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
                boolean didCrash = detail != null && detail.didCrash();
                int priorityAtExit = detail != null ? detail.rendererPriorityAtExit() : -1;
                android.app.ActivityManager.MemoryInfo memory = new android.app.ActivityManager.MemoryInfo();
                try {
                    android.app.ActivityManager am = (android.app.ActivityManager) getSystemService(ACTIVITY_SERVICE);
                    if (am != null) am.getMemoryInfo(memory);
                } catch (Exception ignored) {}
                getSharedPreferences("rima_runtime_diagnostics", MODE_PRIVATE).edit()
                        .putLong("renderer_exit_at", System.currentTimeMillis())
                        .putBoolean("renderer_did_crash", didCrash)
                        .putInt("renderer_priority_at_exit", priorityAtExit)
                        .putLong("available_memory_bytes", memory.availMem)
                        .putBoolean("system_low_memory", memory.lowMemory)
                        .apply();
                android.util.Log.e("RimaLabRuntime", "WebView renderer exited; didCrash=" + didCrash
                        + ", priority=" + priorityAtExit + ", availableMemory=" + memory.availMem
                        + ", lowMemory=" + memory.lowMemory);
                if (view != web) {
                    view.destroy();
                    return true;
                }
                try {
                    if (view.getParent() instanceof ViewGroup) {
                        ((ViewGroup) view.getParent()).removeView(view);
                    }
                } catch (Exception ignored) {}
                web = null;
                view.destroy();
                // Recupera o palco se o processo Chromium encerrar inesperadamente.
                createWebView();
                return true;
            }

            // Beats embutidos: a página pede https://appassets.androidplatform.net/beats/NOME.mp3 e o app entrega o arquivo em assets/beats
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                if (u != null && "appassets.androidplatform.net".equals(u.getHost()) && u.getPath() != null
                        && u.getPath().startsWith("/beats/") && !u.getPath().contains("..")) {
                    Map<String, String> h = new HashMap<String, String>();
                    h.put("Access-Control-Allow-Origin", "*");
                    try {
                        String path = u.getPath().substring(1);
                        InputStream in = getAssets().open(path);
                        String mime = path.endsWith(".json") ? "application/json" : path.endsWith(".ogg") ? "audio/ogg" : path.endsWith(".wav") ? "audio/wav" : "audio/mpeg";
                        return new WebResourceResponse(mime, null, 200, "OK", h, in);
                    } catch (Exception e) {
                        return new WebResourceResponse("text/plain", "UTF-8", 404, "Not Found", h, new ByteArrayInputStream(new byte[0]));
                    }
                }
                if (u != null && "appassets.androidplatform.net".equals(u.getHost()) && u.getPath() != null && u.getPath().startsWith("/dl/")) {
                    Map<String, String> h = new HashMap<String, String>();
                    h.put("Access-Control-Allow-Origin", "*");
                    try {
                        String nome = u.getPath().substring(4);
                        if (!nome.matches("[a-z0-9-]{1,80}\\.mp3")) throw new Exception("nome");
                        // A biblioteca persistente tem prioridade; cache temporário cobre downloads incompletos/legados.
                        File f = new File(new File(getFilesDir(), "beats"), nome);
                        if (!f.isFile()) f = new File(new File(getCacheDir(), "beats"), nome);
                        if (!f.isFile()) throw new Exception("beat não salvo");
                        return new WebResourceResponse("audio/mpeg", null, 200, "OK", h, new FileInputStream(f));
                    } catch (Exception e) {
                        return new WebResourceResponse("text/plain", "UTF-8", 404, "Not Found", h, new ByteArrayInputStream(new byte[0]));
                    }
                }
                return super.shouldInterceptRequest(v, r);
            }
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                // só intercepta navegação da página principal; o player (iframe) carrega livre
                if (!r.isForMainFrame()) return false;
                String u = r.getUrl().toString();
                if (u.startsWith(BASE) || u.contains("soundcloud.com") || u.contains("sndcdn.com")) return false;
                try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(u))); } catch (Exception e) {}
                return true;
            }
        });

        try {
            InputStream in = getAssets().open("rima-lab.html");
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) > 0) o.write(buf, 0, n);
            in.close();
            web.loadDataWithBaseURL(BASE, o.toString("UTF-8"), "text/html", "UTF-8", null);
        } catch (Exception e) {
            web.loadData("Erro ao abrir o app: " + e, "text/plain", "UTF-8");
        }
    }

    @Override
    public void onConfigurationChanged(Configuration newConfig) {
        super.onConfigurationChanged(newConfig);
        final WebView current = web;
        if (current == null) return;
        current.post(new Runnable() { @Override public void run() {
            if (web != current) return;
            current.requestLayout();
            current.invalidate();
            current.evaluateJavascript(
                "window.rimaRefreshAfterRotation&&rimaRefreshAfterRotation()", null
            );
        }});
    }

    // Botão voltar do Android: primeiro volta dentro do app (tela de treino/batalha); só minimiza se não houver pra onde voltar.
    @Override public void onBackPressed() {
        if (web == null) { moveTaskToBack(true); return; }
        web.evaluateJavascript("(function(){try{return window.rimaBack?rimaBack():false}catch(e){return false}})()", new ValueCallback<String>() {
            @Override public void onReceiveValue(String v) { if (!"true".equals(v)) moveTaskToBack(true); }
        });
    }
    @Override public void onRequestPermissionsResult(int code, String[] perms, int[] res) {
        super.onRequestPermissionsResult(code, perms, res);
        if (code == REQ_MIC) {
            boolean granted = checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED;
            resolveMicRequest(granted);
        } else if (code == 78 && res.length > 0 && res[0] == PackageManager.PERMISSION_GRANTED && web != null) {
            web.post(new Runnable() { @Override public void run() {
                web.evaluateJavascript("window.rimaNotifGranted&&rimaNotifGranted()", null);
            }});
        }
    }
    @Override protected void onPause() { super.onPause(); }
    // Saiu do app: sem permissão de notificação o beat para; com permissão ele segue tocando e a notificação controla.
    @Override protected void onStop() {
        super.onStop();
        if (web != null && !notifOn()) web.evaluateJavascript("window.rimaLeave&&rimaLeave()", null);
    }
    @Override protected void onDestroy() {
        resolveMicRequest(false);
        stopService(new Intent(this, MusicService.class));
        inst = null;
        if (web != null) web.destroy();
        super.onDestroy();
    }
}
