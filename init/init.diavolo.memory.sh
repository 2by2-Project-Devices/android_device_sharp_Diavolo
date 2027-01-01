#! /vendor/bin/sh

#
# SPDX-FileCopyrightText: 2by2 Project
# SPDX-License-Identifier: Apache-2.0
#

# Keep the working set of the UI in memory while the device sleeps. Without
# this, kswapd evicts it for background work, and the first seconds after an
# unlock are spent on reading it back from the eMMC.

CG=/sys/fs/cgroup

# A limit only counts up to what the parent has, so the parents come first
echo 320M > $CG/apps/memory.low
echo 320M > $CG/system/memory.low
echo 320M > $CG/system/uid_1000/memory.low

# protect <process name> <memory.low>
# App UIDs differ between installations. The directory of the UID outlives the
# process, so a restart of the app keeps the value.
protect() {
    for dir in $CG/apps/uid_*/pid_*; do
        cmdline=$(tr '\0' '\n' 2>/dev/null < /proc/${dir##*_}/cmdline)
        if [ "${cmdline%%[[:space:]]*}" = "$1" ]; then
            echo $2 > ${dir%/*}/memory.low
            return 0
        fi
    done
    return 1
}

protect_wait() {
    for i in 1 2 3 4 5 6; do
        protect $1 $2 && return
        sleep 5
    done
}

protect_wait com.android.systemui 224M
protect_wait com.android.launcher3 96M
