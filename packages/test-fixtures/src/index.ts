export const syntheticOrganization = {
  id: "00000000-0000-4000-8000-000000000001",
  name: "Example Clinic",
} as const;
export const syntheticPatient = {
  id: "00000000-0000-4000-8000-000000000002",
  status: "active",
} as const;
export const syntheticFHIRPatient = {
  resourceType: "Patient",
  id: syntheticPatient.id,
  meta: { versionId: "synthetic-fhir-r4-v1" },
  managingOrganization: { reference: `Organization/${syntheticOrganization.id}` },
} as const;
