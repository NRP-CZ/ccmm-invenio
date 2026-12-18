// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

import _get from "lodash/get";

/**
 * Retrieve selected community from the redux state.
 * @param reduxState state
 * @returns retrieved selected community
 */
export function getSelectedCommunity(reduxState) {
  return _get(reduxState, "deposit.editorState.selectedCommunity");
}
