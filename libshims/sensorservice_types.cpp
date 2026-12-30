/*
 * SPDX-FileCopyrightText: 2by2 Project
 * SPDX-License-Identifier: Apache-2.0
 */

#include <android/frameworks/sensorservice/1.0/types.h>

using android::frameworks::sensorservice::V1_0::Result;
using android::frameworks::sensorservice::V1_0::toString;

std::string toStringNotInlined(Result result) asm(
        "_ZN7android10frameworks13sensorservice4V1_08toStringENS2_6ResultE");
std::string toStringNotInlined(Result result) {
    return toString(result);
}
