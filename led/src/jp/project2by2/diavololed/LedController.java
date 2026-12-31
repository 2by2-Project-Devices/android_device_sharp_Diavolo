/*
 * SPDX-FileCopyrightText: The 2by2 Project
 * SPDX-License-Identifier: Apache-2.0
 */

package jp.project2by2.diavololed;

import android.app.NotificationManager;
import android.content.BroadcastReceiver;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.SharedPreferences;
import android.os.BatteryManager;
import android.os.SystemProperties;
import android.os.Vibrator;
import android.telephony.TelephonyManager;
import android.util.Log;

import androidx.preference.PreferenceManager;

/**
 * Decides what the LEDs should show and hands it to the vendor daemon (diavololed)
 * through diavolo.led.* properties. The daemon does the timing.
 */
public final class LedController {
    private static final String TAG = "DiavoloLed";

    public static final String KEY_ENABLED = "led_enabled";
    public static final String KEY_COLOR = "led_color";
    private static final String DEFAULT_COLOR = "ffffff";

    private static final String PROP = "diavolo.led.";

    // Battery lamp thresholds (%)
    private static final int BATTERY_LOW = 20;
    private static final int BATTERY_MEDIUM = 50;
    private static final int BATTERY_HIGH = 80;

    private static LedController sInstance;

    private final Context mContext;
    private boolean mStarted;
    private boolean mRinging;
    private int mNotifySeq = SystemProperties.getInt(PROP + "notify", 0);

    public static synchronized LedController get(Context context) {
        if (sInstance == null) {
            sInstance = new LedController(context.getApplicationContext());
        }
        return sInstance;
    }

    private LedController(Context context) {
        mContext = context;
    }

    public synchronized void start() {
        if (mStarted) return;
        mStarted = true;

        preview(null);
        mContext.getSystemService(Vibrator.class).addVibratorStateListener(
                vibrating -> setProp("vibrating", vibrating ? "1" : "0"));
        mContext.registerReceiver(mBatteryReceiver,
                new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
        mContext.registerReceiver(mPhoneStateReceiver,
                new IntentFilter(TelephonyManager.ACTION_PHONE_STATE_CHANGED));

        // Enable by default and respect a user who revoked access.
        try {
            mContext.getSystemService(NotificationManager.class)
                    .setNotificationListenerAccessGranted(
                            new ComponentName(mContext, LedNotificationListener.class),
                            true, /* userSet= */ false);
        } catch (RuntimeException e) {
            Log.e(TAG, "Failed to grant notification listener access", e);
        }

        applySettings();
    }

    private SharedPreferences prefs() {
        return PreferenceManager.getDefaultSharedPreferences(mContext);
    }

    public boolean isEnabled() {
        return prefs().getBoolean(KEY_ENABLED, true);
    }

    public synchronized void applySettings() {
        setProp("color", prefs().getString(KEY_COLOR, DEFAULT_COLOR));
        setProp("ring", mRinging && isEnabled() ? "1" : "0");
    }

    /** Show a colour while it is being picked; null stops the preview. */
    public void preview(String color) {
        setProp("preview", color != null ? color : "");
    }

    /** An alerting notification was posted. */
    public synchronized void onNotification() {
        if (!isEnabled() || mRinging) return;
        setProp("notify", Integer.toString(++mNotifySeq));
    }

    private synchronized void setRinging(boolean ringing) {
        mRinging = ringing;
        setProp("ring", ringing && isEnabled() ? "1" : "0");
    }

    private void setProp(String key, String value) {
        try {
            SystemProperties.set(PROP + key, value);
        } catch (RuntimeException e) {
            Log.e(TAG, "Failed to set " + PROP + key, e);
        }
    }

    private final BroadcastReceiver mBatteryReceiver = new BroadcastReceiver() {
        @Override
        public void onReceive(Context context, Intent intent) {
            int level = intent.getIntExtra(BatteryManager.EXTRA_LEVEL, -1);
            int scale = intent.getIntExtra(BatteryManager.EXTRA_SCALE, 100);
            if (level < 0 || scale <= 0) return;
            int percent = level * 100 / scale;
            boolean plugged = intent.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) != 0;

            String state;
            if (plugged) {
                state = percent < BATTERY_MEDIUM ? "red"
                        : percent < BATTERY_HIGH ? "yellow" : "green";
            } else {
                state = percent <= BATTERY_LOW ? "low" : "off";
            }
            setProp("battery", state);
        }
    };

    private final BroadcastReceiver mPhoneStateReceiver = new BroadcastReceiver() {
        @Override
        public void onReceive(Context context, Intent intent) {
            String state = intent.getStringExtra(TelephonyManager.EXTRA_STATE);
            setRinging(TelephonyManager.EXTRA_STATE_RINGING.equals(state));
        }
    };
}
