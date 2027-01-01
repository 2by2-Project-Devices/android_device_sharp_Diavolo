#!/system/bin/sh
#
# SPDX-FileCopyrightText: 2by2 Project
# SPDX-License-Identifier: Apache-2.0
#

set -e

# Keep the UI working set in memory across suspend. A child can only
# protect as much as its parent, so set the parent limits first.
CG=/sys/fs/cgroup
echo 320M > "$CG/apps/memory.low"
echo 320M > "$CG/system/memory.low"
echo 320M > "$CG/system/uid_1000/memory.low"

# Use the package manager's app IDs for the owner. The UID cgroups
# survive process restarts. Reading other apps' proc entries needs MLS
# privileges even when the process is a platform app.
ui=
home=
while read -r package uid rest; do
    case "$uid" in ''|*[!0-9]*) continue ;; esac
    [ "$uid" -ge 10000 ] || continue
    case "$package" in
        com.android.systemui) ui=$uid ;;
        com.android.launcher3) home=$uid ;;
    esac
done < /data/system/packages.list

protect() {
    [ -n "$1" ] || return 1
    dir="$CG/apps/uid_$1"
    for delay in 0 1 2 3 4 5 6; do
        if [ -d "$dir" ]; then
            echo "$2" > "$dir/memory.low"
            return
        fi
        [ "$delay" = 6 ] || sleep 5
    done
    return 1
}

protect "$ui" 224M
if [ -n "$home" ]; then
    protect "$home" 96M
fi
