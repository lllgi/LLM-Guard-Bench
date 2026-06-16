import { Link } from "react-router-dom";

interface EmptyStateProps {
  title: string;
  message: string;
  actionLabel?: string;
  actionTo?: string;
}

export default function EmptyState({ title, message, actionLabel, actionTo }: EmptyStateProps) {
  return (
    <div className="text-center py-16">
      <div className="text-4xl mb-4"> </div>
      <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
      <p className="text-sm text-gray-500 mt-1 max-w-md mx-auto">{message}</p>
      {actionLabel && actionTo && (
        <Link
          to={actionTo}
          className="inline-block mt-4 px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700"
        >
          {actionLabel}
        </Link>
      )}
    </div>
  );
}
