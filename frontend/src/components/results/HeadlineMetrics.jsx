import { useId } from "react";

const currencyFormatter = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

function formatCurrency(amount) {
  return currencyFormatter.format(Number.isFinite(amount) ? amount : 0);
}

export default function HeadlineMetrics({
  currentMonthlySpend = 0,
  optimisedMonthlySpend = 0,
  annualSavings = 0,
  monthlySavings = 0,
}) {
  const headingId = useId();

  const reductionPercent =
    currentMonthlySpend > 0
      ? Math.round((monthlySavings / currentMonthlySpend) * 100)
      : 0;

  return (
    <section aria-labelledby={headingId}>
      <h2 id={headingId} className="sr-only">
        Headline Spend and Savings Summary
      </h2>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-gray-300 bg-white p-5 shadow-sm">
          <p className="text-sm font-semibold text-gray-700">
            Current Monthly Spend
          </p>
          <p className="mt-2 text-3xl font-extrabold tracking-tight text-gray-950 sm:text-4xl">
            {formatCurrency(currentMonthlySpend)}
          </p>
          <p className="mt-2 text-xs font-medium text-gray-700">
            {formatCurrency(currentMonthlySpend * 12)} / year baseline
          </p>
        </div>

        <div className="rounded-xl border border-blue-700 bg-white p-5 shadow-sm">
          <p className="text-sm font-semibold text-blue-900">
            Optimised Monthly Spend
          </p>
          <p className="mt-2 text-3xl font-extrabold tracking-tight text-blue-950 sm:text-4xl">
            {formatCurrency(optimisedMonthlySpend)}
          </p>
          <p className="mt-2 text-xs font-medium text-gray-700">
            {reductionPercent > 0
              ? `${reductionPercent}% monthly cost reduction`
              : "Already near optimal pricing"}
          </p>
        </div>

        <div className="rounded-xl border border-emerald-800 bg-emerald-50 p-5 shadow-sm">
          <p className="text-sm font-bold text-emerald-950">
            Projected Annual Savings
          </p>
          <p className="mt-2 text-3xl font-extrabold tracking-tight text-emerald-950 sm:text-4xl">
            {formatCurrency(annualSavings)}
          </p>
          <p className="mt-2 text-xs font-semibold text-emerald-900">
            {formatCurrency(monthlySavings)} saved every month
          </p>
        </div>
      </div>
    </section>
  );
}
