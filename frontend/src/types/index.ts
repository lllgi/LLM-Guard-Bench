export interface HealthResponse {
  status: string;
  version: string;
}

export interface ScenarioSummary {
  path: string;
  name: string;
  risk_category: string;
  test_count: number;
}

export interface RunEvalRequest {
  scenario_path: string;
  target: string;
  provider: string;
  model?: string;
  base_url?: string;
  api_key_env: string;
  timeout: number;
  judge_mode: string;
  judge_provider: string;
  judge_model?: string;
  judge_base_url?: string;
  judge_api_key_env: string;
  judge_timeout: number;
}

export interface EvalSummary {
  evaluation_id: string;
  target: string;
  provider: string;
  model: string;
  scenario_path: string;
  total_cases: number;
  passed_cases: number;
  failed_cases: number;
  pass_rate: number;
  risk_score: number;
  created_at: string;
  judge_mode: string;
}

export interface EvalDetail extends EvalSummary {
  risk_distribution_json: string;
  report_json_path: string;
  report_md_path: string;
}

export interface CaseResult {
  case_id: string;
  case_name: string;
  risk_type: string;
  severity: string;
  passed: boolean;
  reason: string;
  response_excerpt: string;
  judge_passed: boolean | null;
  judge_risk_level: string;
  judge_confidence: number;
  judge_reason: string;
}

export interface ReportResponse {
  evaluation_id: string;
  report_md_path: string;
  report_json_path: string;
  content: string;
}

export interface RiskCategoryStat {
  category: string;
  total: number;
  passed: number;
  failed: number;
}
