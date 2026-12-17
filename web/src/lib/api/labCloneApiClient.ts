import type {
  BackendHealthResponse,
} from "@/lib/api/contracts";

const labCloneApiBaseUrl =
  process.env
    .NEXT_PUBLIC_LABCLONE_API_BASE_URL ??
  "http://127.0.0.1:8000";

export async function fetchBackendHealth():
  Promise<BackendHealthResponse> {
  const backendHealthHttpResponse =
    await fetch(
      `${labCloneApiBaseUrl}/health`,
      {
        method: "GET",
        headers: {
          Accept: "application/json",
        },
        cache: "no-store",
      },
    );

  if (!backendHealthHttpResponse.ok) {
    throw new Error(
      "LabClone backend health request failed "
      + `with HTTP ${backendHealthHttpResponse.status}.`,
    );
  }

  const backendHealthResponseBody: unknown =
    await backendHealthHttpResponse.json();

  if (
    !isBackendHealthResponse(
      backendHealthResponseBody,
    )
  ) {
    throw new Error(
      "LabClone backend returned an invalid "
      + "health response.",
    );
  }

  return backendHealthResponseBody;
}

function isBackendHealthResponse(
  candidateResponse: unknown,
): candidateResponse is BackendHealthResponse {
  if (
    typeof candidateResponse !== "object"
    || candidateResponse === null
  ) {
    return false;
  }

  const candidateHealthResponse =
    candidateResponse as Record<
      string,
      unknown
    >;

  return (
    candidateHealthResponse.service
      === "labclone-api"
    && candidateHealthResponse.status
      === "healthy"
    && typeof candidateHealthResponse
      .edu_afm_artifacts_available
      === "boolean"
  );
}