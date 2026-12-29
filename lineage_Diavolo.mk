#
# SPDX-FileCopyrightText: 2by2 Project
# SPDX-License-Identifier: Apache-2.0
#

# Inherit from those products. Most specific first.
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/non_ab_device.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/product_launched_with_o.mk)

# Inherit from Diavolo device
AB_OTA_UPDATER := false
$(call inherit-product, device/sharp/Diavolo/device.mk)

# Inherit some common Lineage stuff.
$(call inherit-product, vendor/lineage/config/common_full_phone.mk)

# WitAqua stuff
PROCESSOR_INFO := Qualcomm Snapdragon 660
WITAQUA_MAINTAINER := kailua

PRODUCT_DEVICE := Diavolo
PRODUCT_NAME := lineage_Diavolo
PRODUCT_BRAND := SHARP
PRODUCT_MODEL := SHV41
PRODUCT_MANUFACTURER := SHARP

PRODUCT_GMS_CLIENTID_BASE := android-sharp

PRODUCT_BUILD_PROP_OVERRIDES += \
    BuildDesc="Diavolo-user 8.0.0 SB217 01.00.01 release-keys" \
    BuildFingerprint=SHARP/Diavolo/Diavolo:8.0.0/SB217/01.00.01:user/release-keys
