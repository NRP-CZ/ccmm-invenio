// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

import React, { useEffect, useRef } from "react";
import { buildUID } from "react-searchkit";
import Overridable from "react-overridable";
import { useSelector } from "react-redux";
import { i18next } from "@translations/ccmm_invenio";
import { CommunitySelectionField } from "@js/oarepo_communities/components";
import { isCommunityDecided, getSelectedCommunity } from "./Community/utils";

function CCMMCommunityComponent(tabConfig) {
  const { formConfig, readOnly, next, initialRecord } = tabConfig;
  const { overridableIdPrefix } = formConfig;
  const community = useSelector(getSelectedCommunity);

  // Only if no community was selected, then automatically advance to next tab.
  const previousCommunity = useRef(community);
  useEffect(() => {
    if (community === null && previousCommunity.current !== null) {
      next();
    }
    previousCommunity.current = community;
  }, [community, next]);

  return (
    <Overridable
      id={buildUID(overridableIdPrefix, "Communities")}
      {...tabConfig}
    >
      <CommunitySelectionField record={initialRecord} readOnly={readOnly} />
    </Overridable>
  );
}

export const CCMMCommunity = {
  key: "community",
  label: i18next.t("Community"),
  saveOnTabChange: true,
  lockTabChange: (_formik, reduxState) => !isCommunityDecided(reduxState),
  readOnly: ({ reduxState }) => isCommunityDecided(reduxState),
  component: CCMMCommunityComponent,
  sectionCompletion: ({ formikValues, reduxState, includesPaths }) => {
    return isCommunityDecided(reduxState) ? 1 : 0;
  },
  includesPaths: [],
};
