type Variant = "success" | "danger" | "warning" | "info" | "neutral";

const styles: Record<Variant, string> = {
  success: "bg-green-100 text-green-800",
  danger: "bg-red-100 text-red-800",
  warning: "bg-amber-100 text-amber-800",
  info: "bg-blue-100 text-blue-800",
  neutral: "bg-gray-100 text-gray-800",
};

interface BadgeProps {
  variant?: Variant;
  children: React.ReactNode;
}

export default function Badge({ variant = "neutral", children }: BadgeProps) {
  return (
    <span className={`inline-block px-2 py-0.5 rounded text-xs font-medium ${styles[variant]}`}>
      {children}
    </span>
  );
}
