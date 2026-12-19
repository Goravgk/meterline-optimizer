import { useId } from "react";

const currencyFormatter = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

export default function WorkloadBreakdownCards({ breakdowns = [] }) {
  const headingId = useId();
  const safeBreakdowns = Array.isArray(breakdowns) ? breakdowns : [];

  if (safeBreakdowns.length === 0) {
    return null;
  }

  return (
    <section aria-labelledby={headingId} className="space-y-4">
      <div>
        <h2
          id={headingId}
          className="text-xl font-bold text-gray-950"
        >
          Per-Workload Breakdown
        </h2>
        <p className="mt-1 text-sm text-gray-700">
          Recommended changes and monthly savings for each workload.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {safeBreakdowns.map((item) => (
          <article
            key={item.id}
            className="flex flex-col justify-between rounded-xl border border-gray-300 bg-white p-5 shadow-sm"
          >
            <div>
              <div className="flex flex-wrap items-start justify-between gap-2">
                <h3 className="text-lg font-bold text-gray-950">
                  {item.name}
                </h3>

                <span className="rounded-full border border-emerald-800 bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-950">
                  Save {currencyFormatter.format(item.monthly_savings)}/mo
                </span>
              </div>

              <div className="mt-3 flex flex-wrap items-center gap-2 text-sm">
                <span className="rounded-md border border-gray-300 bg-gray-100 px-2.5 py-1 font-medium text-gray-900">
                  {item.current_provider
                    ? `${item.current_provider} / `
                    : ""}
                  {item.current_model || "Current"}
                </span>

                <span
                  aria-hidden="true"
                  className="font-bold text-gray-700"
                >
                  →
                </span>

                <span className="rounded-md border border-blue-800 bg-blue-50 px-2.5 py-1 font-semibold text-blue-950">
                  {item.recommended_provider
                    ? `${item.recommended_provider} / `
                    : ""}
                  {item.recommended_model || "Recommended"}
                </span>
              </div>

              <p className="mt-3 text-sm leading-6 text-gray-800">
                {item.explanation}
              </p>
            </div>

            <dl className="mt-4 grid grid-cols-2 gap-3 border-t border-gray-200 pt-3 text-sm">
              <div>
                <dt className="text-xs font-medium text-gray-700">
                  Current Spend
                </dt>
                <dd className="mt-0.5 font-bold text-gray-950">
                  {currencyFormatter.format(item.current_monthly_spend)}/mo
                </dd>
              </div>

              <div>
                <dt className="text-xs font-medium text-gray-700">
                  Optimised Spend
                </dt>
                <dd className="mt-0.5 font-bold text-emerald-900">
                  {currencyFormatter.format(item.optimised_monthly_spend)}/mo
                </dd>
              </div>
            </dl>
          </article>
        ))}
      </div>
    </section>
  );
}
