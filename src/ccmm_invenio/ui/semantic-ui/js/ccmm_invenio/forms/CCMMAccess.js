// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

import React from "react";
import { buildUID } from "react-searchkit";
import Overridable from "react-overridable";
import { i18next } from "@translations/ccmm_invenio";
import { computeSectionCompletion } from "@js/oarepo_ui/forms";
import { AccessRightField } from "@js/invenio_rdm_records";

export const CCMMAccess = {
  key: "access",
  label: i18next.t("Access"),
  hidden: ({ formikValues, reduxState, record, initialRecord }) => {
    return !reduxState.deposit.permissions?.can_manage_record_access;
  },
  saveOnTabChange: true,
  component: (tabConfig) => {
    const { formConfig, record } = tabConfig;
    const {
      permissions,
      allowRecordRestriction,
      recordRestrictionGracePeriod,
    } = formConfig.config;
    const { overridableIdPrefix } = formConfig;

    return (
      <Overridable id={buildUID(overridableIdPrefix, "Access")} {...tabConfig}>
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
      </Overridable>
    );
  },
  includesPaths: ["access"],
  sectionCompletion: ({ formikValues, reduxState, includesPaths }) => {
    return computeSectionCompletion({
      formikValues,
      reduxState,
      includesPaths,
    });
  },
};
