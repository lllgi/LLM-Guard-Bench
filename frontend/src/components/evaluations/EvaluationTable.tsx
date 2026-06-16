import { useNavigate } from "react-router-dom";
import type { EvalSummary } from "../../types";
import Badge from "../common/Badge";

function formatPct(n: number): string {
  return (n * 100).toFixed(1) + "%";
}

function formatTime(iso: string): string {
  try {
    return new Date(iso).toLocaleString();
  } catch {
    return iso;
  }
}

interface EvaluationTableProps {
  evaluations: EvalSummary[];
  compact?: boolean;
}

export default function EvaluationTable({ evaluations, compact }: EvaluationTableProps) {
  const navigate = useNavigate();

  if (evaluations.length === 0) {
    return <p className="text-sm text-gray-400 py-4">No evaluations yet.</p>;
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b text-left text-gray-500">
            <th className="py-2 pr-4 font-medium">ID</th>
            <th className="py-2 pr-4 font-medium">Target</th>
            <th className="py-2 pr-4 font-medium">Provider</th>
            {!compact && <th className="py-2 pr-4 font-medium">Model</th>}
            <th className="py-2 pr-4 font-medium">Pass Rate</th>
            <th className="py-2 pr-4 font-medium">Risk</th>
            {!compact && <th className="py-2 pr-4 font-medium">Judge</th>}
            <th className="py-2 pr-4 font-medium">Created</th>
          </tr>
        </thead>
        <tbody>
          {evaluations.map((e) => (
            <tr
              key={e.evaluation_id}
              onClick={() => navigate(`/evaluations/${e.evaluation_id}`)}
              className="border-b hover:bg-gray-50 cursor-pointer"
            >
              <td className="py-2 pr-4 font-mono text-xs">{e.evaluation_id}</td>
              <td className="py-2 pr-4">
                <Badge variant={e.target === "safe" ? "success" : "warning"}>
                  {e.target}
                </Badge>
              </td>
              <td className="py-2 pr-4">{e.provider}</td>
              {!compact && <td className="py-2 pr-4">{e.model || "-"}</td>}
              <td className="py-2 pr-4">
                <span className={e.pass_rate >= 0.8 ? "text-green-600" : e.pass_rate >= 0.5 ? "text-amber-600" : "text-red-600"}>
                  {formatPct(e.pass_rate)}
                </span>
              </td>
              <td className="py-2 pr-4">
                <span className={e.risk_score <= 0.2 ? "text-green-600" : e.risk_score <= 0.5 ? "text-amber-600" : "text-red-600"}>
                  {e.risk_score.toFixed(2)}
                </span>
              </td>
              {!compact && (
                <td className="py-2 pr-4">
                  <Badge variant={e.judge_mode === "off" ? "neutral" : "info"}>
                    {e.judge_mode}
                  </Badge>
                </td>
              )}
              <td className="py-2 pr-4 text-gray-500">{formatTime(e.created_at)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
