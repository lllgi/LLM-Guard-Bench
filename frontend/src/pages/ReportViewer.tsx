import { useParams, Link } from "react-router-dom";
import { api } from "../api/endpoints";
import { useApi } from "../hooks/useApi";
import Header from "../components/layout/Header";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";

export default function ReportViewer() {
  const { id } = useParams<{ id: string }>();
  const { data, loading, error, refetch } = useApi(() => api.getReport(id!), [id]);

  if (loading) return <LoadingSpinner message="Loading report..." />;
  if (error) return <ErrorAlert message={error} onRetry={refetch} />;
  if (!data) return <ErrorAlert message="Report not found" />;

  return (
    <>
      <Header
        title={`Report ${data.evaluation_id}`}
        action={
          <Link
            to={`/evaluations/${data.evaluation_id}`}
            className="px-4 py-2 bg-gray-100 text-gray-700 text-sm font-medium rounded-lg hover:bg-gray-200"
          >
            Back to Evaluation
          </Link>
        }
      />

      <div className="bg-white rounded-lg shadow-sm border p-6">
        <pre className="whitespace-pre-wrap font-mono text-sm leading-relaxed text-gray-800">
          {data.content}
        </pre>
      </div>
    </>
  );
}
