# Android device tree for SHARP AQUOS R compact (SHV41)

| Feature      | Specification                                  |
| ------------ | ---------------------------------------------- |
| Codename     | Diavolo                                        |
| SoC          | Qualcomm Snapdragon 660 (SDM660)               |
| Display      | 1080 x 2032, 120 Hz                            |
| Shipped with | Android 8.0.0, Linux 4.4                       |
| Partitions   | Non-A/B, with a dedicated recovery partition   |
| Boot image   | Header version 0, device trees appended        |

adb is always available in recovery, without authentication.
fastbootd can flash although the bootloader is locked.

## Status

Works: display at 120 Hz, touch, audio, Wi-Fi, Bluetooth, sensors, SIM, mobile
data and SMS.

Not reliable yet: camera. The preview stops at times.

Added but not verified yet: VoLTE, NFC. Widevine reports L1, playback is not
tested.

Not supported yet: GNSS, FeliCa payment, TV tuner, FM radio, VoWiFi, display
color calibration.

The SIM lock is stored in the modem. The ROM does not have the app of stock that
applies an unlock which the carrier granted, so do that on stock first.

## Installing

The bootloader has no fastboot and is never unlocked. The recovery partition is
the only way back, so nothing here writes to it.

- Hold power + volume down to enter recovery. Do not use `adb reboot recovery`:
  it stores the request in `misc`, and the device then stays in recovery until
  that is cleared.
- Format data when coming from the stock ROM. Its userdata is encrypted with
  keys that are bound to the stock boot image.
- Sideload the OTA package. Do not flash single images: the images of one build
  belong together.
- Keep the "Update recovery" option of the updater off.

See `AGENTS.md` for the constraints of the bootloader.

## Performance

The power HAL briefly raises CPU, GPU and memory bandwidth floors on
wake and when rendering resumes. Check frame times at 120 Hz after a
screen-off interval and after a pause with the screen on.

Continuous input uses lower CPU and GPU floors after the initial boost.
The power HAL releases the interaction boost on
display idle or timeout. Test this by typing, navigating home and
expanding Quick Settings in succession.

Under memory pressure, lmkd can free cached apps when less than 25% of
effective swap is free or the page cache thrashes. This leaves room
for wake and unlock at the cost of some extra cold starts. Check frame
times through the unlock animation and compare cold starts when
switching between a dozen apps twice.

After the first unlock, check memory.low under /sys/fs/cgroup/apps/uid_*
for SystemUI (224 MiB) and Launcher3 (96 MiB). Resolve their UIDs with
cmd package list packages -U --user 0. Check the values before applying
manual overrides.

## Notification LED

Settings > Notifications > LED lamp controls incoming calls and
notifications. Tap a color to preview it and confirm to save it.
Notification access is enabled by default and can be revoked.

The battery indicator works independently. While plugged in it shows red
below 50%, yellow from 50% to 79%, and green from 80%. When unplugged
at 20% or less it pulses red.
