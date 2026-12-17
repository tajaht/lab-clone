export interface BackendHealthResponse {
  service: "labclone-api";
  status: "healthy";
  edu_afm_artifacts_available: boolean;
}