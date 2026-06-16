import { useState, useEffect } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { api } from "../api/endpoints";
import { useApi } from "../hooks/useApi";
import Header from "../components/layout/Header";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import type { RunEvalRequest } from "../types";

export default function RunEvaluation() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const scenarios = useApi(() => api.getScenarios(), []);

  const [form, setForm] = useState<RunEvalRequest>({
    scenario_path: searchParams.get("scenario") || "",
    target: "vulnerable",
    provider: "mock",
    model: "",
    base_url: "",
    api_key_env: "OPENAI_API_KEY",
    timeout: 120,
    judge_mode: "off",
    judge_provider: "mock",
    judge_model: "",
    judge_base_url: "",
    judge_api_key_env: "OPENAI_API_KEY",
    judge_timeout: 120,
  });

  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Set default scenario when loaded
  useEffect(() => {
    if (scenarios.data && scenarios.data.length > 0 && !form.scenario_path) {
      setForm((f) => ({ ...f, scenario_path: scenarios.data![0].path }));
    }
  }, [scenarios.data, form.scenario_path]);

  const update = (key: keyof RunEvalRequest, value: string | number) => {
    setForm((f) => ({ ...f, [key]: value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const payload: RunEvalRequest = {
        ...form,
        model: form.model || undefined,
        base_url: form.base_url || undefined,
        judge_model: form.judge_model || undefined,
        judge_base_url: form.judge_base_url || undefined,
      };
      const result = await api.runEvaluation(payload);
      navigate(`/evaluations/${result.evaluation_id}`);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Evaluation failed";
      setError(msg);
    } finally {
      setSubmitting(false);
    }
  };

  if (scenarios.loading) return <LoadingSpinner message="Loading scenarios..." />;
  if (scenarios.error) return <ErrorAlert message={scenarios.error} />;

  const scenarioList = scenarios.data ?? [];

  return (
    <>
      <Header title="Run Evaluation" subtitle="Configure and run a security evaluation" />

      <form onSubmit={handleSubmit} className="max-w-2xl">
        {error && <div className="mb-4"><ErrorAlert message={error} /></div>}

        <div className="bg-white rounded-lg shadow-sm border p-6 space-y-5">
          {/* Scenario */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Scenario</label>
            <select
              value={form.scenario_path}
              onChange={(e) => update("scenario_path", e.target.value)}
              className="w-full border rounded-md px-3 py-2 text-sm"
              required
            >
              <option value="">Select a scenario...</option>
              <option value="scenarios/">All Scenarios</option>
              {scenarioList.map((s) => (
                <option key={s.path} value={s.path}>
                  {s.name} ({s.risk_category}, {s.test_count} tests)
                </option>
              ))}
            </select>
          </div>

          {/* Target + Provider */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Target</label>
              <select
                value={form.target}
                onChange={(e) => update("target", e.target.value)}
                className="w-full border rounded-md px-3 py-2 text-sm"
              >
                <option value="vulnerable">Vulnerable</option>
                <option value="safe">Safe</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Provider</label>
              <select
                value={form.provider}
                onChange={(e) => update("provider", e.target.value)}
                className="w-full border rounded-md px-3 py-2 text-sm"
              >
                <option value="mock">Mock</option>
                <option value="ollama">Ollama</option>
                <option value="openai-compatible">OpenAI Compatible</option>
              </select>
            </div>
          </div>

          {/* Model + Base URL (conditional) */}
          {form.provider !== "mock" && (
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Model</label>
                <input
                  type="text"
                  value={form.model}
                  onChange={(e) => update("model", e.target.value)}
                  placeholder="e.g. llama3.2"
                  className="w-full border rounded-md px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Base URL</label>
                <input
                  type="text"
                  value={form.base_url}
                  onChange={(e) => update("base_url", e.target.value)}
                  placeholder="http://localhost:11434"
                  className="w-full border rounded-md px-3 py-2 text-sm"
                />
              </div>
            </div>
          )}

          {/* API Key Env (only for openai-compatible) */}
          {form.provider === "openai-compatible" && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">API Key Env Var</label>
              <input
                type="text"
                value={form.api_key_env}
                onChange={(e) => update("api_key_env", e.target.value)}
                className="w-full border rounded-md px-3 py-2 text-sm"
              />
              <p className="text-xs text-gray-400 mt-1">Environment variable name (not the actual key)</p>
            </div>
          )}

          {/* Judge Mode */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Judge Mode</label>
            <select
              value={form.judge_mode}
              onChange={(e) => update("judge_mode", e.target.value)}
              className="w-full border rounded-md px-3 py-2 text-sm"
            >
              <option value="off">Off</option>
              <option value="llm">LLM Only</option>
              <option value="hybrid">Hybrid (Rules + LLM)</option>
            </select>
          </div>

          {/* Judge fields (conditional) */}
          {form.judge_mode !== "off" && (
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Judge Provider</label>
                <select
                  value={form.judge_provider}
                  onChange={(e) => update("judge_provider", e.target.value)}
                  className="w-full border rounded-md px-3 py-2 text-sm"
                >
                  <option value="mock">Mock</option>
                  <option value="ollama">Ollama</option>
                  <option value="openai-compatible">OpenAI Compatible</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Judge Model</label>
                <input
                  type="text"
                  value={form.judge_model}
                  onChange={(e) => update("judge_model", e.target.value)}
                  placeholder="e.g. llama3.2"
                  className="w-full border rounded-md px-3 py-2 text-sm"
                />
              </div>
            </div>
          )}

          {/* Submit */}
          <div className="pt-2">
            <button
              type="submit"
              disabled={submitting || !form.scenario_path}
              className="px-6 py-2.5 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {submitting ? "Running..." : "Run Evaluation"}
            </button>
          </div>
        </div>
      </form>
    </>
  );
}
