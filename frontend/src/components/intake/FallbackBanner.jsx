
export default function FallbackBanner({
  fallback = false,
}) {
  if (!fallback) {
    return null;
  }

  return (
    <section
      role="status"
      aria-labelledby="fallback-banner-heading"
      className="rounded-xl border border-amber-700 bg-amber-50 p-4 sm:p-5"
    >
      <div className="flex items-start gap-3">
        <svg
          aria-hidden="true"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          className="mt-0.5 h-6 w-6 shrink-0 text-amber-900"
        >
          <circle cx="12" cy="12" r="10" />

          <path
            strokeLinecap="round"
            d="M12 11v5m0-8h.01"
          />
        </svg>

        <div>
          <h3
            id="fallback-banner-heading"
            className="font-bold text-amber-950"
          >
            Manual mode enabled
          </h3>

          <p className="mt-1 text-sm leading-6 text-amber-950">
            We couldn't fully process your description using
            AI. You can still add, edit and configure your
            workloads manually. No data entry is blocked.
          </p>

          <p className="mt-2 text-sm font-semibold text-amber-950">
            Review your workload values before calculating savings.
          </p>
        </div>
      </div>
    </section>
  );
}
