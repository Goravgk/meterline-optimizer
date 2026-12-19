const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || ""
).replace(/\/$/, "");

const INTAKE_ENDPOINT = `${API_BASE_URL}/api/intake/parse/`;

function getCSRFToken() {
  const cookie = document.cookie
    .split("; ")
    .find((row) => row.startsWith("csrftoken="));

  return cookie
    ? decodeURIComponent(cookie.split("=")[1])
    : "";
}

export async function parseWorkloadDescription(description) {
  if (
    typeof description !== "string" ||
    !description.trim()
  ) {
    throw new Error("Please describe your AI workload.");
  }

  try {
    const csrfToken = getCSRFToken();

    const response = await fetch(INTAKE_ENDPOINT, {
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
        description: description.trim(),
      }),
    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      throw new Error(
        data?.error ||
        data?.detail ||
        `Intake request failed (${response.status}).`
      );
    }

    if (
      !data ||
      typeof data !== "object" ||
      !Array.isArray(data.workloads)
    ) {
      throw new Error(
        "Invalid response received from intake API."
      );
    }

    return {
      workloads: data.workloads,
      fallback: Boolean(data.fallback),
    };
  } catch (error) {
    console.error("AI intake error:", error);

    if (error instanceof TypeError) {
      throw new Error(
        "Unable to connect to the server. Please check your connection and try again."
      );
    }

    throw error;
  }
}
