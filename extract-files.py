#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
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
    'device/xiaomi/fog',
    'hardware/xiaomi',
    'vendor/qcom/common/vendor/display',
    'vendor/qcom/common/vendor/display/4.19',
    'vendor/qcom/common/vendor/gps-legacy',
    'vendor/qcom/common/vendor/media/legacy',
    "vendor/qcom/common/system/display",
]


def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f"{lib}_{partition}" if partition == "vendor" else None

lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'libmmosal',
        'vendor.qti.hardware.wifidisplaysession@1.0',
        'vendor.display.color@1.0',
        'vendor.display.color@1.1',
        'vendor.display.color@1.2',
        'vendor.display.color@1.3',
        'vendor.display.color@1.4',
        'vendor.display.color@1.5',
        'vendor.display.postproc@1.0',
    ): lib_fixup_vendor_suffix,
    'libwpa_client': lib_fixup_remove,
}

blob_fixups: blob_fixups_user_type = {
    'vendor/etc/seccomp_policy/atfwd@2.0.policy': blob_fixup()
        .add_line_if_missing('gettid: 1'),

    ('vendor/lib64/libwvhidl.so', 'vendor/lib64/mediadrm/libwvdrmengine.so'): blob_fixup()
        .add_needed('libcrypto_shim.so'),

    # "${SIGSCAN}" -p "13 0A 00 94" -P "1F 20 03 D5"
    'vendor/lib64/vendor.qti.hardware.camera.postproc@1.0-service-impl.so': blob_fixup()
        .sig_replace('13 0A 00 94', '1F 20 03 D5'),

    # sed -i 's/%d\/on/%d\/../g'  (panjang pola sama, 5 byte)
    'vendor/bin/mi_thermald': blob_fixup()
        .binary_regex_replace(b'%d/on', b'%d/..'),

    # llvm-strip --strip-debug + patchelf --add-needed
    'vendor/lib64/camera/components/com.qti.node.mialgocontrol.so': blob_fixup()
        .strip_debug_sections()
        .add_needed('libpiex_shim.so'),

    # Use VNDK 32 libhidlbase
    # patchelf 0.8 --remove-needed + sed "s/libhidltransport.so/libhidlbase-v32.so\x00/"
    'vendor/lib64/libvendor.goodix.hardware.biometrics.fingerprint@2.1.so': blob_fixup()
        .patchelf_version('0_8')
        .remove_needed('libhidlbase.so')
        .binary_regex_replace(rb'libhidltransport\.so', b'libhidlbase-v32.so\x00'),
}

module = ExtractUtilsModule(
    'fog',
    'xiaomi',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()