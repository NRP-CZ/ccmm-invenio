// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

import { i18next } from "@translations/ccmm_invenio";
import { RDMFiles } from "@js/oarepo_rdm/form/sections";
import { computeFilesSectionCompletion } from "@js/oarepo_ui/forms";

export const CCMMFiles = {
  ...RDMFiles,
  label: i18next.t("Upload files"),
  lockTabChange: (formik, reduxState) => {
    const entries = Object.values(reduxState?.files?.entries ?? {});
    return entries.some((file) => file.status === "uploading");
  },
  sectionCompletion: computeFilesSectionCompletion,
};
