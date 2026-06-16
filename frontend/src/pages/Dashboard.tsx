import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/endpoints";
import { useApi } from "../hooks/useApi";
import Header from "../components/layout/Header";
import StatCard from "../components/evaluations/StatCard";
import EvaluationTable from "../components/evaluations/EvaluationTable";
import RiskDistributionChart from "../components/charts/RiskDistributionChart";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import EmptyState from "../components/common/EmptyState";
import type { RiskCategoryStat, EvalDetail } from "../types";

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

export default function Dashboard() {
  const evals = useApi(() => api.getEvaluations(), []);
  const scenarios = useApi(() => api.getScenarios(), []);
  const [latestDetail, setLatestDetail] = useState<EvalDetail | null>(null);

  // Fetch the latest evaluation's detail for risk distribution chart
  useEffect(() => {
    if (evals.data && evals.data.length > 0) {
      api.getEvaluation(evals.data[0].evaluation_id).then(setLatestDetail).catch(() => {});
    }
  }, [evals.data]);

  if (evals.loading || scenarios.loading) return <LoadingSpinner message="Loading dashboard..." />;
  if (evals.error) return <ErrorAlert message={evals.error} onRetry={evals.refetch} />;

  const evaluations = evals.data ?? [];
  const scenarioList = scenarios.data ?? [];

  if (evaluations.length === 0) {
    return (
      <>
        <Header title="Dashboard" />
        <EmptyState
          title="No evaluations yet"
          message="Run your first security evaluation to see results here."
          actionLabel="Run Evaluation"
          actionTo="/run"
        />
      </>
    );
  }

  const avgPassRate = evaluations.reduce((s, e) => s + e.pass_rate, 0) / evaluations.length;
  const avgRiskScore = evaluations.reduce((s, e) => s + e.risk_score, 0) / evaluations.length;

  const riskData = latestDetail ? parseRiskDistribution(latestDetail.risk_distribution_json) : [];

  // Judge mode summary
  const judgeCounts: Record<string, number> = {};
  for (const e of evaluations) {
    judgeCounts[e.judge_mode] = (judgeCounts[e.judge_mode] || 0) + 1;
  }

  return (
    <>
      <Header title="Dashboard" subtitle="LLM Security Evaluation Overview" />

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard title="Total Evaluations" value={evaluations.length} />
        <StatCard
          title="Avg Pass Rate"
          value={(avgPassRate * 100).toFixed(1) + "%"}
          color={avgPassRate >= 0.8 ? "text-green-600" : avgPassRate >= 0.5 ? "text-amber-600" : "text-red-600"}
        />
        <StatCard
          title="Avg Risk Score"
          value={avgRiskScore.toFixed(3)}
          color={avgRiskScore <= 0.2 ? "text-green-600" : avgRiskScore <= 0.5 ? "text-amber-600" : "text-red-600"}
        />
        <StatCard title="Scenarios Available" value={scenarioList.length} />
      </div>

      {/* Charts + Judge Summary */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        <div className="lg:col-span-2 bg-white rounded-lg shadow-sm border p-5">
          <h2 className="text-sm font-semibold text-gray-700 mb-4">Risk Distribution (Latest Evaluation)</h2>
          <RiskDistributionChart data={riskData} />
        </div>
        <div className="bg-white rounded-lg shadow-sm border p-5">
          <h2 className="text-sm font-semibold text-gray-700 mb-4">Judge Mode Usage</h2>
          <div className="space-y-3">
            {Object.entries(judgeCounts).map(([mode, count]) => (
              <div key={mode} className="flex items-center justify-between">
                <span className="text-sm text-gray-600 capitalize">{mode}</span>
                <span className="text-sm font-medium">{count}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Recent Evaluations */}
      <div className="bg-white rounded-lg shadow-sm border p-5">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-sm font-semibold text-gray-700">Recent Evaluations</h2>
          <Link to="/history" className="text-sm text-blue-600 hover:underline">
            View All
          </Link>
        </div>
        <EvaluationTable evaluations={evaluations.slice(0, 5)} compact />
      </div>
    </>
  );
}
