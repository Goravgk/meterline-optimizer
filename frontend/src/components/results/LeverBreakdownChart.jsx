import { useId } from "react";

const currencyFormatter = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

const LEVER_PALETTE = [
  {
    fill: "bg-blue-700",
    dot: "bg-blue-700",
    border: "border-blue-800",
  },
  {
    fill: "bg-emerald-700",
    dot: "bg-emerald-700",
    border: "border-emerald-800",
  },
  {
    fill: "bg-indigo-700",
    dot: "bg-indigo-700",
    border: "border-indigo-800",
  },
  {
    fill: "bg-amber-700",
    dot: "bg-amber-700",
    border: "border-amber-800",
  },
];

export default function LeverBreakdownChart({
  levers = [],
  monthlySavings = 0,
}) {
  const headingId = useId();
  const safeLevers = Array.isArray(levers) ? levers : [];
  const activeLevers = safeLevers.filter(
    (lever) => lever.monthly_savings > 0
  );

  return (
    <section
      aria-labelledby={headingId}
      className="rounded-xl border border-gray-300 bg-white p-5 shadow-sm sm:p-6"
    >
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <div>
          <h2
            id={headingId}
            className="text-xl font-bold text-gray-950"
          >
            Monthly Savings by Optimisation Lever
          </h2>
          <p className="mt-1 text-sm text-gray-700">
            How each optimisation strategy contributes to your{" "}
            <span className="font-semibold text-gray-950">
              {currencyFormatter.format(monthlySavings)}/mo
            </span>{" "}
            total reduction.
          </p>
        </div>
      </div>

      {activeLevers.length === 0 ? (
        <p className="mt-4 rounded-lg border border-gray-300 bg-slate-50 p-4 text-sm font-medium text-gray-800">
          Your workloads are already configured close to the lowest available cost for your quality requirements.
        </p>
      ) : (
        <div className="mt-5 space-y-5">
          <div
            role="img"
            aria-label={`Horizontal stacked bar chart showing monthly savings breakdown across ${activeLevers.length} optimisation levers`}
            className="h-9 w-full overflow-hidden rounded-lg border border-gray-400 bg-gray-100 p-0.5"
          >
            <div className="flex h-full w-full gap-0.5 overflow-hidden rounded-md">
              {activeLevers.map((lever, index) => {
                const style =
                  LEVER_PALETTE[index % LEVER_PALETTE.length];
                const widthPct = Math.max(
                  2,
                  Math.round(lever.percentage * 10) / 10
                );

                return (
                  <div
                    key={lever.id}
                    style={{ width: `${widthPct}%` }}
                    title={`${lever.label}: ${currencyFormatter.format(
                      lever.monthly_savings
                    )}/mo (${Math.round(lever.percentage)}%)`}
                    className={`${style.fill} h-full transition-all`}
                  />
                );
              })}
            </div>
          </div>

          <ul className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            {activeLevers.map((lever, index) => {
              const style =
                LEVER_PALETTE[index % LEVER_PALETTE.length];

              return (
                <li
                  key={lever.id}
                  className="flex items-center justify-between gap-3 rounded-lg border border-gray-300 bg-slate-50 px-4 py-3"
                >
                  <div className="flex items-center gap-2.5">
                    <span
                      aria-hidden="true"
                      className={`h-3.5 w-3.5 shrink-0 rounded-sm ${style.dot}`}
                    />
                    <span className="text-sm font-semibold text-gray-900">
                      {lever.label}
                    </span>
                  </div>

                  <div className="text-right">
                    <span className="text-sm font-bold text-gray-950">
                      {currencyFormatter.format(lever.monthly_savings)}/mo
                    </span>
                    <span className="ml-1.5 text-xs font-semibold text-gray-700">
                      ({Math.round(lever.percentage)}%)
                    </span>
                  </div>
                </li>
              );
            })}
          </ul>
        </div>
      )}
    </section>
  );
}
