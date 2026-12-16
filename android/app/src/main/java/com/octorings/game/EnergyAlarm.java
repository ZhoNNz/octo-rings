package com.octorings.game;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;

/** Posts "Enerjin doldu!" when the game's energy is full again. The game schedules it. */
public class EnergyAlarm extends BroadcastReceiver {
    static final String CHANNEL = "energy";
    /** True while the game is on screen: then no notification is needed. */
    static volatile boolean foreground = false;

    static void channel(Context c) {
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationManager nm = c.getSystemService(NotificationManager.class);
            NotificationChannel ch = new NotificationChannel(CHANNEL, "Enerji", NotificationManager.IMPORTANCE_DEFAULT);
            ch.setDescription("Enerjin dolunca haber verir");
            nm.createNotificationChannel(ch);
        }
    }

    private static PendingIntent pending(Context c, String title, String body) {
        Intent i = new Intent(c, EnergyAlarm.class);
        if (title != null) { i.putExtra("t", title); i.putExtra("b", body); }
        return PendingIntent.getBroadcast(c, 1, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    /** Inexact alarm: needs no special permission, may arrive a few minutes late. */
    static void schedule(Context c, long at, String title, String body) {
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        am.set(AlarmManager.RTC_WAKEUP, at, pending(c, title, body));
    }

    static void cancel(Context c) {
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        am.cancel(pending(c, null, null));
    }

    static boolean allowed(Context c) {
        return Build.VERSION.SDK_INT < 33
            || c.checkSelfPermission("android.permission.POST_NOTIFICATIONS") == PackageManager.PERMISSION_GRANTED;
    }

    @Override public void onReceive(Context c, Intent i) {
        if (foreground || !allowed(c)) return;
        channel(c);
        Intent open = new Intent(c, MainActivity.class)
            .setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent tap = PendingIntent.getActivity(c, 2, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(c, CHANNEL) : new Notification.Builder(c);
        String title = i.getStringExtra("t"), body = i.getStringExtra("b");
        b.setSmallIcon(R.drawable.ic_stat_energy)
         .setColor(0xFF1595EF)
         .setContentTitle(title != null ? title : "Enerjin doldu!")
         .setContentText(body != null ? body : "Ahtapot seni bekliyor.")
         .setAutoCancel(true)
         .setContentIntent(tap);
        c.getSystemService(NotificationManager.class).notify(1, b.build());
    }
}
