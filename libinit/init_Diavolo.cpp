/*
 * SPDX-FileCopyrightText: 2by2 Project
 * SPDX-License-Identifier: Apache-2.0
 */

#include <string.h>
#include <unistd.h>

#define _REALLY_INCLUDE_SYS__SYSTEM_PROPERTIES_H_
#include <sys/_system_properties.h>

#include "vendor_init.h"

// SetProperty() cannot change read-only properties.
static void OverrideProperty(const char* name, const char* value) {
    prop_info* pi = const_cast<prop_info*>(__system_property_find(name));
    if (pi != nullptr) {
        __system_property_update(pi, value, strlen(value));
    } else {
        __system_property_add(name, strlen(name), value, strlen(value));
    }
}

void vendor_load_properties() {
    // userdebug builds are not debuggable unless the bootloader is unlocked,
    // which leaves recovery without any USB function.
    if (access("/system/bin/recovery", F_OK) == 0) {
        OverrideProperty("ro.debuggable", "1");
    }
}
