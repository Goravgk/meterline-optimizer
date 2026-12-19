import { useWorkloads } from "./hooks/useWorkloads";
import IntakePanel from "./components/intake/IntakePanel";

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

  return (
    <IntakePanel
      workloads={workloads}
      setWorkloads={setWorkloads}
      addWorkload={addWorkload}
      updateWorkload={updateWorkload}
      deleteWorkload={deleteWorkload}
      duplicateWorkload={duplicateWorkload}
      clearWorkloads={clearWorkloads}
      storageError={storageError}
    />
  );
}

export default App;
