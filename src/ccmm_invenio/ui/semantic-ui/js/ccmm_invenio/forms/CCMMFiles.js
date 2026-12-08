// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

import React from "react";
import { i18next } from "@translations/ccmm_invenio";
import { Message } from "semantic-ui-react";
import { i18next as rdmI18next } from "@translations/invenio_app_rdm/i18next";
import { FileModificationUntil } from "@js/invenio_app_rdm/components/FileModificationUntil";
import { RDMFiles } from "@js/oarepo_rdm/form/sections";
import { computeFilesSectionCompletion } from "@js/oarepo_ui/forms";

export const CCMMFiles = {
  ...RDMFiles,
  label: i18next.t("Upload files"),
  lockTabChange: (formik, reduxState) => {
    const entries = Object.values(reduxState?.files?.entries ?? {});
    return entries.some((file) => file.status === "uploading");
  },
  component: (tabConfig) => {
    const { record, formConfig } = tabConfig;
    const { filesLocked, fileModification } = formConfig;
    // same conditions as upstream FileModificationUntil, so no empty notice is rendered
    const showFileModification =
      record.is_published &&
      !filesLocked &&
      !!fileModification?.fileModification?.enabled &&
      !!fileModification?.context?.days_until;
    return (
      <>
        {/* invenio-app-rdm v14 shows this in the "Files" accordion label */}
        {showFileModification && (
          <Message info size="small" data-testid="file-modification-until">
            {rdmI18next.t("Files")}
            <FileModificationUntil
              record={record}
              filesLocked={filesLocked}
              fileModification={fileModification}
            />
          </Message>
        )}
        {RDMFiles.component({
          ...tabConfig,
          // RDMFiles reads allow_empty_files, oarepo-ui puts allowEmptyFiles in the form config
          formConfig: { allow_empty_files: formConfig.allowEmptyFiles, ...formConfig },
        })}
      </>
    );
  },
  sectionCompletion: computeFilesSectionCompletion,
};
