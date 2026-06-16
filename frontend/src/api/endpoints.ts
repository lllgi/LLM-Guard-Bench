import apiClient from "./client";
import type {
  HealthResponse,
  ScenarioSummary,
  RunEvalRequest,
  EvalSummary,
  EvalDetail,
  CaseResult,
  ReportResponse,
} from "../types";

export const api = {
  getHealth: () => apiClient.get<HealthResponse>("/health").then((r) => r.data),

  getScenarios: () =>
    apiClient.get<ScenarioSummary[]>("/scenarios").then((r) => r.data),

  runEvaluation: (data: RunEvalRequest) =>
    apiClient.post<EvalDetail>("/evaluations/run", data).then((r) => r.data),

  getEvaluations: () =>
    apiClient.get<EvalSummary[]>("/evaluations").then((r) => r.data),

  getEvaluation: (id: string) =>
    apiClient.get<EvalDetail>(`/evaluations/${id}`).then((r) => r.data),

  getEvaluationCases: (id: string) =>
    apiClient.get<CaseResult[]>(`/evaluations/${id}/cases`).then((r) => r.data),

  getReport: (id: string) =>
    apiClient.get<ReportResponse>(`/reports/${id}`).then((r) => r.data),
};
