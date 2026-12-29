#
# Verified Boot 1.0 signature (boot_signer) for boot.img and recovery.img.
#
# Add to BoardConfig.mk (BOARD_AVB_ENABLE must not be true):
#
#   BOARD_CUSTOM_BOOTIMG := true
#   BOARD_CUSTOM_BOOTIMG_MK := vendor/extra/vb1/bootimg.mk
#
# BOARD_CUSTOM_BOOTIMG puts the signed images into target_files as
# BOOTABLE_IMAGES/, so that OTA packaging does not rebuild them unsigned.
#
# A locked device that checks the certificate carried in the signature boots
# these images in the YELLOW state. The default key is the public AVB test key.
#
# The certificate must expire before 2050. The XBL certificate parser reads
# UTCTime only, and a later date is encoded as GeneralizedTime, which makes the
# verification fail although boot_signer -verify accepts the image.
#

ifeq ($(BOARD_AVB_ENABLE),true)
$(error vendor/extra/vb1/bootimg.mk is for Verified Boot 1.0, do not set BOARD_AVB_ENABLE)
endif

VB1_DIR := $(call my-dir)
VB1_KEY ?= $(VB1_DIR)/avb_testkey_rsa2048
VB1_BOOT_SIGNER := $(HOST_OUT_EXECUTABLES)/boot_signer
VB1_SIGN_DEPS := $(VB1_BOOT_SIGNER) $(VB1_KEY).pk8 $(VB1_KEY).x509.pem

# $(1): image, $(2): target name (/boot or /recovery)
define vb1-sign-image
  $(VB1_BOOT_SIGNER) $(strip $(2)) $(1) $(VB1_KEY).pk8 $(VB1_KEY).x509.pem $(1)
endef

# boot.img
$(foreach b,$(INSTALLED_BOOTIMAGE_TARGET), $(eval $(call add-dependency,$(b),$(call bootimage-to-kernel,$(b)))))

$(INSTALLED_BOOTIMAGE_TARGET): $(MKBOOTIMG) $(INTERNAL_BOOTIMAGE_FILES) $(VB1_SIGN_DEPS)
	$(call pretty,"Target boot image (VB 1.0 signed): $@")
	$(MKBOOTIMG) --kernel $(call bootimage-to-kernel,$@) $(INTERNAL_BOOTIMAGE_ARGS) $(INTERNAL_MKBOOTIMG_VERSION_ARGS) $(BOARD_MKBOOTIMG_ARGS) --output $@
	$(call vb1-sign-image,$@,/boot)
	$(call assert-max-image-size,$@,$(call get-bootimage-partition-size,$@,boot))

$(call declare-container-license-metadata,$(INSTALLED_BOOTIMAGE_TARGET),SPDX-license-identifier-GPL-2.0-only SPDX-license-identifier-Apache-2.0,restricted notice,$(BUILD_SYSTEM)/LINUX_KERNEL_COPYING build/soong/licenses/LICENSE,"Boot Image",boot)
$(call declare-container-license-deps,$(INSTALLED_BOOTIMAGE_TARGET),$(INTERNAL_BOOTIMAGE_FILES),$(PRODUCT_OUT)/:/)

UNMOUNTED_NOTICE_VENDOR_DEPS += $(INSTALLED_BOOTIMAGE_TARGET)

# recovery.img
# Makefile has already added --kernel to INTERNAL_RECOVERYIMAGE_ARGS.
ifneq ($(INSTALLED_RECOVERYIMAGE_TARGET),)
$(INSTALLED_RECOVERYIMAGE_TARGET): $(recoveryimage-deps) $(VB1_SIGN_DEPS)
	$(call build-recoveryimage-target,$@,)
	$(call vb1-sign-image,$@,/recovery)
	$(call assert-max-image-size,$@,$(BOARD_RECOVERYIMAGE_PARTITION_SIZE))
endif
