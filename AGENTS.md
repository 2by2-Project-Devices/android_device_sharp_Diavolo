# AGENTS.md - device/sharp/Diavolo

Standalone device tree of the SHARP AQUOS R compact (SHV41, SDM660). Load the
agent skill series of the `agents` repository before working on it.

## Bootloader

- ABL is locked for good and there is no fastboot. It verifies boot and
  recovery with Verified Boot 1.0 (`boot_signer`), not with AVB 2.0. A
  self-signed image boots with a yellow warning. `bootimg/bootimg.mk` signs the
  images and checks them.
- The signing certificate has to expire before 2050. ABL cannot read later
  dates.
- The device trees are appended to the kernel. ABL picks one by msm-id
  `<317 0>` and board-id `<31 0>` (SK71, the retail SHV41).
- The recovery partition is the only way back. Never write to it, or to `misc`,
  without the consent of the owner of the device. Power + volume down enters
  recovery and does not depend on `misc` or `boot`.

## Version numbers

ABL passes the OS version and the security patch level of the boot image to the
keymaster TA. The TA rejects keys from newer versions, so a version that has
been used once cannot be taken back without losing the keys. All of these stay
at the values of the stock ROM and have to match each other:

- `--os_version` and `--os_patch_level` in `BoardConfig.mk`
- `ro.vendor.km.os_version` and `ro.vendor.km.security_patch` in `vendor.prop`.
  `extract-files.py` patches the keymaster HAL to read these.
- `VENDOR_SECURITY_PATCH`

## Keymaster

`keymaster/` replaces the stock service and wraps the stock implementation. The
TA fails with `UNSUPPORTED_KEY_SIZE` for an EC key that comes with both
`KEY_SIZE` and `EC_CURVE`, which is what keystore2 sends. The wrapper drops the
curve when the size implies it. Without this, every EC key and the key
attestation fail.

`VtsHalKeymasterV3_0TargetTest` talks to the HAL directly. Three of its key
generation tests fail because the keys report the OS version of the stock ROM.
Never run its `DeleteAllKeys` and `DestroyAttestationIds` tests.

## Widevine

- The HAL is the 32-bit one of the stock ROM. `libwvhidl_shim` repairs the empty
  vectors in its replies. Without it, clients get `UNKNOWN_ERROR` in place of
  `ERROR_DRM_NOT_PROVISIONED`, and no app starts the provisioning.
- The keybox is in the persist partition.

## Partitions

- No dynamic partitions. system and vendor are written by the OTA package only.
- First stage init mounts system and vendor from the fstab in the boot ramdisk.
  Only `/dev/block/by-name` exists at that point, not `/dev/block/bootdevice`.
- `metadata` is too small for a filesystem, `/metadata` is a tmpfs.
- userdata is not encrypted.

## Blobs

Everything comes from the stock ROM unless a comment in
`proprietary-files.txt` names another source. The stock ROM uses Linux 4.4, so
some of its blobs do not work with the 4.19 kernel.

## Camera

- The camera stack is the 32-bit mm-camera of the stock ROM. The kernel needs
  `CONFIG_MSMB_CAMERA_SHARP` for its ioctls and `CONFIG_ION_LEGACY` for its
  buffers.
- Back: `ov16880_sp`. Front: `ov8856_sp`. The other sensors in the stock ROM
  belong to reference boards.
- `persist.camera.HAL3.enabled` has to be 1. The HAL1 part allocates
  `GraphicBuffer` with the size it had in Android 8.0 and would write past it.
- `libsensor1` is a stub in `libshims`. The stock one waits 5 seconds for the
  sensor service of the ADSP, which does not exist here, and the camera cannot
  close before that. Do not add the blob back.

## Sensors

- All of the sensors are behind a sensor hub, LAPIS ML630Q790, with its own
  driver in the kernel. The sensor stack of Qualcomm on the ADSP is not used.
- `sensors.sdm660.so` talks to `/dev/shub_io_*` and to the input devices
  `light_sensor` and `proximity_sensor`. It applies the calibration of the
  factory through `/dev/shub_io_diag` when it starts.
- The backlight driver already applies a gamma curve to the brightness. Keep
  `sys.brightness.disable_gamma_conversion` set, or it is applied twice.

## Thermal

The 4.19 kernel cannot run the stock thermal-engine. The Pixel thermal HAL
replaces it with `configs/thermal_info_config.json`.

- The skin temperature is `in_temp_skin_temp_input` of the PMIC (`aux_therm` of
  stock). No thermal zone has it, so the `bms` entry redirects its path.
- The charging limits are the values of stock. The CPU limits start later than on
  stock on purpose: `/oem/etc/thermal-engine.conf` limits the big cores from
  40 degrees, which is felt in daily use.
- Only virtual sensors are watched. A watched ADC zone needs write access to its
  trip points, and falls back to polling every 2 seconds without it.
- CPU junction temperatures stay with the kernel (`cpu*-step`, `gpu-step`).
- The kernel limits the big cores while the battery voltage is low (`vbat_adc`):
  1.75 GHz below 3.35 V, two cores below 3.28 V, none below 3.2 V. Do not go back
  to the single step of stock, which takes all four at 3.4 V and returns them at
  3.6 V. An aged battery stays below 3.6 V under load at less than about half
  charge, so they never come back and everything runs on the little cores.
  This is rarely seen with the charger connected. Write 1 to
  `battery/input_suspend` to test over USB, and compare
  `stats/time_in_state_ms` of the `cpu-isolate*` cooling devices.

## Power

Keep the INTERACTIVE boost finite. The mode stays enabled while the
screen is on. DISPLAY_UPDATE_IMMINENT covers the first frames after
SurfaceFlinger has been idle, even without touch input.

INTERACTION uses Duration 0 because the DispIdle thread ends the hint
on idle or timeout. Repeated input extends the HAL wait without issuing
another DoHint, so a separate JSON timer can expire during a gesture.
Keep the sustained input floors below the short wake and redraw boosts.
Check active time as well as frequency. An idle GPU can retain its last rate.

The last value of a `*MinFreq` node in `configs/powerhint.json` is its idle
value. The HAL writes it at the end of every hint, over the value from
`init.qcom.post_boot.sh`. Keep the two equal.

The governors of `*-cpu-ddr-lat` have to read `mem_latency` after boot. They
fall back to `powersave` without an error in the script when SELinux denies
the perf counters, and the memory clock then ignores latency-bound tasks.

## Memory

Keep `ro.lmk.lowmem_min_oom_score` above 1000. By default, lmkd of Android 17
kills a cached app whenever free memory is below the high watermark. With 3 GB
that is the normal state, so nearly every app switch becomes a cold start.

Keep the `config_pinner*PinBytes` overlays at 0. The defaults of Android 17 lock
the launcher and WebView, 73 MB, out of a page cache of about 430 MB. An overlay
that only drops the older pinner lists still gets those defaults.

`init/init.diavolo.memory.sh` sets `memory.low` for SystemUI, system_server and
the launcher. Without it their pages are evicted during sleep, and SystemUI waits
about a second for the eMMC after an unlock. A child gets nothing beyond the value
of its parent, so raise `apps` and `system` together with their children.

Use the system_ext service and /data/system/packages.list for owner app IDs.
The vendor shell cannot enumerate platform app cmdlines across MLS categories.
A successful root shell test misses this denial. After a cold boot and first
unlock, verify both app limits before running any manual helper.

UID 1000 also includes SurfaceFlinger and other processes. On this kernel
reclaim can scan the whole group once its usage exceeds its effective
`memory.low`. Check `memory.current` and the change in `pgscan` in
`memory.stat` during an unlock, including the launcher animation.

With GMS, watch for repeated reads from EROFS in `z_erofs_runqueue`.
Keep room in zram for the processes that wake together. lmkd caps
free swap at the sum of free RAM and inactive file pages multiplied by
the compression ratio. Recheck that ratio against `/sys/block/zram0/mm_stat`
when changing the compression algorithm.

## Notification LED

The PM660L RGB lamp uses the red, green and blue brightness nodes and
red/breath. Keep those four files labeled sysfs_diavolo_led. The Lineage
lights HAL probes brightness for read access and would otherwise compete
with diavololed for the lamp. The HAL still owns lcd-backlight.

DiavoloLed publishes diavolo.led.* properties. Use Android vibrator state
callbacks here because the kernel has no timed_output/vibrator/enable.

Keep DiavoloLed's privileged permission allowlist in system_ext alongside
the APK. Missing ACCESS_VIBRATOR_STATE stops system_server at systemReady,
even with a platform signature. Check the packaged manifest against the
allowlist after permission changes, including permissions from libraries.
