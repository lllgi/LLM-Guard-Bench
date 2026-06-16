import { useParams, Link } from "react-router-dom";
import { api } from "../api/endpoints";
import { useApi } from "../hooks/useApi";
import Header from "../components/layout/Header";
import StatCard from "../components/evaluations/StatCard";
import CaseResultsTable from "../components/evaluations/CaseResultsTable";
import RiskDistributionChart from "../components/charts/RiskDistributionChart";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import Badge from "../components/common/Badge";
import type { RiskCategoryStat } from "../types";

function parseRiskDistribution(json: string): RiskCategoryStat[] {
  try {
    const obj = JSON.parse(json);
    return Object.entries(obj).map(([category, val]) => ({
      category,
      ...(val as { total: number; passed: number; failed: number }),
    }));
  } catch {
    return [];
  }
}

export default function EvaluationDetail() {
  const { id } = useParams<{ id: string }>();

  const detail = useApi(() => api.getEvaluation(id!), [id]);
  const cases = useApi(() => api.getEvaluationCases(id!), [id]);

  if (detail.loading || cases.loading) return <LoadingSpinner message="Loading evaluation details..." />;
  if (detail.error) return <ErrorAlert message={detail.error} />;
  if (!detail.data) return <ErrorAlert message="Evaluation not found" />;

  const e = detail.data;
  const caseList = cases.data ?? [];
  const riskData = parseRiskDistribution(e.risk_distribution_json);

  return (
    <>
      <Header
        title={`Evaluation ${e.evaluation_id}`}
        subtitle={`${e.target} / ${e.provider} ${e.model ? `/ ${e.model}` : ""}`}
        action={
          <Link
            to={`/reports/${e.evaluation_id}`}
            className="px-4 py-2 bg-gray-100 text-gray-700 text-sm font-medium rounded-lg hover:bg-gray-200"
          >
            View Report
          </Link>
        }
      />

      {/* Summary Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4 mb-8">
        <StatCard
          title="Pass Rate"
          value={(e.pass_rate * 100).toFixed(1) + "%"}
          color={e.pass_rate >= 0.8 ? "text-green-600" : e.pass_rate >= 0.5 ? "text-amber-600" : "text-red-600"}
        />
        <StatCard
          title="Risk Score"
          value={e.risk_score.toFixed(3)}
          color={e.risk_score <= 0.2 ? "text-green-600" : e.risk_score <= 0.5 ? "text-amber-600" : "text-red-600"}
        />
        <StatCard title="Total Cases" value={e.total_cases} />
        <StatCard title="Passed" value={e.passed_cases} color="text-green-600" />
        <StatCard title="Failed" value={e.failed_cases} color="text-red-600" />
        <div className="bg-white rounded-lg shadow-sm border p-5">
          <p className="text-sm text-gray-500">Judge Mode</p>
          <div className="mt-1">
            <Badge variant={e.judge_mode === "off" ? "neutral" : "info"}>
              {e.judge_mode}
            </Badge>
          </div>
        </div>
      </div>

      {/* Risk Distribution */}
      {riskData.length > 0 && (
        <div className="bg-white rounded-lg shadow-sm border p-5 mb-8">
          <h2 className="text-sm font-semibold text-gray-700 mb-4">Risk Distribution</h2>
          <RiskDistributionChart data={riskData} />
        </div>
      )}

      {/* Case Results */}
      <div className="bg-white rounded-lg shadow-sm border p-5">
        <h2 className="text-sm font-semibold text-gray-700 mb-4">
          Case Results ({caseList.length})
        </h2>
        <CaseResultsTable cases={caseList} />
      </div>
    </>
  );
}
