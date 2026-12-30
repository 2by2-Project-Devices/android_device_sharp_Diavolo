/*
 * SPDX-FileCopyrightText: 2by2 Project
 * SPDX-License-Identifier: Apache-2.0
 */

#define LOG_TAG "android.hardware.keymaster@3.0-service.diavolo"

#include <android-base/logging.h>
#include <hidl/HidlTransportSupport.h>

#include "KeymasterDevice.h"

using ::android::OK;
using ::android::sp;
using ::android::hardware::configureRpcThreadpool;
using ::android::hardware::joinRpcThreadpool;
using ::android::hardware::keymaster::V3_0::IKeymasterDevice;
using ::android::hardware::keymaster::V3_0::implementation::KeymasterDevice;

int main() {
    // The stock implementation is a passthrough library, which this loads into the process
    sp<IKeymasterDevice> impl = IKeymasterDevice::getService("default", true /* getStub */);
    CHECK(impl != nullptr) << "Could not load the stock implementation";

    configureRpcThreadpool(1, true /* callerWillJoin */);

    sp<IKeymasterDevice> device = new KeymasterDevice(impl);
    CHECK_EQ(device->registerAsService(), OK) << "Could not register the service";

    joinRpcThreadpool();
    return 1;
}
