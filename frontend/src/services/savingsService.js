const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || ""
).replace(/\/$/, "");

const CALCULATE_ENDPOINT =
  import.meta.env.VITE_CALCULATE_ENDPOINT ||
  `${API_BASE_URL}/api/savings/calculate/`;

const LEAD_CAPTURE_ENDPOINT =
  import.meta.env.VITE_LEAD_ENDPOINT ||
  `${API_BASE_URL}/api/leads/capture/`;

function getCSRFToken() {
  const cookie = document.cookie
    .split("; ")
    .find((row) => row.startsWith("csrftoken="));

  return cookie
    ? decodeURIComponent(cookie.split("=")[1])
    : "";
}

function toSafeNumber(value, fallback = 0) {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : fallback;
}

function normalizeLevers(rawLevers, totalMonthlySavings) {
  const defaultLabels = {
    model_routing: "Model Routing & Right-Sizing",
    prompt_caching: "Prompt Caching",
    batch_processing: "Batch API Processing",
    token_optimization: "Token & Context Optimization",
  };

  let items = [];

  if (Array.isArray(rawLevers)) {
    items = rawLevers.map((lever, index) => ({
      id: lever.id || lever.key || `lever-${index}`,
      label:
        lever.label ||
        lever.name ||
        defaultLabels[lever.key] ||
        `Optimization Lever ${index + 1}`,
      monthly_savings: Math.max(
        0,
        toSafeNumber(
          lever.monthly_savings ??
            lever.savings ??
            lever.amount
        )
      ),
    }));
  } else if (
    rawLevers &&
    typeof rawLevers === "object"
  ) {
    items = Object.entries(rawLevers).map(
      ([key, value]) => ({
        id: key,
        label:
          defaultLabels[key] ||
          key.replaceAll("_", " "),
        monthly_savings: Math.max(
          0,
          toSafeNumber(
            typeof value === "object" && value !== null
              ? value.monthly_savings ?? value.savings
              : value
          )
        ),
      })
    );
  }

  const leverSum = items.reduce(
    (sum, item) => sum + item.monthly_savings,
    0
  );
  const denominator =
    leverSum > 0
      ? leverSum
      : Math.max(totalMonthlySavings, 1);

  return items.map((item) => ({
    ...item,
    percentage:
      leverSum > 0
        ? (item.monthly_savings / denominator) * 100
        : 0,
  }));
}

function normalizeBreakdowns(rawLines = []) {
  if (!Array.isArray(rawLines)) {
    return [];
  }

  return rawLines.map((line, index) => {
    const currentMonthly = toSafeNumber(
      line.current_monthly_spend ??
        line.current_spend ??
        line.baseline_cost
    );
    const optimisedMonthly = toSafeNumber(
      line.optimised_monthly_spend ??
        line.optimized_monthly_spend ??
        line.optimised_spend ??
        line.optimized_spend ??
        line.optimized_cost
    );
    const monthlySavings = Math.max(
      0,
      toSafeNumber(
        line.monthly_savings ??
          currentMonthly - optimisedMonthly
      )
    );

    return {
      id: line.id || line.workload_id || `line-${index}`,
      name:
        line.name ||
        line.workload_name ||
        `Workload ${index + 1}`,
      current_provider:
        line.current_provider || line.provider || "",
      current_model:
        line.current_model || line.model || "",
      recommended_provider:
        line.recommended_provider ||
        line.target_provider ||
        line.provider ||
        "",
      recommended_model:
        line.recommended_model ||
        line.target_model ||
        line.model ||
        "",
      current_monthly_spend: currentMonthly,
      optimised_monthly_spend: optimisedMonthly,
      monthly_savings: monthlySavings,
      explanation:
        line.explanation ||
        line.summary ||
        "Switching to a better-matched model and applying caching reduces token cost while meeting your quality tier.",
    };
  });
}

function normalizeTopModels(rawModels = []) {
  if (!Array.isArray(rawModels)) {
    return [];
  }

  return rawModels.slice(0, 3).map((item, index) => ({
    rank: index + 1,
    provider: item.provider || "—",
    model: item.model || item.name || "—",
    monthly_spend: toSafeNumber(
      item.monthly_spend ??
        item.estimated_monthly_spend ??
        item.total_cost
    ),
    monthly_savings: Math.max(
      0,
      toSafeNumber(
        item.monthly_savings ?? item.savings
      )
    ),
    quality_tier:
      item.quality_tier ||
      item.quality_req ||
      "good_enough",
    notes:
      item.notes ||
      item.tradeoff ||
      "Meets workload quality requirements",
  }));
}

function normalizeSavingsResponse(data) {
  const currentMonthlySpend = toSafeNumber(
    data.current_monthly_spend ??
      data.current_spend ??
      data.total_current_spend
  );

  const optimisedMonthlySpend = toSafeNumber(
    data.optimised_monthly_spend ??
      data.optimized_monthly_spend ??
      data.optimised_spend ??
      data.optimized_spend ??
      data.total_optimised_spend
  );

  const monthlySavings = Math.max(
    0,
    toSafeNumber(
      data.monthly_savings ??
        currentMonthlySpend - optimisedMonthlySpend
    )
  );

  const annualSavings = Math.max(
    0,
    toSafeNumber(
      data.annual_savings ?? monthlySavings * 12
    )
  );

  const rawLevers =
    data.levers ??
    data.lever_breakdown ??
    data.optimization_levers ??
    [];

  const rawLines =
    data.workload_breakdowns ??
    data.line_breakdowns ??
    data.lines ??
    data.workloads ??
    [];

  const rawTopModels =
    data.top_models ??
    data.top_3_models ??
    data.alternatives ??
    [];

  return {
    current_monthly_spend: currentMonthlySpend,
    optimised_monthly_spend: optimisedMonthlySpend,
    monthly_savings: monthlySavings,
    annual_savings: annualSavings,
    levers: normalizeLevers(rawLevers, monthlySavings),
    workload_breakdowns: normalizeBreakdowns(rawLines),
    top_models: normalizeTopModels(rawTopModels),
  };
}

export async function calculateWorkloadSavings(workloads) {
  if (!Array.isArray(workloads) || workloads.length === 0) {
    throw new Error(
      "At least one workload is required to calculate savings."
    );
  }

  try {
    const csrfToken = getCSRFToken();

    const response = await fetch(CALCULATE_ENDPOINT, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        ...(csrfToken && {
          "X-CSRFToken": csrfToken,
        }),
      },
      body: JSON.stringify({
        workloads,
      }),
    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      throw new Error(
        data?.error ||
          data?.detail ||
          `Savings calculation failed (${response.status}).`
      );
    }

    if (!data || typeof data !== "object") {
      throw new Error(
        "Invalid response received from savings API."
      );
    }

    return normalizeSavingsResponse(data);
  } catch (error) {
    console.error("Savings calculation error:", error);

    if (error instanceof TypeError) {
      throw new Error(
        "Unable to connect to the server. Please check your connection and try again."
      );
    }

    throw error;
  }
}

export async function submitLeadCapture(payload) {
  try {
    const csrfToken = getCSRFToken();

    const response = await fetch(LEAD_CAPTURE_ENDPOINT, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        ...(csrfToken && {
          "X-CSRFToken": csrfToken,
        }),
      },
      body: JSON.stringify(payload),
    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      throw new Error(
        data?.error ||
          data?.detail ||
          `Submission failed (${response.status}).`
      );
    }

    return data || { ok: true };
  } catch (error) {
    console.error("Lead capture error:", error);

    if (error instanceof TypeError) {
      throw new Error(
        "Unable to connect to the server. Please check your connection and try again."
      );
    }

    throw error;
  }
}
