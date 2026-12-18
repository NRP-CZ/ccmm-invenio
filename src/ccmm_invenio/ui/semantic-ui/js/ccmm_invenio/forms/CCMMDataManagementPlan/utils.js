// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

// TODO: check for real data management plan, this is now mocked version
export function has_data_management_plan(community) {
  if (
    community &&
    community.metadata &&
    community.metadata.title &&
    community.metadata.title === "Test 2"
  ) {
    return true;
  }

  return false;
}
