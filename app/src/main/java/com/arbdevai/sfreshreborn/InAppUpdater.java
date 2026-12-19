package com.arbdevai.sfreshreborn;

import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageInfo;
import android.content.pm.PackageInstaller;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * In-app update for SFresh Reborn, plain framework Java (no dependencies):
 * check GitHub Releases latest, download the APK asset with progress,
 * verify package name + newer versionCode + identical signing
 * certificate, then install through a PackageInstaller session.
 *
 * Singleton so a download survives dashboard rotation/recreation; the
 * Activity only renders {@link #state} and forwards button taps. All
 * network/file work runs on a single background thread, listener
 * callbacks are posted to the main thread.
 */
public final class InAppUpdater {

    private static final String TAG = "SFreshRebornUpdate";
    private static final String LATEST_API =
            "https://api.github.com/repos/Sahalarbani/sfresh-reborn/releases/latest";
    private static final String PREFS = "in_app_update";
    private static final String KEY_LAST_CHECK = "last_check_ms";
    private static final String KEY_AVAIL_VERSION = "available_version";
    private static final String KEY_AVAIL_URL = "available_url";
    private static final String KEY_AVAIL_SIZE = "available_size";
    /** Automatic check at most once per 6 hours; manual check ignores this. */
    private static final long AUTO_CHECK_INTERVAL_MS = 6L * 60 * 60 * 1000;

    public enum State {
        IDLE, CHECKING, UP_TO_DATE, AVAILABLE, DOWNLOADING, VERIFYING,
        READY_TO_INSTALL, INSTALLING, ERROR
    }

    public interface Listener {
        void onUpdateStateChanged();
    }

    private static InAppUpdater instance;

    public static synchronized InAppUpdater get(Context context) {
        if (instance == null) {
            instance = new InAppUpdater(context.getApplicationContext());
        }
        return instance;
    }

    private final Context appContext;
    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private final ExecutorService executor = Executors.newSingleThreadExecutor();
    private final AtomicBoolean cancelDownload = new AtomicBoolean(false);

    private Listener listener;
    private State state = State.IDLE;
    private String statusMessage;
    private String availableVersion;
    private String downloadUrl;
    private long assetSize;
    private int progressPercent = -1;
    private File verifiedApk;

    private InAppUpdater(Context appContext) {
        this.appContext = appContext;
        statusMessage = "Versi terpasang: " + installedVersionName() + ".";
        // Restore a previously found update so the dashboard still shows
        // it even when the automatic check is throttled. If the pack has
        // since been updated past it, forget it.
        SharedPreferences prefs = prefs();
        String saved = prefs.getString(KEY_AVAIL_VERSION, null);
        if (saved != null && compareVersions(saved, installedVersionName()) > 0) {
            availableVersion = saved;
            downloadUrl = prefs.getString(KEY_AVAIL_URL, null);
            assetSize = prefs.getLong(KEY_AVAIL_SIZE, 0);
            if (downloadUrl != null) {
                state = State.AVAILABLE;
                statusMessage = "Ada update v" + saved + " (terpasang v"
                        + installedVersionName() + ").";
            }
        } else if (saved != null) {
            clearSavedUpdate(prefs);
        }
    }

    public synchronized void setListener(Listener listener) {
        this.listener = listener;
    }

    public synchronized State state() {
        return state;
    }

    public synchronized String statusMessage() {
        return statusMessage;
    }

    public synchronized String availableVersion() {
        return availableVersion;
    }

    public synchronized int progressPercent() {
        return progressPercent;
    }

    private SharedPreferences prefs() {
        return appContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    // ------------------------------------------------------------- check

    /** Automatic check on dashboard open, throttled; manual passes force. */
    public void check(boolean force) {
        synchronized (this) {
            if (state == State.CHECKING || state == State.DOWNLOADING
                    || state == State.VERIFYING || state == State.INSTALLING) {
                return;
            }
            if (!force) {
                long last = prefs().getLong(KEY_LAST_CHECK, 0);
                if (System.currentTimeMillis() - last < AUTO_CHECK_INTERVAL_MS) {
                    return;
                }
            }
            state = State.CHECKING;
            statusMessage = "Mengecek update ke GitHub Releases…";
        }
        notifyListener();
        executor.execute(this::checkInBackground);
    }

    private void checkInBackground() {
        try {
            JSONObject release = new JSONObject(httpGetString(LATEST_API));
            String tag = release.optString("tag_name", "");
            String version = tag.startsWith("v") ? tag.substring(1) : tag;
            if (version.isEmpty() || parseVersion(version) == null) {
                fail("Gagal cek update: versi rilis terbaru tidak terbaca ("
                        + (tag.isEmpty() ? "tanpa tag" : tag) + ").");
                return;
            }
            String url = null;
            long size = 0;
            JSONArray assets = release.optJSONArray("assets");
            if (assets != null) {
                for (int i = 0; i < assets.length(); i++) {
                    JSONObject asset = assets.getJSONObject(i);
                    String name = asset.optString("name", "");
                    if (name.startsWith("SFreshReborn-v") && name.endsWith(".apk")) {
                        url = asset.optString("browser_download_url", null);
                        size = asset.optLong("size", 0);
                        break;
                    }
                }
            }
            String installed = installedVersionName();
            prefs().edit().putLong(KEY_LAST_CHECK, System.currentTimeMillis()).apply();
            if (compareVersions(version, installed) <= 0) {
                clearSavedUpdate(prefs());
                synchronized (this) {
                    availableVersion = null;
                    downloadUrl = null;
                    state = State.UP_TO_DATE;
                    statusMessage = "Sudah versi terbaru (v" + installed + ").";
                }
                notifyListener();
                return;
            }
            if (url == null) {
                fail("Ada versi v" + version + " tapi file APK-nya tidak "
                        + "ditemukan di rilis itu. Coba lagi nanti.");
                return;
            }
            prefs().edit()
                    .putString(KEY_AVAIL_VERSION, version)
                    .putString(KEY_AVAIL_URL, url)
                    .putLong(KEY_AVAIL_SIZE, size)
                    .apply();
            synchronized (this) {
                availableVersion = version;
                downloadUrl = url;
                assetSize = size;
                state = State.AVAILABLE;
                statusMessage = "Ada update v" + version + " (terpasang v"
                        + installed + ", " + formatSize(size) + ").";
            }
            notifyListener();
        } catch (IOException e) {
            Log.w(TAG, "Update check failed", e);
            fail("Gagal cek update: tidak bisa terhubung ke GitHub. "
                    + "Periksa koneksi lalu coba lagi.");
        } catch (Exception e) {
            Log.w(TAG, "Update check failed", e);
            fail("Gagal cek update: " + e.getMessage());
        }
    }

    // ---------------------------------------------------------- download

    public void downloadAndVerify() {
        final String url;
        final String version;
        synchronized (this) {
            if (state != State.AVAILABLE || downloadUrl == null) {
                return;
            }
            url = downloadUrl;
            version = availableVersion;
            cancelDownload.set(false);
            progressPercent = 0;
            state = State.DOWNLOADING;
            statusMessage = "Mengunduh v" + version + "… 0%";
        }
        notifyListener();
        executor.execute(() -> downloadInBackground(url, version));
    }

    public void cancelDownload() {
        cancelDownload.set(true);
    }

    private void downloadInBackground(String url, String version) {
        File dir = new File(appContext.getCacheDir(), "updates");
        //noinspection ResultOfMethodCallIgnored
        dir.mkdirs();
        File part = new File(dir, "SFreshReborn-v" + version + ".apk.part");
        File apk = new File(dir, "SFreshReborn-v" + version + ".apk");
        try {
            HttpURLConnection conn = openGet(url);
            int code = conn.getResponseCode();
            if (code != HttpURLConnection.HTTP_OK) {
                throw new IOException("HTTP " + code);
            }
            long total = conn.getContentLengthLong();
            if (total <= 0) {
                synchronized (this) {
                    total = assetSize;
                }
            }
            long done = 0;
            int lastPercent = -1;
            try (InputStream in = conn.getInputStream();
                 OutputStream out = new FileOutputStream(part)) {
                byte[] buffer = new byte[64 * 1024];
                int read;
                while ((read = in.read(buffer)) != -1) {
                    if (cancelDownload.get()) {
                        out.close();
                        //noinspection ResultOfMethodCallIgnored
                        part.delete();
                        synchronized (this) {
                            state = State.AVAILABLE;
                            progressPercent = -1;
                            statusMessage = "Unduhan dibatalkan. Update v"
                                    + version + " masih tersedia.";
                        }
                        notifyListener();
                        return;
                    }
                    out.write(buffer, 0, read);
                    done += read;
                    int percent = total > 0
                            ? (int) Math.min(100, done * 100 / total) : -1;
                    if (percent != lastPercent) {
                        lastPercent = percent;
                        synchronized (this) {
                            progressPercent = percent;
                            statusMessage = percent >= 0
                                    ? "Mengunduh v" + version + "… " + percent
                                            + "% (" + formatSize(done) + " / "
                                            + formatSize(total) + ")"
                                    : "Mengunduh v" + version + "… "
                                            + formatSize(done);
                        }
                        notifyListener();
                    }
                }
            } finally {
                conn.disconnect();
            }
            if (total > 0 && done != total) {
                //noinspection ResultOfMethodCallIgnored
                part.delete();
                fail("Unduhan tidak lengkap (" + formatSize(done) + " dari "
                        + formatSize(total) + "). Coba unduh lagi.");
                return;
            }
            //noinspection ResultOfMethodCallIgnored
            apk.delete();
            if (!part.renameTo(apk)) {
                fail("Gagal menyimpan file update. Coba lagi.");
                return;
            }
            synchronized (this) {
                state = State.VERIFYING;
                progressPercent = -1;
                statusMessage = "Memverifikasi file update…";
            }
            notifyListener();
            String problem = verifyApk(apk);
            if (problem != null) {
                //noinspection ResultOfMethodCallIgnored
                apk.delete();
                synchronized (this) {
                    state = State.AVAILABLE;
                    statusMessage = problem;
                }
                notifyListener();
                return;
            }
            synchronized (this) {
                verifiedApk = apk;
                state = State.READY_TO_INSTALL;
                statusMessage = "v" + version + " terunduh dan terverifikasi. "
                        + "Siap dipasang.";
            }
            notifyListener();
        } catch (IOException e) {
            Log.w(TAG, "Download failed", e);
            //noinspection ResultOfMethodCallIgnored
            part.delete();
            synchronized (this) {
                state = State.AVAILABLE;
                progressPercent = -1;
                statusMessage = "Gagal mengunduh update: tidak bisa "
                        + "terhubung / koneksi putus. Coba lagi.";
            }
            notifyListener();
        }
    }

    /** Returns null when the APK is safe to install, else the reason. */
    private String verifyApk(File apk) {
        PackageManager pm = appContext.getPackageManager();
        int flags = Build.VERSION.SDK_INT >= 28
                ? PackageManager.GET_SIGNING_CERTIFICATES
                : PackageManager.GET_SIGNATURES;
        PackageInfo archive = pm.getPackageArchiveInfo(apk.getAbsolutePath(), flags);
        if (archive == null) {
            return "File update rusak / bukan APK yang valid. Unduhan dibuang.";
        }
        // Known quirk: signatures of an archive are only filled when the
        // source paths point at the file.
        if (archive.applicationInfo != null) {
            archive.applicationInfo.sourceDir = apk.getAbsolutePath();
            archive.applicationInfo.publicSourceDir = apk.getAbsolutePath();
        }
        if (!appContext.getPackageName().equals(archive.packageName)) {
            return "File update bukan SFresh Reborn (" + archive.packageName
                    + "). Unduhan dibuang.";
        }
        if (longVersionCode(archive) <= longVersionCode(installedInfo())) {
            return "File update versinya tidak lebih baru dari yang "
                    + "terpasang. Unduhan dibuang.";
        }
        Set<String> archiveCerts = certDigests(archive);
        Set<String> installedCerts = certDigests(installedInfo());
        if (archiveCerts.isEmpty() || !archiveCerts.equals(installedCerts)) {
            return "Tanda tangan file update tidak sama dengan aplikasi "
                    + "terpasang. Unduhan dibuang demi keamanan.";
        }
        return null;
    }

    private Set<String> certDigests(PackageInfo info) {
        Set<String> digests = new HashSet<>();
        if (info == null) {
            return digests;
        }
        Signature[] signatures;
        if (Build.VERSION.SDK_INT >= 28 && info.signingInfo != null) {
            signatures = info.signingInfo.getApkContentsSigners();
        } else {
            signatures = info.signatures;
        }
        if (signatures == null) {
            return digests;
        }
        try {
            MessageDigest sha256 = MessageDigest.getInstance("SHA-256");
            for (Signature signature : signatures) {
                byte[] digest = sha256.digest(signature.toByteArray());
                StringBuilder hex = new StringBuilder(digest.length * 2);
                for (byte b : digest) {
                    hex.append(String.format(Locale.US, "%02x", b));
                }
                digests.add(hex.toString());
            }
        } catch (Exception e) {
            Log.w(TAG, "Cert digest failed", e);
            digests.clear();
        }
        return digests;
    }

    // ----------------------------------------------------------- install

    /**
     * Starts the PackageInstaller session for the verified APK. Caller
     * (dashboard) must have confirmed install permission first.
     */
    public void install() {
        final File apk;
        final String version;
        synchronized (this) {
            if (state != State.READY_TO_INSTALL || verifiedApk == null) {
                return;
            }
            apk = verifiedApk;
            version = availableVersion;
            state = State.INSTALLING;
            statusMessage = "Memasang v" + version + "…";
        }
        notifyListener();
        executor.execute(() -> installInBackground(apk, version));
    }

    private void installInBackground(File apk, String version) {
        PackageInstaller installer =
                appContext.getPackageManager().getPackageInstaller();
        PackageInstaller.Session session = null;
        try {
            PackageInstaller.SessionParams params = new PackageInstaller
                    .SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
            int sessionId = installer.createSession(params);
            session = installer.openSession(sessionId);
            try (OutputStream out = session.openWrite("update.apk", 0, apk.length());
                 InputStream in = new FileInputStream(apk)) {
                byte[] buffer = new byte[64 * 1024];
                int read;
                while ((read = in.read(buffer)) != -1) {
                    out.write(buffer, 0, read);
                }
                session.fsync(out);
            }
            Intent resultIntent = new Intent(appContext, InstallReceiver.class)
                    .setAction(InstallReceiver.ACTION_INSTALL_RESULT);
            // Mutable: the system fills in status extras on commit.
            PendingIntent pending = PendingIntent.getBroadcast(
                    appContext, sessionId, resultIntent,
                    PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_MUTABLE);
            session.commit(pending.getIntentSender());
            session.close();
            session = null;
            // Result arrives via InstallReceiver (confirmation UI, success,
            // failure, or user cancellation).
        } catch (Exception e) {
            Log.w(TAG, "Install session failed", e);
            if (session != null) {
                try {
                    session.abandon();
                } catch (Exception ignored) {
                }
            }
            synchronized (this) {
                state = State.READY_TO_INSTALL;
                statusMessage = "Gagal memulai pemasangan: " + e.getMessage()
                        + " Coba pasang lagi.";
            }
            notifyListener();
        }
    }

    /** Called by InstallReceiver with the PackageInstaller outcome. */
    void onInstallResult(int status, String message) {
        synchronized (this) {
            switch (status) {
                case PackageInstaller.STATUS_SUCCESS:
                    clearSavedUpdate(prefs());
                    availableVersion = null;
                    downloadUrl = null;
                    verifiedApk = null;
                    state = State.UP_TO_DATE;
                    statusMessage = "Update terpasang. Versi sekarang v"
                            + installedVersionName() + ".";
                    break;
                case PackageInstaller.STATUS_PENDING_USER_ACTION:
                    statusMessage = "Menunggu konfirmasi pemasangan…";
                    break;
                case PackageInstaller.STATUS_FAILURE_ABORTED:
                    state = State.READY_TO_INSTALL;
                    statusMessage = "Pemasangan dibatalkan. File update masih "
                            + "tersimpan, bisa dipasang kapan saja.";
                    break;
                default:
                    state = State.READY_TO_INSTALL;
                    statusMessage = "Pemasangan gagal"
                            + (message == null || message.isEmpty()
                                    ? " (kode " + status + ")."
                                    : ": " + message)
                            + " Coba pasang lagi.";
                    break;
            }
        }
        notifyListener();
    }

    // ------------------------------------------------------------ helpers

    private void fail(String message) {
        synchronized (this) {
            // Keep a known-available update actionable after a failed
            // re-check instead of dropping to a dead error state.
            state = availableVersion != null ? State.AVAILABLE : State.ERROR;
            progressPercent = -1;
            statusMessage = message;
        }
        notifyListener();
    }

    private void notifyListener() {
        mainHandler.post(() -> {
            Listener current;
            synchronized (this) {
                current = listener;
            }
            if (current != null) {
                current.onUpdateStateChanged();
            }
        });
    }

    private void clearSavedUpdate(SharedPreferences prefs) {
        prefs.edit()
                .remove(KEY_AVAIL_VERSION)
                .remove(KEY_AVAIL_URL)
                .remove(KEY_AVAIL_SIZE)
                .apply();
    }

    private PackageInfo installedInfo() {
        try {
            int flags = Build.VERSION.SDK_INT >= 28
                    ? PackageManager.GET_SIGNING_CERTIFICATES
                    : PackageManager.GET_SIGNATURES;
            return appContext.getPackageManager()
                    .getPackageInfo(appContext.getPackageName(), flags);
        } catch (Exception e) {
            return null;
        }
    }

    private String installedVersionName() {
        PackageInfo info = installedInfo();
        return info != null && info.versionName != null ? info.versionName : "0";
    }

    private static long longVersionCode(PackageInfo info) {
        if (info == null) {
            return -1;
        }
        return Build.VERSION.SDK_INT >= 28
                ? info.getLongVersionCode() : info.versionCode;
    }

    /** Numeric dotted-version compare: 1.10.0 &gt; 1.9.9. */
    static int compareVersions(String a, String b) {
        int[] pa = parseVersion(a);
        int[] pb = parseVersion(b);
        if (pa == null || pb == null) {
            return 0;
        }
        int len = Math.max(pa.length, pb.length);
        for (int i = 0; i < len; i++) {
            int va = i < pa.length ? pa[i] : 0;
            int vb = i < pb.length ? pb[i] : 0;
            if (va != vb) {
                return Integer.compare(va, vb);
            }
        }
        return 0;
    }

    private static int[] parseVersion(String version) {
        if (version == null) {
            return null;
        }
        String[] parts = version.trim().split("\\.");
        int[] numbers = new int[parts.length];
        for (int i = 0; i < parts.length; i++) {
            try {
                numbers[i] = Integer.parseInt(parts[i]);
            } catch (NumberFormatException e) {
                return null;
            }
        }
        return numbers;
    }

    private static String formatSize(long bytes) {
        if (bytes <= 0) {
            return "?";
        }
        if (bytes < 1024 * 1024) {
            return String.format(Locale.US, "%.0f KB", bytes / 1024.0);
        }
        return String.format(Locale.US, "%.1f MB", bytes / (1024.0 * 1024.0));
    }

    private static HttpURLConnection openGet(String url) throws IOException {
        HttpURLConnection conn =
                (HttpURLConnection) new URL(url).openConnection();
        conn.setConnectTimeout(15000);
        conn.setReadTimeout(30000);
        conn.setRequestProperty("User-Agent", "SFresh-Reborn-Updater");
        conn.setRequestProperty("Accept", "application/vnd.github+json");
        // Default instance follow-redirects handles the GitHub asset
        // redirect (github.com -> objects.githubusercontent.com, https).
        return conn;
    }

    private static String httpGetString(String url) throws IOException {
        HttpURLConnection conn = openGet(url);
        try {
            int code = conn.getResponseCode();
            if (code != HttpURLConnection.HTTP_OK) {
                throw new IOException("HTTP " + code);
            }
            StringBuilder body = new StringBuilder();
            try (BufferedReader reader = new BufferedReader(new InputStreamReader(
                    conn.getInputStream(), StandardCharsets.UTF_8))) {
                String line;
                while ((line = reader.readLine()) != null) {
                    body.append(line);
                }
            }
            return body.toString();
        } finally {
            conn.disconnect();
        }
    }
}
