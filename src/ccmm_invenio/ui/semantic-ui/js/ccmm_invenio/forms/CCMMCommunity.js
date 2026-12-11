// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

import React from "react";
import { buildUID } from "react-searchkit";
import _get from "lodash/get";
import Overridable from "react-overridable";
import { useSelector } from "react-redux";
import { i18next } from "@translations/ccmm_invenio";
import { CommunityHeader } from "@js/oarepo_communities/components";
import { computeSectionCompletion, isFilled } from "@js/oarepo_ui/forms";
import {
  swappedApiConfigs,
  communitySelectionOverrides,
} from "./CCMMCommunityAndAccessHelpers";

const getSelectedCommunity = (reduxState) =>
  _get(reduxState, "deposit.editorState.selectedCommunity");

// Community is selected.
const hasCommunity = (reduxState) => isFilled(getSelectedCommunity(reduxState));

// If community is `undefined`, it is not decided yet, but `null` means user deliberately chose no community.
const isCommunityDecided = (reduxState) =>
  getSelectedCommunity(reduxState) !== undefined;

export const CCMMCommunity = {
  key: "community",
  label: i18next.t("Community"),
  saveOnTabChange: true,
  lockTabChange: (_formik, reduxState) => !isCommunityDecided(reduxState),
  readOnly: ({ reduxState }) => isCommunityDecided(reduxState),
  component: (tabConfig) => {
    const { formConfig, readOnly } = tabConfig;
    const { overridableIdPrefix } = formConfig;
    const community = useSelector(getSelectedCommunity);

    return (
      <Overridable
        id={buildUID(overridableIdPrefix, "Communities")}
        {...tabConfig}
      >
        <CommunityHeader
          community={community}
          imagePlaceholderLink={"/static/images/square-placeholder.png"}
          record={tabConfig.initialRecord}
          readOnly={readOnly}
          apiConfigs={swappedApiConfigs}
          overriddenComponents={communitySelectionOverrides}
        />
      </Overridable>
    );
  },
  sectionCompletion: ({ formikValues, reduxState, includesPaths }) => {
    const formikCompletion = computeSectionCompletion({
      formikValues,
      reduxState,
      includesPaths,
    });
    const communityCompletion = hasCommunity(reduxState) ? 1 : 0;
    return (
      (formikCompletion * includesPaths.length + communityCompletion) /
      (includesPaths.length + 1)
    );
  },
  includesPaths: ["access"],
};
