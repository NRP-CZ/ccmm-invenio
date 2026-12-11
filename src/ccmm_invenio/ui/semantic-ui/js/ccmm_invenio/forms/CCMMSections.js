// SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
// SPDX-License-Identifier: MIT

import { CCMMCommunity } from "./CCMMCommunity";
import { CCMMDataManagementPlan } from "./CCMMDataManagementPlan";
import { CCMMAccess } from "./CCMMAccess";
import { RDMFiles } from "@js/oarepo_rdm/form/sections";
import { CCMMGeneralInformation } from "./CCMMGeneralInformation";
import { CCMMFunding } from "./CCMMFunding";
import { CCMMAlternativeIdentifiers } from "./CCMMAlternativeIdentifiers";
import { CCMMRelatedWorks } from "./CCMMRelatedWorks";
import { CCMMLocations } from "./CCMMLocations";

export const CCMMSections = [
  CCMMCommunity,
  CCMMDataManagementPlan,
  CCMMAccess,
  RDMFiles,
  CCMMGeneralInformation,
  CCMMFunding,
  CCMMAlternativeIdentifiers,
  CCMMRelatedWorks,
  CCMMLocations,
];
