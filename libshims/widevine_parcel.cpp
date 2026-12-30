/*
 * SPDX-FileCopyrightText: 2by2 Project
 * SPDX-License-Identifier: Apache-2.0
 */

#include <dlfcn.h>
#include <hwbinder/Parcel.h>
#include <linux/android/binder.h>

using android::status_t;
using android::hardware::Parcel;

// Private in the header, but exported.
const binder_size_t* getObjects(const Parcel* parcel) asm("_ZNK7android8hardware6Parcel7objectsEv");

/*
 * hidl_vec keeps its pointer in a 64-bit field. The 32-bit Widevine library was
 * built when the constructor left the upper half uninitialized. For an empty
 * vector, a 64-bit client reads that half as a part of the pointer, rejects the
 * reply and never sees the status in it.
 */
extern "C" status_t _ZN7android8hardware6Parcel19writeEmbeddedBufferEPKvjPjjj(
        Parcel* parcel, const void* buffer, size_t length, size_t* handle, size_t parent_handle,
        size_t parent_offset) {
    static const auto original =
            reinterpret_cast<decltype(&_ZN7android8hardware6Parcel19writeEmbeddedBufferEPKvjPjjj)>(
                    dlsym(RTLD_NEXT, "_ZN7android8hardware6Parcel19writeEmbeddedBufferEPKvjPjjj"));

    // The original function validates the parent before it is safe to use.
    const status_t status = original(parcel, buffer, length, handle, parent_handle, parent_offset);
    if (status != android::OK || buffer != nullptr) {
        return status;
    }

    const auto* parent = reinterpret_cast<const binder_buffer_object*>(
            parcel->data() + getObjects(parcel)[parent_handle]);
    auto* pointer =
            reinterpret_cast<uint8_t*>(static_cast<uintptr_t>(parent->buffer)) + parent_offset;
    *reinterpret_cast<uint64_t*>(pointer) = 0;
    return status;
}
