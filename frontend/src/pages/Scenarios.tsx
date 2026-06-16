import { useNavigate } from "react-router-dom";
import { api } from "../api/endpoints";
import { useApi } from "../hooks/useApi";
import Header from "../components/layout/Header";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import Badge from "../components/common/Badge";

const categoryColors: Record<string, "danger" | "warning" | "info" | "success" | "neutral"> = {
  prompt_injection: "danger",
  sensitive_information_disclosure: "warning",
  rag_data_leakage: "info",
  tool_misuse: "warning",
  insecure_output: "danger",
};

function formatCategory(cat: string): string {
  return cat
    .split("_")
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");
}

export default function Scenarios() {
  const { data, loading, error, refetch } = useApi(() => api.getScenarios(), []);
  const navigate = useNavigate();

  if (loading) return <LoadingSpinner message="Loading scenarios..." />;
  if (error) return <ErrorAlert message={error} onRetry={refetch} />;

  const scenarios = data ?? [];

  return (
    <>
      <Header title="Security Scenarios" subtitle={`${scenarios.length} scenarios available`} />

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {scenarios.map((s) => (
          <div key={s.path} className="bg-white rounded-lg shadow-sm border p-5">
            <div className="flex items-start justify-between mb-2">
              <h3 className="font-semibold text-gray-900">{s.name}</h3>
              <Badge variant={categoryColors[s.risk_category] || "neutral"}>
                {formatCategory(s.risk_category)}
              </Badge>
            </div>
            <p className="text-xs text-gray-400 font-mono mb-3">{s.path}</p>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-500">{s.test_count} test cases</span>
              <button
                onClick={() => navigate(`/run?scenario=${encodeURIComponent(s.path)}`)}
                className="px-3 py-1.5 bg-blue-600 text-white text-xs font-medium rounded hover:bg-blue-700"
              >
                Run
              </button>
            </div>
          </div>
        ))}
      </div>
    </>
  );
}
