package app.rimalab;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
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

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.util.HashMap;
import java.util.Map;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;

public class MainActivity extends Activity {
    // Origem https neutra para a página (o widget do SoundCloud não exige origem específica).
    private static final String BASE = "https://appassets.androidplatform.net/";
    private WebView web;
    private PermissionRequest pendingMic;
    private static MainActivity inst;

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
        private void js(final String code) { web.post(new Runnable() { @Override public void run() { web.evaluateJavascript(code, null); } }); }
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
                File tmp = null;
                try {
                    if (!okId(id) || !okUrl(url)) throw new Exception("link");
                    File dest = new File(perm == 1 ? dirP() : dirT(), id + ".mp3");
                    if (perm != 1) {
                        // Cache temporário limitado a uma faixa, usado apenas como fallback de sessão.
                        File[] velhos = dirT().listFiles();
                        if (velhos != null) for (File f : velhos) {
                            if (!f.equals(dest)) f.delete();
                        }
                    }
                    if (dest.exists() && dest.length() > 20000) { dest.setLastModified(System.currentTimeMillis()); st = "ok"; }
                    else {
                        HttpURLConnection d = abrir(url);
                        if (d.getResponseCode() != 200) throw new Exception("http " + d.getResponseCode());
                        tmp = new File(dest.getParentFile(), id + ".part");
                        InputStream di = d.getInputStream();
                        FileOutputStream fo = new FileOutputStream(tmp);
                        byte[] buf = new byte[16384]; int n; long tot = 0;
                        while ((n = di.read(buf)) > 0) { fo.write(buf, 0, n); tot += n; if (tot > 80L * 1024 * 1024) throw new Exception("grande"); }
                        fo.close(); di.close(); d.disconnect();
                        if (tot < 20000) throw new Exception("vazio");
                        dest.delete();
                        if (!tmp.renameTo(dest)) throw new Exception("salvar");
                        st = "ok";
                    }
                } catch (Exception e) { if (tmp != null) tmp.delete(); }
                js("window.__dl(" + JSONObject.quote(id) + "," + JSONObject.quote(st) + "," + perm + ")");
            }}).start();
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        inst = this;
        // A permissão de notificações só é solicitada quando o usuário inicia a reprodução.
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this);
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
            // Microfone da calibragem: pede a permissão do Android e libera para a página
            @Override public void onPermissionRequest(final PermissionRequest req) {
                runOnUiThread(new Runnable() { @Override public void run() {
                    boolean mic = false;
                    for (String r : req.getResources()) if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r)) mic = true;
                    if (!mic) { req.deny(); return; }
                    if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                        req.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
                    } else {
                        if (pendingMic != null) pendingMic.deny();
                        pendingMic = req;
                        requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, 77);
                    }
                }});
            }
        });
        web.setWebViewClient(new WebViewClient() {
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

    // Botão voltar do Android: primeiro volta dentro do app (tela de treino/batalha); só minimiza se não houver pra onde voltar.
    @Override public void onBackPressed() {
        if (web == null) { moveTaskToBack(true); return; }
        web.evaluateJavascript("(function(){try{return window.rimaBack?rimaBack():false}catch(e){return false}})()", new ValueCallback<String>() {
            @Override public void onReceiveValue(String v) { if (!"true".equals(v)) moveTaskToBack(true); }
        });
    }
    @Override public void onRequestPermissionsResult(int code, String[] perms, int[] res) {
        super.onRequestPermissionsResult(code, perms, res);
        if (code == 77 && pendingMic != null) {
            if (res.length > 0 && res[0] == PackageManager.PERMISSION_GRANTED) pendingMic.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
            else pendingMic.deny();
            pendingMic = null;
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
        stopService(new Intent(this, MusicService.class));
        inst = null;
        if (web != null) web.destroy();
        super.onDestroy();
    }
}
