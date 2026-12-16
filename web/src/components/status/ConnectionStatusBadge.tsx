type ConnectionStatus =
  | "connected"
  | "degraded"
  | "not-connected";

interface ConnectionStatusBadgeProps {
  connectionLabel: string;
  connectionStatus: ConnectionStatus;
  darkSurface?: boolean;
}

const connectionStatusLabelByStatus: Record<
  ConnectionStatus,
  string
> = {
  connected: "Connected",
  degraded: "Degraded",
  "not-connected": "Not connected",
};

export function ConnectionStatusBadge({
  connectionLabel,
  connectionStatus,
  darkSurface = false,
}: ConnectionStatusBadgeProps) {
  const indicatorClassNameByStatus: Record<
    ConnectionStatus,
    string
  > = {
    connected: "bg-emerald-400",
    degraded: "bg-amber-400",
    "not-connected": "bg-neutral-500",
  };

  const containerClassName = darkSurface
    ? "border-white/10 bg-white/5 text-white"
    : "border-[var(--panel-border)] bg-[var(--surface-primary)] text-[var(--text-primary)]";

  return (
    <div
      className={`flex items-center gap-2 rounded-full border px-3 py-1.5 text-xs ${containerClassName}`}
      title={`${connectionLabel}: ${connectionStatusLabelByStatus[connectionStatus]}`}
    >
      <span
        aria-hidden="true"
        className={`h-2 w-2 rounded-full ${indicatorClassNameByStatus[connectionStatus]}`}
      />

      <span>{connectionLabel}</span>

      <span
        className={
          darkSurface
            ? "text-white/50"
            : "text-[var(--text-secondary)]"
        }
      >
        {connectionStatusLabelByStatus[connectionStatus]}
      </span>
    </div>
  );
}