package app.rimalab;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.media.MediaMetadata;
import android.media.session.MediaSession;
import android.media.session.PlaybackState;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Shader;
import android.graphics.drawable.Icon;
import android.os.Build;
import android.os.IBinder;

/** Notificação do beat: mantém o app vivo em segundo plano e tem o botão de pausar/tocar. */
public class MusicService extends Service {
    static final String CH = "rimalab_player_v3";
    static final String A_PLAY = "app.rimalab.PLAY", A_PAUSE = "app.rimalab.PAUSE", A_STOP = "app.rimalab.STOP", A_PREV = "app.rimalab.PREV", A_NEXT = "app.rimalab.NEXT";
    static final int ID = 7;
    private MediaSession mediaSession;

    @Override public void onCreate() {
        super.onCreate();
        mediaSession = new MediaSession(this, "RimaLabMedia");
        mediaSession.setFlags(MediaSession.FLAG_HANDLES_MEDIA_BUTTONS | MediaSession.FLAG_HANDLES_TRANSPORT_CONTROLS);
        mediaSession.setCallback(new MediaSession.Callback() {
            @Override public void onPlay() { MainActivity.remote("play"); }
            @Override public void onPause() { MainActivity.remote("pause"); }
            @Override public void onSkipToPrevious() { MainActivity.remote("prev"); }
            @Override public void onSkipToNext() { MainActivity.remote("next"); }
            @Override public void onStop() { MainActivity.remote("stop"); stopForeground(true); stopSelf(); }
        });
    }

    @Override public IBinder onBind(Intent i) { return null; }

    private long currentDuration, currentPosition;
    private long getIntentDuration() { return currentDuration; }
    private void syncSession(boolean playing, String title) {
        if (mediaSession == null) return;
        long duration = getIntentDuration();
        mediaSession.setMetadata(new MediaMetadata.Builder()
                .putLong(MediaMetadata.METADATA_KEY_DURATION, duration)
                .putString(MediaMetadata.METADATA_KEY_TITLE, title)
                .putString(MediaMetadata.METADATA_KEY_ARTIST, "Rima Lab · Treino de freestyle")
                .putString(MediaMetadata.METADATA_KEY_ALBUM, "Biblioteca de beats")
                .build());
        long actions = PlaybackState.ACTION_PLAY | PlaybackState.ACTION_PAUSE | PlaybackState.ACTION_PLAY_PAUSE
                | PlaybackState.ACTION_SKIP_TO_NEXT | PlaybackState.ACTION_SKIP_TO_PREVIOUS | PlaybackState.ACTION_STOP;
        PlaybackState state = new PlaybackState.Builder()
                .setActions(actions)
                .setState(playing ? PlaybackState.STATE_PLAYING : PlaybackState.STATE_PAUSED,
                        currentPosition, playing ? 1f : 0f, android.os.SystemClock.elapsedRealtime())
                .build();
        mediaSession.setPlaybackState(state);
        if (!mediaSession.isActive()) mediaSession.setActive(true);
    }

    @Override public int onStartCommand(Intent in, int flags, int startId) {
        String a = in == null ? null : in.getAction();
        if (A_PLAY.equals(a)) { MainActivity.remote("play"); return START_NOT_STICKY; }
        if (A_PAUSE.equals(a)) { MainActivity.remote("pause"); return START_NOT_STICKY; }
        if (A_PREV.equals(a)) { MainActivity.remote("prev"); return START_NOT_STICKY; }
        if (A_NEXT.equals(a)) { MainActivity.remote("next"); return START_NOT_STICKY; }
        if (A_STOP.equals(a)) {
            MainActivity.remote("stop");
            stopForeground(true); stopSelf();
            return START_NOT_STICKY;
        }
        boolean playing = in != null && in.getIntExtra("st", 0) == 1;
        currentDuration = in != null ? in.getLongExtra("duration", currentDuration) : currentDuration;
        currentPosition = in != null ? in.getLongExtra("position", currentPosition) : currentPosition;
        String title = in != null ? in.getStringExtra("title") : null;
        if (title == null || title.length() == 0) title = "Rima Lab";
        syncSession(playing, title);
        Notification n = build(playing, title);
        if (Build.VERSION.SDK_INT >= 29) startForeground(ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK);
        else startForeground(ID, n);
        return START_NOT_STICKY;
    }

    private PendingIntent act(String action, int code) {
        Intent i = new Intent(this, MusicService.class).setAction(action);
        return PendingIntent.getService(this, code, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    private Notification build(boolean playing, String title) {
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        if (nm.getNotificationChannel(CH) == null) {
            NotificationChannel c = new NotificationChannel(CH, "Rima Lab · Player", NotificationManager.IMPORTANCE_LOW);
            c.setDescription("Player do Rima Lab: faixa atual, anterior, próxima e pausar/tocar.");
            c.setShowBadge(false);
            c.enableVibration(false);
            c.setSound(null, null);
            c.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);
            nm.createNotificationChannel(c);
        }
        Intent open = new Intent(this, MainActivity.class).setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_REORDER_TO_FRONT);
        PendingIntent pi = PendingIntent.getActivity(this, 0, open, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        Notification.Action main = new Notification.Action.Builder(
                Icon.createWithResource(this, playing ? android.R.drawable.ic_media_pause : android.R.drawable.ic_media_play),
                playing ? "Pausar" : "Tocar", act(playing ? A_PAUSE : A_PLAY, 1)).build();
        Notification.Action close = new Notification.Action.Builder(
                Icon.createWithResource(this, android.R.drawable.ic_menu_close_clear_cancel),
                "Fechar", act(A_STOP, 2)).build();
        Notification.Action prev = new Notification.Action.Builder(
                Icon.createWithResource(this, android.R.drawable.ic_media_previous), "Anterior", act(A_PREV, 3)).build();
        Notification.Action next = new Notification.Action.Builder(
                Icon.createWithResource(this, android.R.drawable.ic_media_next), "Próximo", act(A_NEXT, 4)).build();
        return new Notification.Builder(this, CH)
                .setSmallIcon(R.drawable.ic_stat_beat)
                .setColor(0xFFC6FF3D)
                .setLargeIcon(art())
                .setContentTitle(title)
                .setContentText(playing ? "Reproduzindo · Treino de freestyle" : "Pausado · toque para continuar")
                .setSubText("Rima Lab")
                .setContentIntent(pi)
                .setOnlyAlertOnce(true)
                .setOngoing(true)
                .setShowWhen(false)
                .setCategory(Notification.CATEGORY_TRANSPORT)
                .setVisibility(Notification.VISIBILITY_PUBLIC)
                .addAction(prev).addAction(main).addAction(next).addAction(close)
                .setStyle(new Notification.MediaStyle().setMediaSession(mediaSession.getSessionToken()).setShowActionsInCompactView(0, 1, 2))
                .build();
    }

    @Override public void onDestroy() {
        try { if (mediaSession != null) { mediaSession.setActive(false); mediaSession.release(); mediaSession = null; } } catch (Exception e) {}
        super.onDestroy();
    }

    /** Capa do beat: quadrado arredondado em degradê verde com barras de onda sonora. */
    private Bitmap art() {
        int s = 256;
        Bitmap b = Bitmap.createBitmap(s, s, Bitmap.Config.ARGB_8888);
        Canvas c = new Canvas(b);
        Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        p.setShader(new LinearGradient(0, 0, s, s, 0xFF26321D, 0xFF0B0D09, Shader.TileMode.CLAMP));
        c.drawRoundRect(new RectF(0, 0, s, s), 56, 56, p);
        p.setShader(null);
        p.setColor(0xFFD7FB57);
        float[] h = {.28f, .5f, .78f, .42f, .64f, .34f};
        float w = 20, gap = 14, x = (s - (6 * w + 5 * gap)) / 2;
        for (int i = 0; i < 6; i++) {
            float hh = s * h[i];
            c.drawRoundRect(new RectF(x, (s - hh) / 2, x + w, (s + hh) / 2), 10, 10, p);
            x += w + gap;
        }
        return b;
    }
}
