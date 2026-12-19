export default function WorkloadActions({
  workloadCount,
  onAdd,
  onClear,
}) {
  return (
    <section
      aria-label="Workload actions"
      className="mt-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between"
    >
      <p
        className="text-sm font-semibold text-gray-800"
        aria-live="polite"
      >
        {workloadCount}{" "}
        {workloadCount === 1 ? "workload" : "workloads"} added
      </p>

      <div className="flex flex-col gap-3 sm:flex-row">
        <button
          type="button"
          onClick={onAdd}
          className="rounded-lg bg-blue-700 px-5 py-3 font-semibold text-white hover:bg-blue-800 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2"
        >
          + Add Workload
        </button>

        <button
          type="button"
          onClick={onClear}
          disabled={workloadCount === 0}
          className="rounded-lg border border-red-700 px-5 py-3 font-semibold text-red-800 hover:bg-red-50 focus:outline-none focus:ring-2 focus:ring-red-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
        >
          Clear All
        </button>
      </div>
    </section>
  );
}
