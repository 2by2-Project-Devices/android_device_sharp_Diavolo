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

## Sensors

- All of the sensors are behind a sensor hub, LAPIS ML630Q790, with its own
  driver in the kernel. The sensor stack of Qualcomm on the ADSP is not used.
- `sensors.sdm660.so` talks to `/dev/shub_io_*` and to the input devices
  `light_sensor` and `proximity_sensor`. It applies the calibration of the
  factory through `/dev/shub_io_diag` when it starts.
- The backlight driver already applies a gamma curve to the brightness. Keep
  `sys.brightness.disable_gamma_conversion` set, or it is applied twice.
