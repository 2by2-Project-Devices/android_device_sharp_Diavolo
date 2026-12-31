/*
 * SPDX-FileCopyrightText: The 2by2 Project
 * SPDX-License-Identifier: Apache-2.0
 */

package jp.project2by2.diavololed;

import android.app.Notification;
import android.app.NotificationManager;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;

import java.util.HashMap;
import java.util.Map;

public class LedNotificationListener extends NotificationListenerService {

    // key -> post time of the notifications we have seen
    private final Map<String, Long> mPostTimes = new HashMap<>();

    @Override
    public void onListenerConnected() {
        LedController.get(this).start();
        mPostTimes.clear();
        StatusBarNotification[] active = getActiveNotifications();
        if (active != null) {
            for (StatusBarNotification sbn : active) {
                mPostTimes.put(sbn.getKey(), sbn.getPostTime());
            }
        }
    }

    @Override
    public void onNotificationPosted(StatusBarNotification sbn, RankingMap rankingMap) {
        Long prev = mPostTimes.put(sbn.getKey(), sbn.getPostTime());
        boolean update = prev != null;
        // Re-sends without a new post (auto-grouping, ranking changes) never alert.
        boolean reposted = update && prev == sbn.getPostTime();
        if (!reposted && shouldAlert(sbn, rankingMap, update)) {
            LedController.get(this).onNotification();
        }
    }

    @Override
    public void onNotificationRemoved(StatusBarNotification sbn) {
        mPostTimes.remove(sbn.getKey());
    }

    private boolean shouldAlert(StatusBarNotification sbn, RankingMap rankingMap,
            boolean update) {
        Notification n = sbn.getNotification();
        if (sbn.isOngoing() || getPackageName().equals(sbn.getPackageName())) return false;
        if ((n.flags & Notification.FLAG_GROUP_SUMMARY) != 0) return false;
        if (update && (n.flags & Notification.FLAG_ONLY_ALERT_ONCE) != 0) return false;

        Ranking ranking = new Ranking();
        if (rankingMap == null || !rankingMap.getRanking(sbn.getKey(), ranking)) return true;
        return ranking.getImportance() >= NotificationManager.IMPORTANCE_DEFAULT
                && !ranking.isSuspended();
    }
}
