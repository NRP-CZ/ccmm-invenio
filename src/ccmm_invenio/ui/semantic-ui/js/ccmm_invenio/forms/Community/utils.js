// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

import _get from "lodash/get";

export function getSelectedCommunity(reduxState) {
  return _get(reduxState, "deposit.editorState.selectedCommunity");
}

export function shouldShowCommunitySelectionButton(reduxState) {
  return _get(
    reduxState,
    "deposit.editorState.ui.showCommunitySelectionButton",
    true,
  );
}

export function isRecordSaved(reduxState) {
  return Boolean(_get(reduxState, "deposit.record.id"));
}

export function shouldShowCommunitySelection(reduxState) {
  return !_get(reduxState, "deposit.config.hide_community_selection");
}

/**
 * Whether the community step needs no further input from the user.
 *
 * `getSelectedCommunity` is `undefined` when nothing has been chosen yet and `null` when the user
 * deliberately chose no community. That `null` is not saved on the server, so after a reload it is
 * `undefined` again. Thus, the step also counts as decided when the choice can no longer
 * change, when the record was already saved, or when selection is hidden by the server.
 *
 * @param reduxState state
 */
export function isCommunityDecided(reduxState) {
  return (
    getSelectedCommunity(reduxState) !== undefined ||
    !shouldShowCommunitySelectionButton(reduxState) ||
    isRecordSaved(reduxState) ||
    !shouldShowCommunitySelection(reduxState)
  );
}
