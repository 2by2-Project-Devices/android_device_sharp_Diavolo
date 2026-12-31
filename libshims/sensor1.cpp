/*
 * SPDX-FileCopyrightText: 2by2 Project
 * SPDX-License-Identifier: Apache-2.0
 */

// The camera stack asks the ADSP for gyro data through libsensor1. On this
// device the sensors are behind the sensor hub, so that service never shows up.
// The stock library waits 5 seconds for it, and the camera cannot close before.

#include <stddef.h>
#include <stdint.h>

namespace {

constexpr int kSuccess = 0;
constexpr int kFailed = 1;

}  // namespace

extern "C" {

int sensor1_open(void** handle, void* /*callback*/, intptr_t /*callback_data*/) {
    *handle = nullptr;
    return kFailed;
}

int sensor1_close(void* /*handle*/) {
    return kSuccess;
}

int sensor1_write(void* /*handle*/, void* /*header*/, void* /*message*/) {
    return kFailed;
}

int sensor1_alloc_msg_buf(void* /*handle*/, uint32_t /*size*/, void** buffer) {
    *buffer = nullptr;
    return kFailed;
}

int sensor1_free_msg_buf(void* /*handle*/, void* /*buffer*/) {
    return kSuccess;
}
}
