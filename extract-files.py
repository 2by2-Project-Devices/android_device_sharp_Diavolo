#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2by2 Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'device/sharp/Diavolo',
    'hardware/qcom-caf/sdm660',
    'hardware/qcom-caf/wlan',
    'vendor/qcom/opensource/commonsys/display',
    'vendor/qcom/opensource/dataservices',
    'vendor/qcom/opensource/display',
]

lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
}

blob_fixups: blob_fixups_user_type = {
    'system_ext/etc/permissions/qcrilhook.xml': blob_fixup()
        .regex_replace('/product/framework/', '/system_ext/framework/'),
    'system_ext/etc/permissions/qti_libpermissions.xml': blob_fixup()
        .regex_replace('name="android.hidl.manager-V1.0-java', 'name="android.hidl.manager@1.0-java'),
    ('vendor/etc/data/dsi_config.xml', 'vendor/etc/data/netmgr_config.xml'): blob_fixup()
        .fix_xml(),
    # qseecomd is newer than the keymaster HAL and announces its listeners with
    # another property. This name fits into both.
    'vendor/bin/qseecomd': blob_fixup()
        .binary_regex_replace(b'vendor\\.sys\\.listeners\\.registered\x00', b'vendor.sys.listeners.reg\x00\x00\x00\x00\x00\x00\x00\x00'),
    ('vendor/lib/libznr.so', 'vendor/lib/soundfx/libznrwrapper.so'): blob_fixup()
        .add_needed('liblog.so')
        .clear_symbol_version('__aeabi_memcpy')
        .clear_symbol_version('__aeabi_memset')
        .clear_symbol_version('__gnu_Unwind_Find_exidx'),
    # The keymaster TA compares these with the versions in the boot image
    # header, which stay at the stock values.
    'vendor/lib64/hw/android.hardware.keymaster@3.0-impl-qti.so': blob_fixup()
        .binary_regex_replace(b'ro\\.build\\.version\\.release\x00', b'ro.vendor.km.os_version\x00\x00')
        .binary_regex_replace(b'ro\\.build\\.version\\.security_patch\x00', b'ro.vendor.km.security_patch\x00\x00\x00\x00\x00'),
    'vendor/lib64/libbtnv.so': blob_fixup()
        .binary_regex_replace(b'.bt_nv.bin', b'.bt_nv.noo'),
    'vendor/lib64/libkeymasterdeviceutils.so': blob_fixup()
        .binary_regex_replace(b'sys\\.listeners\\.registered\x00', b'vendor.sys.listeners.reg\x00'),
}  # fmt: skip

module = ExtractUtilsModule(
    'Diavolo',
    'sharp',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
