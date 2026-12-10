// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

import React, { useEffect, useRef } from "react";
import { buildUID } from "react-searchkit";
import Overridable from "react-overridable";
import { useSelector } from "react-redux";
import { Container, Image } from "semantic-ui-react";
import { i18next } from "@translations/ccmm_invenio";
import { CommunityHeader, AccessRightField } from "@js/invenio_rdm_records";
import { computeSectionCompletion, isFilled } from "@js/oarepo_ui/forms";
import {
  swappedApiConfigs,
  communitySelectionOverrides,
} from "./CCMMCommunityAndAccessHelpers";
import _get from "lodash/get";

const getSelectedCommunity = (reduxState) =>
  _get(reduxState, "deposit.editorState.selectedCommunity");

const hasCommunity = (reduxState) => isFilled(getSelectedCommunity(reduxState));

const CommunityAndAccessSection = (tabConfig) => {
  const { formConfig, readOnly, next } = tabConfig;
  const {
    hide_community_selection: hideCommunitySelection,
    permissions,
    allowRecordRestriction,
    recordRestrictionGracePeriod,
  } = formConfig.config;
  const { overridableIdPrefix } = formConfig;

  const community = useSelector(getSelectedCommunity);
  const communityWasSelected = useRef(isFilled(community));

  useEffect(() => {
    const communityIsSelected = isFilled(community);
    if (communityIsSelected && !communityWasSelected.current) {
      next();
    }
    communityWasSelected.current = communityIsSelected;
  }, [community, next]);

  return (
    <>
      <Overridable
        id={buildUID(overridableIdPrefix, "Communities")}
        {...tabConfig}
      >
        {readOnly ? (
          <>
            {/* TODO: make read-only section */}
            <p>READ-ONLY</p>
            <CommunityHeader
              imagePlaceholderLink={"/static/images/square-placeholder.png"}
              record={tabConfig.initialRecord}
              apiConfigs={swappedApiConfigs}
              overriddenComponents={communitySelectionOverrides}
            />
          </>
        ) : (
          <CommunityHeader
            imagePlaceholderLink={"/static/images/square-placeholder.png"}
            record={tabConfig.initialRecord}
            apiConfigs={swappedApiConfigs}
            overriddenComponents={communitySelectionOverrides}
          />
        )}
      </Overridable>

      {/* <Overridable
        id={buildUID(overridableIdPrefix, "Access")}
        {...tabConfig}
      >
        <AccessRightField
          label={i18next.t("Visibility")}
          record={record}
          labelIcon="shield"
          fieldPath="access"
          showMetadataAccess={permissions?.can_manage_record_access}
          recordRestrictionGracePeriod={recordRestrictionGracePeriod}
          allowRecordRestriction={allowRecordRestriction}
          id="visibility-section"
        />
      </Overridable> */}
    </>
  );
};

export const CCMMCommunityAndAccess = {
  key: "community-and-access",
  label: i18next.t("Community and Access"),
  saveOnTabChange: true,
  lockTabChange: (_formik, reduxState) => !hasCommunity(reduxState),
  readOnly: ({ reduxState }) => hasCommunity(reduxState),
  component: CommunityAndAccessSection,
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
