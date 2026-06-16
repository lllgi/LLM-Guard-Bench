import { useState } from "react";
import { api } from "../api/endpoints";
import { useApi } from "../hooks/useApi";
import Header from "../components/layout/Header";
import EvaluationTable from "../components/evaluations/EvaluationTable";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import EmptyState from "../components/common/EmptyState";

export default function EvaluationHistory() {
  const { data, loading, error, refetch } = useApi(() => api.getEvaluations(), []);
  const [filter, setFilter] = useState("");

  if (loading) return <LoadingSpinner message="Loading evaluations..." />;
  if (error) return <ErrorAlert message={error} onRetry={refetch} />;

  const evaluations = data ?? [];
  const filtered = evaluations.filter((e) => {
    if (!filter) return true;
    const q = filter.toLowerCase();
    return (
      e.evaluation_id.toLowerCase().includes(q) ||
      e.target.toLowerCase().includes(q) ||
      e.provider.toLowerCase().includes(q) ||
      e.model.toLowerCase().includes(q)
    );
  });

  return (
    <>
      <Header title="Evaluation History" subtitle={`${evaluations.length} evaluations`} />

      {evaluations.length === 0 ? (
        <EmptyState
          title="No evaluations yet"
          message="Run your first evaluation to see history here."
          actionLabel="Run Evaluation"
          actionTo="/run"
        />
      ) : (
        <>
          <div className="mb-4">
            <input
              type="text"
              placeholder="Filter by ID, target, provider, model..."
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="w-full max-w-md border rounded-md px-3 py-2 text-sm"
            />
          </div>
          <div className="bg-white rounded-lg shadow-sm border p-5">
            <EvaluationTable evaluations={filtered} />
          </div>
        </>
      )}
    </>
  );
}
