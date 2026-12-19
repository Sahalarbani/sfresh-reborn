package com.arbdevai.sfreshreborn;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInstaller;
import android.widget.Toast;

/**
 * Receives the PackageInstaller session result for in-app updates.
 * Declared in the manifest (not exported) so the result still arrives
 * after the process is replaced by the updated pack. The confirmation
 * UI intent (STATUS_PENDING_USER_ACTION) is launched from here; every
 * outcome is also forwarded to {@link InAppUpdater} for the dashboard
 * and toasted so it is never silent.
 */
public class InstallReceiver extends BroadcastReceiver {

    static final String ACTION_INSTALL_RESULT =
            "com.arbdevai.sfreshreborn.INSTALL_RESULT";

    @Override
    public void onReceive(Context context, Intent intent) {
        if (!ACTION_INSTALL_RESULT.equals(intent.getAction())) {
            return;
        }
        int status = intent.getIntExtra(PackageInstaller.EXTRA_STATUS,
                PackageInstaller.STATUS_FAILURE);
        String message = intent.getStringExtra(
                PackageInstaller.EXTRA_STATUS_MESSAGE);

        if (status == PackageInstaller.STATUS_PENDING_USER_ACTION) {
            Intent confirm = intent.getParcelableExtra(Intent.EXTRA_INTENT);
            if (confirm != null) {
                confirm.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                try {
                    context.startActivity(confirm);
                } catch (Exception e) {
                    Toast.makeText(context,
                            "Tidak bisa membuka konfirmasi pemasangan update.",
                            Toast.LENGTH_LONG).show();
                }
            }
        } else if (status == PackageInstaller.STATUS_SUCCESS) {
            Toast.makeText(context, "SFresh Reborn berhasil diperbarui.",
                    Toast.LENGTH_LONG).show();
        } else if (status == PackageInstaller.STATUS_FAILURE_ABORTED) {
            Toast.makeText(context, "Pemasangan update dibatalkan.",
                    Toast.LENGTH_LONG).show();
        } else {
            Toast.makeText(context, "Pemasangan update gagal"
                            + (message == null || message.isEmpty()
                                    ? "." : ": " + message),
                    Toast.LENGTH_LONG).show();
        }

        InAppUpdater.get(context).onInstallResult(status, message);
    }
}
