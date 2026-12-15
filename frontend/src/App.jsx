import './App.css'

export default function App() {
  return (
    <main className="min-h-screen bg-zinc-950 text-white">
      <nav className="border-b border-zinc-800 px-8 py-5">
        <div className="mx-auto flex max-w-6xl items-center justify-between">
          <h1 className="text-xl font-bold tracking-tight">
            AI Cost Optimizer
          </h1>
          <span className="rounded-full border border-zinc-700 px-3 py-1 text-xs text-zinc-400">
            Early Access
          </span>
        </div>
      </nav>

      <section className="mx-auto max-w-6xl px-8 py-24">
        <p className="mb-4 text-sm font-medium text-indigo-400">
          INTELLIGENT AI SPEND MANAGEMENT
        </p>

        <h2 className="max-w-3xl text-5xl font-bold leading-tight tracking-tight">
          Optimize your AI costs.
          <span className="text-zinc-500">
            {" "}Without compromising quality.
          </span>
        </h2>

        <p className="mt-6 max-w-xl text-lg leading-relaxed text-zinc-400">
          Understand your AI workload, compare model costs, and discover
          smarter ways to optimize your LLM spending.
        </p>

        <div className="mt-10 flex flex-wrap gap-4">
          <span className="rounded-lg bg-indigo-600 px-5 py-3 text-sm font-semibold">
            Workload optimization
          </span>
          <span className="rounded-lg border border-zinc-700 px-5 py-3 text-sm text-zinc-300">
            Multi-provider support
          </span>
        </div>

        <div className="mt-20 grid gap-4 sm:grid-cols-3">
          {[
            ["01", "Analyze", "Understand your current AI workload."],
            ["02", "Compare", "Evaluate models across providers."],
            ["03", "Optimize", "Find cost-efficient alternatives."]
          ].map(([number, title, description]) => (
            <div
              key={number}
              className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-6"
            >
              <p className="text-sm text-indigo-400">{number}</p>
              <h3 className="mt-4 text-xl font-semibold">{title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-zinc-400">
                {description}
              </p>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}