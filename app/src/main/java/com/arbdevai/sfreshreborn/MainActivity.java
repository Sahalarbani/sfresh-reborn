package com.arbdevai.sfreshreborn;

import android.app.Activity;
import android.content.ComponentName;
import android.content.Intent;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.BaseAdapter;
import android.widget.Button;
import android.widget.GridView;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.Toast;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.ArrayList;
import java.util.List;

/**
 * SFresh Reborn dashboard: preview grid, apply, update, about.
 * Applying opens SLauncher settings (there is no public apply intent;
 * the user picks the pack there). Update is in-app from v1.0.0
 * ({@link InAppUpdater}: check GitHub Releases, download, verify,
 * install) — that is the pack's only use of its two permissions,
 * INTERNET and REQUEST_INSTALL_PACKAGES. The Releases page link stays
 * as a manual fallback.
 */
public class MainActivity extends Activity {

    private static final String RELEASES_URL =
            "https://github.com/Sahalarbani/sfresh-reborn/releases";
    private static final int BG = Color.rgb(18, 18, 22);
    private static final int TEXT = Color.rgb(245, 245, 247);
    private static final int MUTED = Color.rgb(170, 170, 180);
    private static final int ACCENT = Color.rgb(34, 197, 94);

    private final List<String[]> icons = new ArrayList<>(); // drawable, name, category

    private InAppUpdater updater;
    private TextView updateStatus;
    private ProgressBar updateProgress;
    private Button checkButton;
    private Button actionButton;
    /** True only while the user is in install-permission settings. */
    private boolean awaitingInstallPermission;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        loadIconList();

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(BG);
        int pad = dp(16);
        root.setPadding(pad, pad, pad, pad);

        TextView title = text("SFresh Reborn", 26, TEXT, true);
        root.addView(title);
        root.addView(text(icons.size() + " ikon • squircle lembut 3D, warna brand, "
                + "glyph mirip logo asli",
                13, MUTED, false));

        Button apply = button("Terapkan ke SLauncher");
        apply.setOnClickListener(v -> applyToSLauncher());
        root.addView(apply, margins(12, 6));
        root.addView(text("Membuka Pengaturan SLauncher. Pilih: Tampilan → Paket ikon "
                + "→ SFresh Reborn. (SLauncher tidak punya intent terapkan publik, "
                + "jadi pack tidak bisa memasang dirinya sendiri.)", 12, MUTED, false));

        updater = InAppUpdater.get(this);

        LinearLayout updateRow = new LinearLayout(this);
        updateRow.setOrientation(LinearLayout.HORIZONTAL);
        checkButton = button("Cek update");
        checkButton.setOnClickListener(v -> updater.check(true));
        updateRow.addView(checkButton, new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        actionButton = button("");
        actionButton.setOnClickListener(v -> onUpdateAction());
        LinearLayout.LayoutParams actionLp = new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        actionLp.leftMargin = dp(8);
        updateRow.addView(actionButton, actionLp);
        root.addView(updateRow, margins(12, 6));

        updateProgress = new ProgressBar(this, null,
                android.R.attr.progressBarStyleHorizontal);
        updateProgress.setMax(100);
        updateProgress.setVisibility(View.GONE);
        root.addView(updateProgress, margins(0, 6));

        updateStatus = text("", 12, MUTED, false);
        root.addView(updateStatus);
        root.addView(text("Update dicek, diunduh, dan dipasang langsung dari "
                + "sini (GitHub Releases Sahalarbani/sfresh-reborn); izin internet "
                + "dan install hanya dipakai untuk itu. Versi terpasang: "
                + versionName() + ".", 12, MUTED, false));
        TextView releasesLink = text("Atau buka halaman Releases di browser",
                12, ACCENT, false);
        releasesLink.setOnClickListener(v -> openReleases());
        root.addView(releasesLink, margins(4, 0));

        GridView grid = new GridView(this);
        grid.setNumColumns(4);
        grid.setVerticalSpacing(dp(10));
        grid.setHorizontalSpacing(dp(10));
        grid.setPadding(0, dp(16), 0, dp(16));
        grid.setAdapter(new IconAdapter());
        root.addView(grid, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));

        root.addView(text("Tentang: ikon gaya squircle lembut dengan glyph mengikuti logo "
                + "aplikasinya supaya gampang dikenali. Nama aplikasi "
                + "hanya untuk pemetaan; logo dan merek adalah milik pemiliknya "
                + "masing-masing, pack ini tidak berafiliasi dengan mereka. "
                + "Permintaan penghapusan: buka issue di repo GitHub Sahalarbani/sfresh-reborn.",
                12, MUTED, false));

        setContentView(root);

        updater.setListener(this::renderUpdate);
        renderUpdate();
        updater.check(false); // automatic, throttled inside
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (updater == null) {
            return;
        }
        renderUpdate();
        // Returning from the install-permission settings with a verified
        // update waiting: continue straight to installing. Gated on the
        // flag so resuming after a cancelled install confirmation does
        // not relaunch it in a loop.
        if (awaitingInstallPermission) {
            awaitingInstallPermission = false;
            if (updater.state() == InAppUpdater.State.READY_TO_INSTALL
                    && getPackageManager().canRequestPackageInstalls()) {
                updater.install();
            }
        }
    }

    @Override
    protected void onDestroy() {
        if (updater != null) {
            updater.setListener(null);
        }
        super.onDestroy();
    }

    private void onUpdateAction() {
        switch (updater.state()) {
            case AVAILABLE:
                updater.downloadAndVerify();
                break;
            case DOWNLOADING:
                updater.cancelDownload();
                break;
            case READY_TO_INSTALL:
                if (getPackageManager().canRequestPackageInstalls()) {
                    updater.install();
                } else {
                    requestInstallPermission();
                }
                break;
            default:
                break;
        }
    }

    private void requestInstallPermission() {
        awaitingInstallPermission = true;
        Toast.makeText(this,
                "Izinkan SFresh Reborn memasang update, lalu kembali ke sini "
                        + "— pemasangan lanjut otomatis.",
                Toast.LENGTH_LONG).show();
        try {
            startActivity(new Intent(
                    Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                    Uri.parse("package:" + getPackageName())));
        } catch (Exception e) {
            Toast.makeText(this,
                    "Buka Pengaturan → Aplikasi → SFresh Reborn → "
                            + "Pasang aplikasi tidak dikenal → Izinkan.",
                    Toast.LENGTH_LONG).show();
        }
    }

    private void renderUpdate() {
        if (updater == null || updateStatus == null) {
            return;
        }
        InAppUpdater.State state = updater.state();
        String version = updater.availableVersion();
        updateStatus.setText(updater.statusMessage());

        boolean busy = state == InAppUpdater.State.CHECKING
                || state == InAppUpdater.State.DOWNLOADING
                || state == InAppUpdater.State.VERIFYING
                || state == InAppUpdater.State.INSTALLING;
        checkButton.setEnabled(!busy);
        checkButton.setText(state == InAppUpdater.State.CHECKING
                ? "Mengecek…" : "Cek update");

        switch (state) {
            case AVAILABLE:
                actionButton.setVisibility(View.VISIBLE);
                actionButton.setEnabled(true);
                actionButton.setText("Unduh & pasang v" + version);
                break;
            case DOWNLOADING:
                actionButton.setVisibility(View.VISIBLE);
                actionButton.setEnabled(true);
                actionButton.setText("Batalkan unduhan");
                break;
            case VERIFYING:
                actionButton.setVisibility(View.VISIBLE);
                actionButton.setEnabled(false);
                actionButton.setText("Memverifikasi…");
                break;
            case READY_TO_INSTALL:
                actionButton.setVisibility(View.VISIBLE);
                actionButton.setEnabled(true);
                actionButton.setText(getPackageManager()
                        .canRequestPackageInstalls()
                        ? "Pasang update v" + version
                        : "Beri izin install lalu pasang");
                break;
            case INSTALLING:
                actionButton.setVisibility(View.VISIBLE);
                actionButton.setEnabled(false);
                actionButton.setText("Memasang…");
                break;
            default:
                actionButton.setVisibility(View.GONE);
                break;
        }

        if (state == InAppUpdater.State.DOWNLOADING) {
            updateProgress.setVisibility(View.VISIBLE);
            int percent = updater.progressPercent();
            updateProgress.setIndeterminate(percent < 0);
            if (percent >= 0) {
                updateProgress.setProgress(percent);
            }
        } else {
            updateProgress.setVisibility(View.GONE);
        }
    }

    private void applyToSLauncher() {
        Intent intent = new Intent();
        intent.setComponent(new ComponentName(
                "com.arbdevai.slauncher",
                "com.arbdevai.slauncher.settings.SLauncherSettingsActivity"));
        try {
            startActivity(intent);
        } catch (Exception e) {
            Toast.makeText(this,
                    "SLauncher tidak ditemukan. Terapkan manual: Pengaturan "
                            + "launcher → Paket ikon → SFresh Reborn",
                    Toast.LENGTH_LONG).show();
        }
    }

    private void openReleases() {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(RELEASES_URL)));
        } catch (Exception e) {
            Toast.makeText(this, RELEASES_URL, Toast.LENGTH_LONG).show();
        }
    }

    private String versionName() {
        try {
            return getPackageManager().getPackageInfo(getPackageName(), 0).versionName;
        } catch (Exception e) {
            return "?";
        }
    }

    private void loadIconList() {
        try (BufferedReader r = new BufferedReader(
                new InputStreamReader(getAssets().open("icons.txt")))) {
            String line;
            while ((line = r.readLine()) != null) {
                String[] parts = line.split("\t");
                if (parts.length >= 2) {
                    icons.add(parts);
                }
            }
        } catch (Exception ignored) {
            // Preview is best-effort; the pack mapping does not depend on it.
        }
    }

    private class IconAdapter extends BaseAdapter {
        @Override public int getCount() { return icons.size(); }
        @Override public Object getItem(int i) { return icons.get(i); }
        @Override public long getItemId(int i) { return i; }

        @Override
        public View getView(int i, View convert, ViewGroup parent) {
            LinearLayout cell;
            ImageView img;
            TextView label;
            if (convert instanceof LinearLayout) {
                cell = (LinearLayout) convert;
                img = (ImageView) cell.getChildAt(0);
                label = (TextView) cell.getChildAt(1);
            } else {
                cell = new LinearLayout(MainActivity.this);
                cell.setOrientation(LinearLayout.VERTICAL);
                cell.setGravity(Gravity.CENTER_HORIZONTAL);
                img = new ImageView(MainActivity.this);
                int size = dp(64);
                cell.addView(img, new LinearLayout.LayoutParams(size, size));
                label = text("", 11, MUTED, false);
                label.setGravity(Gravity.CENTER);
                label.setMaxLines(1);
                cell.addView(label);
            }
            String[] item = icons.get(i);
            int id = getResources().getIdentifier(item[0], "drawable", getPackageName());
            if (id != 0) {
                // Icons ship 256px; decode sampled (128px) for the 64dp
                // preview cells to save memory.
                BitmapFactory.Options opts = new BitmapFactory.Options();
                opts.inSampleSize = 2;
                img.setImageBitmap(BitmapFactory.decodeResource(getResources(), id, opts));
            } else {
                img.setImageDrawable(null);
            }
            label.setText(item[1]);
            return cell;
        }
    }

    private TextView text(String s, int sp, int color, boolean bold) {
        TextView tv = new TextView(this);
        tv.setText(s);
        tv.setTextSize(sp);
        tv.setTextColor(color);
        if (bold) {
            tv.setTypeface(Typeface.DEFAULT_BOLD);
        }
        return tv;
    }

    private Button button(String s) {
        Button b = new Button(this);
        b.setText(s);
        b.setTextColor(Color.WHITE);
        b.setBackgroundColor(ACCENT);
        b.setAllCaps(false);
        return b;
    }

    private LinearLayout.LayoutParams margins(int top, int bottom) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT);
        lp.topMargin = dp(top);
        lp.bottomMargin = dp(bottom);
        return lp;
    }

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }
}
