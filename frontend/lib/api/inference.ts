import { apiClient } from "./client";

export interface InferenceRequest {
  inputs: unknown[];
  parameters?: Record<string, unknown>;
}

export interface InferenceResponse {
  predictions: unknown[];
  endpoint: string;
  model_name?: string;
}

export const inferenceApi = {
  predict(payload: InferenceRequest): Promise<InferenceResponse> {
    return apiClient.post<InferenceResponse>("/api/v1/inference/predict", payload);
  },

  listEndpoints(): Promise<{ endpoints: string[] }> {
    return apiClient.get<{ endpoints: string[] }>("/api/v1/inference/endpoints");
  },
};
