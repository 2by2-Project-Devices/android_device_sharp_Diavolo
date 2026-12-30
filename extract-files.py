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
    # Current versions of the Osaifu-Keitai service refuse to start the setup
    # without this key. The value is the same on every newer device.
    'system/etc/felica/mfs.cfg': blob_fixup()
        .regex_replace(r'\Z', '02020A04,market://details?id=com.felicanetworks.mfm.main\n'),
    'system_ext/etc/permissions/qcrilhook.xml': blob_fixup()
        .regex_replace('/product/framework/', '/system_ext/framework/'),
    'system_ext/etc/permissions/qti_libpermissions.xml': blob_fixup()
        .regex_replace('name="android.hidl.manager-V1.0-java', 'name="android.hidl.manager@1.0-java'),
    'system_ext/lib64/lib-imscamera.so': blob_fixup()
        .add_needed('libgui_shim.so'),
    'system_ext/lib64/lib-imsvideocodec.so': blob_fixup()
        .add_needed('libgui_shim.so')
        .replace_needed('libqdMetaData.so', 'libqdMetaData.system.so'),
    ('vendor/etc/data/dsi_config.xml', 'vendor/etc/data/netmgr_config.xml'): blob_fixup()
        .fix_xml(),
    # The trusted application is in the modem partition, which only the system
    # group can read.
    'vendor/etc/init/android.hardware.drm@1.0-service.widevine.rc': blob_fixup()
        .regex_replace('group mediadrm drmrpc', 'group mediadrm drmrpc system'),
    # This looks for the sensor in every directory of /sys/devices/soc, which is
    # /sys/devices/platform/soc on this kernel. The new name has the same length
    # and init makes it a link.
    'vendor/bin/hw/android.hardware.biometrics.fingerprint@2.1-service': blob_fixup()
        .remove_needed('libhidltransport.so')
        .binary_regex_replace(b'/sys/devices/soc', b'/dev/devices/soc'),
    'vendor/bin/hw/android.hardware.drm@1.0-service.widevine': blob_fixup()
        .add_needed('libbase_shim.so')
        .add_needed('libhidlbase.so')
        # Has to come before libhidlbase.so, and patchelf adds to the front.
        .add_needed('libwvhidl_shim.so')
        .remove_needed('android.hidl.base@1.0.so')
        .remove_needed('libhidltransport.so')
        .remove_needed('libhwbinder.so'),
    # qseecomd is newer than the keymaster HAL and announces its listeners with
    # another property. This name fits into both.
    'vendor/bin/qseecomd': blob_fixup()
        .binary_regex_replace(b'vendor\\.sys\\.listeners\\.registered\x00', b'vendor.sys.listeners.reg\x00\x00\x00\x00\x00\x00\x00\x00'),
    # Vendor cannot set ril.*. The new names have the same length.
    'vendor/bin/uimd': blob_fixup()
        .binary_regex_replace(b'ril\\.uim\\.init\x00', b'vendor.uim.i\x00')
        .binary_regex_replace(b'ril\\.uim\\.det\x00', b'vendor.uimd\x00'),
    # The main microphone is behind this switch, and this is the only path that
    # uses it without turning it on.
    'vendor/etc/mixer_paths.xml': blob_fixup()
        .regex_replace(
            r'( +)(<path name="handset-stereo-dmic-ef">\r?\n)',
            r'\1\2\1\1<ctl name="ADC1_INP1 Switch" value="1" />\n',
        ),
    'vendor/lib/hw/camera.sdm660.so': blob_fixup()
        .add_needed('android.frameworks.sensorservice@1.0_types.so')
        .add_needed('libui_shim.so')
        .remove_needed('libhidltransport.so')
        .binary_regex_replace(b'/data/misc/camera', b'/data/vendor/qcam')
        # registerBuffer() reads private_handle_t::size from its old offset, 0x34
        .sig_replace('49 6B 71 61', '89 6C 71 61')
        # The JPEG blob ID is 32 bits wide in the AIDL interface. Write all of
        # them instead of the lower half.
        .sig_replace('4F F0 FF 00 AD F8 A0 01', '4F F0 FF 00 CD F8 A0 01'),
    'vendor/lib/libarcsoft_smart_denoise.so': blob_fixup()
        .patchelf_version('0_9')
        .remove_needed('libandroid.so')
        .replace_needed('libstdc++.so', 'libstdc++_vendor.so'),
    # The FastRPC libraries that work with this kernel have no symbol versions.
    'vendor/lib/libfastcvadsp_stub.so': blob_fixup()
        .clear_symbol_version('remote_handle_close')
        .clear_symbol_version('remote_handle_invoke')
        .clear_symbol_version('remote_handle_open'),
    'vendor/lib/libseemore.so': blob_fixup()
        .clear_symbol_version('remote_handle_close')
        .clear_symbol_version('remote_handle_invoke')
        .clear_symbol_version('remote_handle_open')
        .replace_needed('libstdc++.so', 'libstdc++_vendor.so'),
    (
        'vendor/lib/libCipo_ae.so',
        'vendor/lib/libCipo_awb.so',
        'vendor/lib/libchromaflash.so',
        'vendor/lib/libdualcameraddm.so',
        'vendor/lib/libmmcamera_hdr_gb_lib.so',
        'vendor/lib/liboptizoom.so',
        'vendor/lib/librunADILZ_YUV.so',
        'vendor/lib/libts_detected_face_hal.so',
        'vendor/lib/libts_face_beautify_hal.so',
        'vendor/lib/libvideobokeh.so',
        'vendor/lib/libvidhance.so',
    ): blob_fixup()
        .patchelf_version('0_9')
        .replace_needed('libstdc++.so', 'libstdc++_vendor.so'),
    # Vendor cannot write to /data/misc. The new name has the same length.
    (
        'vendor/lib/libmm-qcamera.so',
        'vendor/lib/libmmcamera2_c2d_module.so',
        'vendor/lib/libmmcamera2_cpp_module.so',
        'vendor/lib/libmmcamera2_iface_modules.so',
        'vendor/lib/libmmcamera2_imglib_modules.so',
        'vendor/lib/libmmcamera2_isp_modules.so',
        'vendor/lib/libmmcamera2_mct.so',
        'vendor/lib/libmmcamera2_pproc_modules.so',
        'vendor/lib/libmmcamera2_q3a_core.so',
        'vendor/lib/libmmcamera2_sensor_modules.so',
        'vendor/lib/libmmcamera2_stats_algorithm.so',
        'vendor/lib/libmmcamera_dbg.so',
        'vendor/lib/libmmcamera_hvx_grid_sum.so',
        'vendor/lib/libmmcamera_imglib.so',
        'vendor/lib/libmmcamera_interface.so',
        'vendor/lib/libmmcamera_isp_mesh_rolloff44.so',
        'vendor/lib/libmmcamera_pdaf.so',
        'vendor/lib/libmmcamera_pdafcamif.so',
        'vendor/lib/libmmcamera_tintless_algo.so',
        'vendor/lib/libmmcamera_tintless_bg_pca_algo.so',
        'vendor/lib/libmmcamera_tuning.so',
        'vendor/lib/libshmmcamera_debug.so',
    ): blob_fixup()
        .binary_regex_replace(b'/data/misc/camera', b'/data/vendor/qcam'),
    'vendor/lib/libmmcamera2_stats_modules.so': blob_fixup()
        .remove_needed('libhidltransport.so')
        .binary_regex_replace(b'/data/misc/camera', b'/data/vendor/qcam'),
    'vendor/lib/libmmcamera_bokeh.so': blob_fixup()
        .remove_needed('libgui.so')
        .binary_regex_replace(b'/data/misc/camera', b'/data/vendor/qcam'),
    'vendor/lib/libprotobuf-cpp-lite-v26.so': blob_fixup()
        .fix_soname(),
    # Vendor cannot use /data/mediadrm. The library appends the UID to this, so
    # the parent has to be a directory of its own. The new name has the same
    # length.
    'vendor/lib/libwvhidl.so': blob_fixup()
        .binary_regex_replace(b'/data/mediadrm/IDM\x00', b'/data/vendor/wv/ID\x00')
        .remove_needed('android.hidl.base@1.0.so')
        .remove_needed('libhwbinder.so')
        .replace_needed('libprotobuf-cpp-lite.so', 'libprotobuf-cpp-lite-v26.so'),
    'vendor/lib/libmmcamera_ppeiscore.so': blob_fixup()
        .remove_needed('libgui.so'),
    'vendor/lib/libmmcamera_faceproc.so': blob_fixup()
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
