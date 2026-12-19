import HeadlineMetrics from "./HeadlineMetrics";
import LeverBreakdownChart from "./LeverBreakdownChart";
import WorkloadBreakdownCards from "./WorkloadBreakdownCards";
import TopModelsTable from "./TopModelsTable";
import ConditionalLeadCTA from "./ConditionalLeadCTA";

export default function ResultsDashboard({
  results,
  onBackToEdit,
}) {
  if (!results) {
    return null;
  }

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-5xl space-y-8">

        <header className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p className="text-sm font-bold uppercase tracking-wide text-blue-800">
              Meterline Savings Report
            </p>

            <h1 className="mt-2 text-3xl font-bold text-gray-950 sm:text-4xl">
              Your AI Cost Optimisation Results
            </h1>

            <p className="mt-2 max-w-2xl text-base leading-6 text-gray-700">
              Deterministic cost simulation across your verified workloads,
              caching ratios, and quality requirements.
            </p>
          </div>

          <button
            type="button"
            onClick={onBackToEdit}
            className="rounded-lg border border-gray-600 bg-white px-4 py-2.5 text-sm font-semibold text-gray-900 hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2"
          >
            ← Edit Workloads
          </button>
        </header>

        <HeadlineMetrics
          currentMonthlySpend={results.current_monthly_spend}
          optimisedMonthlySpend={results.optimised_monthly_spend}
          annualSavings={results.annual_savings}
          monthlySavings={results.monthly_savings}
        />

        <LeverBreakdownChart
          levers={results.levers}
          monthlySavings={results.monthly_savings}
        />

        <WorkloadBreakdownCards
          breakdowns={results.workload_breakdowns}
        />

        <TopModelsTable
          models={results.top_models}
        />

        <ConditionalLeadCTA
          monthlySavings={results.monthly_savings}
          currentMonthlySpend={results.current_monthly_spend}
        />

      </div>
    </main>
  );
}
