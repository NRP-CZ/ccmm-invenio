// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

import Overridable from "react-overridable";
import { buildUID } from "react-searchkit";
import { i18next } from "@translations/ccmm_invenio";
import _get from "lodash/get";

export const CCMMDataManagementPlan = {
  key: "data-management-plan",
  label: i18next.t("Data management plan"),
  hidden: ({ formikValues, reduxState, record, initialRecord }) => {
    const community = _get(reduxState, "deposit.editorState.selectedCommunity");
    if (
      community &&
      community.metadata &&
      community.metadata.title &&
      community.metadata.title === "Test 2" // TODO: check for real data management plan
    ) {
      return false;
    }

    return true;
  },

  component: (tabConfig) => {
    const { formConfig } = tabConfig;
    const { overridableIdPrefix } = formConfig;

    return (
      <Overridable
        id={buildUID(overridableIdPrefix, "data-management-plan")}
        {...tabConfig}
      >
        {/* TODO: make a component using new oarepo data management plan component */}
        <h2>{i18next.t("Data management plan")}</h2>
      </Overridable>
    );
  },

  includesPaths: ["metadata.locations"],
};
