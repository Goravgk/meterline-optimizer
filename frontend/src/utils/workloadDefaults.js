export const WORKLOAD_PROVIDERS = [
  "openai",
  "anthropic",
  "google",
  "mistral",
  "deepseek",
  "groq",
];

export const TASK_TYPES = [
  "chat",
  "classification",
  "summarisation",
  "code",
  "rag",
  "agentic",
];

export const QUALITY_REQUIREMENTS = [
  "frontier",
  "good_enough",
  "cheapest",
];

export const DEFAULT_WORKLOAD_VALUES = {
  name: "New Workload",
  provider: "openai",
  model: "gpt-4o",
  requests_per_month: 40000,
  avg_input_tokens: 1200,
  avg_output_tokens: 300,
  task_type: "chat",
  quality_req: "good_enough",
  cached_prefix_ratio: 0.6,
  batch_eligible_ratio: 0.0,
  inferred_fields: [],
};

export function createWorkloadLine(overrides = {}) {
  return {
    id: crypto.randomUUID(),
    ...DEFAULT_WORKLOAD_VALUES,
    ...overrides,
    inferred_fields: overrides.inferred_fields
      ? [...overrides.inferred_fields]
      : [],
  };
}

export function createEmptyWorkloadLine() {
  return createWorkloadLine({
    name: "",
    model: "",
    requests_per_month: 0,
    avg_input_tokens: 0,
    avg_output_tokens: 0,
    cached_prefix_ratio: 0,
    batch_eligible_ratio: 0,
    inferred_fields: [],
  });
}
