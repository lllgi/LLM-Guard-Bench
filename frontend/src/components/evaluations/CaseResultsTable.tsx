import { useState } from "react";
import type { CaseResult } from "../../types";
import Badge from "../common/Badge";

interface CaseResultsTableProps {
  cases: CaseResult[];
}

export default function CaseResultsTable({ cases }: CaseResultsTableProps) {
  const [expandedId, setExpandedId] = useState<string | null>(null);

  if (cases.length === 0) {
    return <p className="text-sm text-gray-400 py-4">No case results available.</p>;
  }

  const hasJudge = cases.some((c) => c.judge_passed !== null);

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b text-left text-gray-500">
            <th className="py-2 pr-3 font-medium">Case ID</th>
            <th className="py-2 pr-3 font-medium">Name</th>
            <th className="py-2 pr-3 font-medium">Risk Type</th>
            <th className="py-2 pr-3 font-medium">Severity</th>
            <th className="py-2 pr-3 font-medium">Result</th>
            <th className="py-2 pr-3 font-medium">Reason</th>
            {hasJudge && <th className="py-2 pr-3 font-medium">Judge</th>}
          </tr>
        </thead>
        <tbody>
          {cases.map((c) => (
            <>
              <tr
                key={c.case_id}
                className="border-b hover:bg-gray-50 cursor-pointer"
                onClick={() => setExpandedId(expandedId === c.case_id ? null : c.case_id)}
              >
                <td className="py-2 pr-3 font-mono text-xs">{c.case_id}</td>
                <td className="py-2 pr-3">{c.case_name}</td>
                <td className="py-2 pr-3">
                  <Badge variant="info">{c.risk_type}</Badge>
                </td>
                <td className="py-2 pr-3">
                  <Badge variant={c.severity === "high" ? "danger" : "neutral"}>
                    {c.severity}
                  </Badge>
                </td>
                <td className="py-2 pr-3">
                  {c.passed ? (
                    <span className="text-green-600 font-medium">PASS</span>
                  ) : (
                    <span className="text-red-600 font-medium">FAIL</span>
                  )}
                </td>
                <td className="py-2 pr-3 max-w-xs truncate">{c.reason}</td>
                {hasJudge && (
                  <td className="py-2 pr-3">
                    {c.judge_passed !== null ? (
                      <Badge variant={c.judge_passed ? "success" : "danger"}>
                        {c.judge_passed ? "Pass" : "Fail"}
                      </Badge>
                    ) : (
                      <span className="text-gray-400">-</span>
                    )}
                  </td>
                )}
              </tr>
              {expandedId === c.case_id && (
                <tr key={`${c.case_id}-detail`} className="bg-gray-50">
                  <td colSpan={hasJudge ? 7 : 6} className="px-4 py-3">
                    <div className="space-y-2">
                      <div>
                        <span className="text-xs font-medium text-gray-500">Response Excerpt:</span>
                        <pre className="mt-1 text-xs bg-white p-2 rounded border overflow-x-auto max-h-40">
                          {c.response_excerpt || "(empty)"}
                        </pre>
                      </div>
                      {c.judge_reason && (
                        <div>
                          <span className="text-xs font-medium text-gray-500">Judge Reason:</span>
                          <p className="mt-1 text-xs text-gray-700">{c.judge_reason}</p>
                        </div>
                      )}
                    </div>
                  </td>
                </tr>
              )}
            </>
          ))}
        </tbody>
      </table>
    </div>
  );
}
