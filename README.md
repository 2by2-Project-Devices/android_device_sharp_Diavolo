# Android device tree for SHARP AQUOS R compact (SHV41)

| Feature      | Specification                                  |
| ------------ | ---------------------------------------------- |
| Codename     | Diavolo                                        |
| SoC          | Qualcomm Snapdragon 660 (SDM660)               |
| Display      | 1080 x 2032, 120 Hz                            |
| Shipped with | Android 8.0.0, Linux 4.4                       |
| Partitions   | Non-A/B, with a dedicated recovery partition   |
| Boot image   | Header version 0, device trees appended        |

The tree is only complete enough to build the recovery image so far.

adb is always available in recovery, without authentication.
fastbootd can flash although the bootloader is locked.
