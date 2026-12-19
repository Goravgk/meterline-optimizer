import { useId } from "react";

const currencyFormatter = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

export default function TopModelsTable({ models = [] }) {
  const headingId = useId();
  const safeModels = Array.isArray(models) ? models.slice(0, 3) : [];

  if (safeModels.length === 0) {
    return null;
  }

  return (
    <section
      aria-labelledby={headingId}
      className="rounded-xl border border-gray-300 bg-white p-5 shadow-sm sm:p-6"
    >
      <div className="mb-4">
        <h2
          id={headingId}
          className="text-xl font-bold text-gray-950"
        >
          Top 3 Model Options
        </h2>
        <p className="mt-1 text-sm text-gray-700">
          Ranked alternatives that meet your workload quality constraints.
        </p>
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full border-collapse text-left text-sm">
          <caption className="sr-only">
            Top 3 recommended AI models ranked by monthly savings
          </caption>
          <thead>
            <tr className="border-b-2 border-gray-300 bg-slate-50 text-gray-900">
              <th scope="col" className="px-4 py-3 font-bold">
                Rank
              </th>
              <th scope="col" className="px-4 py-3 font-bold">
                Provider &amp; Model
              </th>
              <th scope="col" className="px-4 py-3 font-bold">
                Quality Tier
              </th>
              <th scope="col" className="px-4 py-3 font-bold">
                Est. Monthly Spend
              </th>
              <th scope="col" className="px-4 py-3 font-bold">
                Monthly Savings
              </th>
              <th scope="col" className="px-4 py-3 font-bold">
                Notes
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {safeModels.map((item) => (
              <tr key={`${item.rank}-${item.model}`} className="hover:bg-slate-50">
                <td className="whitespace-nowrap px-4 py-3.5 font-bold text-gray-950">
                  #{item.rank}
                </td>
                <td className="whitespace-nowrap px-4 py-3.5 font-semibold text-gray-950">
                  <span className="capitalize">{item.provider}</span>{" "}
                  <span className="text-gray-700">/</span> {item.model}
                </td>
                <td className="whitespace-nowrap px-4 py-3.5 capitalize text-gray-800">
                  {String(item.quality_tier).replaceAll("_", " ")}
                </td>
                <td className="whitespace-nowrap px-4 py-3.5 font-semibold text-gray-950">
                  {currencyFormatter.format(item.monthly_spend)}/mo
                </td>
                <td className="whitespace-nowrap px-4 py-3.5 font-bold text-emerald-900">
                  {currencyFormatter.format(item.monthly_savings)}/mo
                </td>
                <td className="px-4 py-3.5 text-gray-800">
                  {item.notes}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
