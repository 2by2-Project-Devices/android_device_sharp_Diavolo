/*
 * SPDX-FileCopyrightText: 2by2 Project
 * SPDX-License-Identifier: Apache-2.0
 */

#include "KeymasterDevice.h"

#include <optional>
#include <vector>

namespace android::hardware::keymaster::V3_0::implementation {

namespace {

uint32_t curveSize(EcCurve curve) {
    switch (curve) {
        case EcCurve::P_224:
            return 224;
        case EcCurve::P_256:
            return 256;
        case EcCurve::P_384:
            return 384;
        case EcCurve::P_521:
            return 521;
    }
    return 0;
}

// Keystore passes both KEY_SIZE and EC_CURVE for EC keys, but Android 8 only passed KEY_SIZE. The
// trusted application fails with UNSUPPORTED_KEY_SIZE when it gets both, even if they match. Drop
// a curve that the size already implies, and leave a mismatch to the trusted application.
hidl_vec<KeyParameter> dropImpliedCurve(const hidl_vec<KeyParameter>& params) {
    std::optional<uint32_t> keySize;
    for (const auto& param : params) {
        if (param.tag == Tag::KEY_SIZE) keySize = param.f.integer;
    }

    std::vector<KeyParameter> result;
    result.reserve(params.size());
    for (const auto& param : params) {
        if (param.tag == Tag::EC_CURVE && keySize == curveSize(param.f.ecCurve)) continue;
        result.push_back(param);
    }
    return result;
}

}  // namespace

Return<void> KeymasterDevice::getHardwareFeatures(getHardwareFeatures_cb _hidl_cb) {
    return impl_->getHardwareFeatures(_hidl_cb);
}

Return<ErrorCode> KeymasterDevice::addRngEntropy(const hidl_vec<uint8_t>& data) {
    return impl_->addRngEntropy(data);
}

Return<void> KeymasterDevice::generateKey(const hidl_vec<KeyParameter>& keyParams,
                                          generateKey_cb _hidl_cb) {
    return impl_->generateKey(dropImpliedCurve(keyParams), _hidl_cb);
}

Return<void> KeymasterDevice::importKey(const hidl_vec<KeyParameter>& params, KeyFormat keyFormat,
                                        const hidl_vec<uint8_t>& keyData, importKey_cb _hidl_cb) {
    return impl_->importKey(dropImpliedCurve(params), keyFormat, keyData, _hidl_cb);
}

Return<void> KeymasterDevice::getKeyCharacteristics(const hidl_vec<uint8_t>& keyBlob,
                                                    const hidl_vec<uint8_t>& clientId,
                                                    const hidl_vec<uint8_t>& appData,
                                                    getKeyCharacteristics_cb _hidl_cb) {
    return impl_->getKeyCharacteristics(keyBlob, clientId, appData, _hidl_cb);
}

Return<void> KeymasterDevice::exportKey(KeyFormat keyFormat, const hidl_vec<uint8_t>& keyBlob,
                                        const hidl_vec<uint8_t>& clientId,
                                        const hidl_vec<uint8_t>& appData, exportKey_cb _hidl_cb) {
    return impl_->exportKey(keyFormat, keyBlob, clientId, appData, _hidl_cb);
}

Return<void> KeymasterDevice::attestKey(const hidl_vec<uint8_t>& keyToAttest,
                                        const hidl_vec<KeyParameter>& attestParams,
                                        attestKey_cb _hidl_cb) {
    return impl_->attestKey(keyToAttest, attestParams, _hidl_cb);
}

Return<void> KeymasterDevice::upgradeKey(const hidl_vec<uint8_t>& keyBlobToUpgrade,
                                         const hidl_vec<KeyParameter>& upgradeParams,
                                         upgradeKey_cb _hidl_cb) {
    return impl_->upgradeKey(keyBlobToUpgrade, upgradeParams, _hidl_cb);
}

Return<ErrorCode> KeymasterDevice::deleteKey(const hidl_vec<uint8_t>& keyBlob) {
    return impl_->deleteKey(keyBlob);
}

Return<ErrorCode> KeymasterDevice::deleteAllKeys() {
    return impl_->deleteAllKeys();
}

Return<ErrorCode> KeymasterDevice::destroyAttestationIds() {
    return impl_->destroyAttestationIds();
}

Return<void> KeymasterDevice::begin(KeyPurpose purpose, const hidl_vec<uint8_t>& key,
                                    const hidl_vec<KeyParameter>& inParams, begin_cb _hidl_cb) {
    return impl_->begin(purpose, key, inParams, _hidl_cb);
}

Return<void> KeymasterDevice::update(uint64_t operationHandle,
                                     const hidl_vec<KeyParameter>& inParams,
                                     const hidl_vec<uint8_t>& input, update_cb _hidl_cb) {
    return impl_->update(operationHandle, inParams, input, _hidl_cb);
}

Return<void> KeymasterDevice::finish(uint64_t operationHandle,
                                     const hidl_vec<KeyParameter>& inParams,
                                     const hidl_vec<uint8_t>& input,
                                     const hidl_vec<uint8_t>& signature, finish_cb _hidl_cb) {
    return impl_->finish(operationHandle, inParams, input, signature, _hidl_cb);
}

Return<ErrorCode> KeymasterDevice::abort(uint64_t operationHandle) {
    return impl_->abort(operationHandle);
}

}  // namespace android::hardware::keymaster::V3_0::implementation
