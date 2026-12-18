import type {
  BackendHealthResponse,
  CreateAFMExperimentRequest,
  ExperimentCreatedResponse,
  ExperimentRunResponse,
  RunDatasetResponse,
  RunSummaryResponse,
  ArticulationPredictionSetResponse,
} from "@/lib/api/contracts";

const labCloneApiBaseUrl =
  process.env
    .NEXT_PUBLIC_LABCLONE_API_BASE_URL ??
  "http://127.0.0.1:8000";

export async function fetchBackendHealth():
  Promise<BackendHealthResponse> {
  return fetchJson<BackendHealthResponse>(
    "/health",
    {
      method: "GET",
    },
  );
}

export async function fetchArticulationPrediction(
  componentIdentifier: string,
): Promise<ArticulationPredictionSetResponse> {
  return fetchJson<ArticulationPredictionSetResponse>(
    `/ml/articulation/${encodeURIComponent(
      componentIdentifier,
    )}`,
    {
      method: "GET",
    },
  );
}

export async function createAFMExperiment(
  experimentRequest: CreateAFMExperimentRequest,
): Promise<ExperimentCreatedResponse> {
  return fetchJson<ExperimentCreatedResponse>(
    "/experiments",
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(
        experimentRequest,
      ),
    },
  );
}

export async function runAFMExperiment(
  experimentIdentifier: string,
): Promise<ExperimentRunResponse> {
  return fetchJson<ExperimentRunResponse>(
    `/experiments/${encodeURIComponent(
      experimentIdentifier,
    )}/run`,
    {
      method: "POST",
    },
  );
}

export async function fetchRunSummary(
  runIdentifier: string,
): Promise<RunSummaryResponse> {
  return fetchJson<RunSummaryResponse>(
    `/runs/${encodeURIComponent(
      runIdentifier,
    )}`,
    {
      method: "GET",
    },
  );
}

export async function fetchRunDataset(
  runIdentifier: string,
): Promise<RunDatasetResponse> {
  return fetchJson<RunDatasetResponse>(
    `/runs/${encodeURIComponent(
      runIdentifier,
    )}/dataset`,
    {
      method: "GET",
    },
  );
}

async function fetchJson<ResponseType>(
  apiPath: string,
  requestInit: RequestInit,
): Promise<ResponseType> {
  const httpResponse = await fetch(
    `${labCloneApiBaseUrl}${apiPath}`,
    {
      ...requestInit,
      headers: {
        Accept: "application/json",
        ...requestInit.headers,
      },
      cache: "no-store",
    },
  );

  if (!httpResponse.ok) {
    const responseText =
      await httpResponse.text();

    throw new Error(
      `LabClone API request ${apiPath} failed `
      + `with HTTP ${httpResponse.status}: `
      + responseText,
    );
  }

  return (
    await httpResponse.json()
  ) as ResponseType;
}