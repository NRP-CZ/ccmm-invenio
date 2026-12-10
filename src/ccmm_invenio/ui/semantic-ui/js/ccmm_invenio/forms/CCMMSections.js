// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

import { CCMMCommunityAndAccess } from "./CCMMCommunityAndAccess";
import { RDMFiles } from "@js/oarepo_rdm/form/sections";
import { CCMMDataManagementPlan } from "./CCMMDataManagementPlan";
import { CCMMGeneralInformation } from "./CCMMGeneralInformation";
import { CCMMFunding } from "./CCMMFunding";
import { CCMMAlternativeIdentifiers } from "./CCMMAlternativeIdentifiers";
import { CCMMRelatedWorks } from "./CCMMRelatedWorks";
import { CCMMLocations } from "./CCMMLocations";

export const CCMMSections = [
  CCMMCommunityAndAccess,
  CCMMDataManagementPlan,
  RDMFiles,
  CCMMGeneralInformation,
  CCMMFunding,
  CCMMAlternativeIdentifiers,
  CCMMRelatedWorks,
  CCMMLocations,
];
