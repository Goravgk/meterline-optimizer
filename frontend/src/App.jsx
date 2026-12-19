import { useState, useCallback } from "react";
import { useWorkloads } from "./hooks/useWorkloads";
import { useSavingsCalculation } from "./hooks/useSavingsCalculation";
import IntakePanel from "./components/intake/IntakePanel";
import ResultsDashboard from "./components/results/ResultsDashboard";

function App() {
  const {
    workloads,
    setWorkloads,
    addWorkload,
    updateWorkload,
    deleteWorkload,
    duplicateWorkload,
    clearWorkloads,
    storageError,
  } = useWorkloads();

  const {
    results,
    loading,
    error,
    calculateSavings,
    resetResults,
  } = useSavingsCalculation();

  const [showResults, setShowResults] = useState(false);

  const handleContinue = useCallback(
    async (reviewedWorkloads) => {
      const calculationResults =
        await calculateSavings(reviewedWorkloads);

      if (calculationResults) {
        setShowResults(true);
      }
    },
    [calculateSavings]
  );

  const handleBackToEdit = useCallback(() => {
    resetResults();
    setShowResults(false);
  }, [resetResults]);

  return (
    <>
      {showResults && results ? (
        <ResultsDashboard
          results={results}
          onBackToEdit={handleBackToEdit}
        />
      ) : (
        <IntakePanel
          workloads={workloads}
          setWorkloads={setWorkloads}
          addWorkload={addWorkload}
          updateWorkload={updateWorkload}
          deleteWorkload={deleteWorkload}
          duplicateWorkload={duplicateWorkload}
          clearWorkloads={clearWorkloads}
          storageError={storageError}
          calculating={loading}
          onContinue={handleContinue}
        />
      )}

      {loading && (
        <div
          role="status"
          aria-live="polite"
          className="fixed bottom-4 left-1/2 z-50 -translate-x-1/2 rounded-lg border border-blue-800 bg-blue-950 px-6 py-3 text-sm font-semibold text-white shadow-lg"
        >
          Calculating your AI savings...
        </div>
      )}

      {error && !loading && (
        <div
          role="alert"
          className="fixed bottom-4 left-1/2 z-50 w-[calc(100%-2rem)] max-w-lg -translate-x-1/2 rounded-lg border border-red-800 bg-white p-4 text-sm font-semibold text-red-900 shadow-lg"
        >
          <div className="flex items-start justify-between gap-3">
            <p>{error}</p>

            <button
              type="button"
              onClick={resetResults}
              aria-label="Dismiss calculation error"
              className="shrink-0 rounded px-2 py-1 font-bold text-red-900 hover:bg-red-50 focus:outline-none focus:ring-2 focus:ring-red-700"
            >
              ×
            </button>
          </div>
        </div>
      )}
    </>
  );
}

export default App;
