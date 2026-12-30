#
# SPDX-FileCopyrightText: 2by2 Project
# SPDX-License-Identifier: Apache-2.0
#

# Add common definitions for Qualcomm
$(call inherit-product, hardware/qcom-caf/common/common.mk)

# Get non-open-source specific aspects
$(call inherit-product-if-exists, vendor/sharp/Diavolo/Diavolo-vendor.mk)

# Properties
PRODUCT_COMPATIBLE_PROPERTY_OVERRIDE := true

# Boot animation
TARGET_SCREEN_HEIGHT := 2032
TARGET_SCREEN_WIDTH := 1080

# fastbootd
# The bootloader stays locked, allow flashing from fastbootd anyway.
$(call soong_config_set_bool,fastbootd,bypass_lock_state,true)

# Init scripts
PRODUCT_PACKAGES += \
    fstab.qcom \
    init.qcom.recovery.rc

$(call soong_config_set,libinit,vendor_init_lib,//$(LOCAL_PATH):libinit_Diavolo)

# ION
$(call soong_config_set_bool,libion,legacy_impl,true)

# Partitions
PRODUCT_BUILD_CACHE_IMAGE := false
# Needed as long as BOARD_SYSTEMIMAGE_PARTITION_SIZE is not set. The kernel
# rules depend on the file list of the system image.
PRODUCT_BUILD_SYSTEM_IMAGE := true

# Screen density
PRODUCT_AAPT_CONFIG := normal
PRODUCT_AAPT_PREF_CONFIG := xxhdpi

# Soong namespaces
PRODUCT_SOONG_NAMESPACES += \
    $(LOCAL_PATH)

# Storage
$(call inherit-product, $(SRC_TARGET_DIR)/product/emulated_storage.mk)
