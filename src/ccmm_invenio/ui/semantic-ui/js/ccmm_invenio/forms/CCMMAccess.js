// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

import { buildUID } from "react-searchkit";
import Overridable from "react-overridable";
import { i18next } from "@translations/ccmm_invenio";
import { AccessRightField } from "@js/invenio_rdm_records";
import _get from "lodash/get";

export const CCMMAccess = {
  key: "access",
  label: i18next.t("Access"),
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
      <>
        <Overridable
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
        </Overridable>
      </>
    );
  },
  includesPaths: ["access"],
  sectionCompletion: () => {
    return null;
  },
};
