"use client";

import { useMutation } from "@tanstack/react-query";
import { toast } from "sonner";

import { ApiError, apiFetch } from "@/lib/api/client";
import {
  CheckResponseSchema,
  type CheckRequest,
  type CheckResponse,
} from "@/lib/schemas/check";
import { useUiStore } from "@/lib/stores/ui-store";

const USE_MOCK = process.env.NEXT_PUBLIC_USE_MOCK_API === "true";

async function mockCheckArticle(
  request: CheckRequest,
  forceError: boolean,
): Promise<CheckResponse> {
  await new Promise((resolve) => setTimeout(resolve, 900));

  if (forceError) {
    throw new ApiError(
      "Simulated prediction failure (mock mode).",
      "MOCK_ERROR",
      500,
    );
  }

  const seed = request.text.length % 100;
  const isReal = seed % 2 === 0;
  const confidence = 0.72 + (seed % 20) / 100;

  return CheckResponseSchema.parse({
    label: isReal ? "real" : "fake",
    confidence: Number(confidence.toFixed(2)),
    model_version: "1.0.0-mock",
  });
}

async function realCheckArticle(request: CheckRequest): Promise<CheckResponse> {
  const raw = await apiFetch<unknown>("/api/v1/check", {
    method: "POST",
    body: JSON.stringify(request),
  });
  // Zod parse at the boundary: if the backend contract drifts, the
  // mutation throws a ZodError, which the caller treats as a bug.
  return CheckResponseSchema.parse(raw);
}

export function useCheckArticle() {
  const forceError = useUiStore((s) => s.forceError);

  return useMutation<CheckResponse, Error, CheckRequest>({
    mutationFn: (request) =>
      USE_MOCK ? mockCheckArticle(request, forceError) : realCheckArticle(request),

    onSuccess: (data) => {
      const isReal = data.label === "real";
      toast[isReal ? "success" : "error"](
        isReal ? "Verdict: Real" : "Verdict: Fake",
        {
          description: `Confidence ${(data.confidence * 100).toFixed(1)}% · Model ${data.model_version}`,
        },
      );
    },

    onError: (error) => {
      // Network failure: distinct from a real server error.
      if (error instanceof ApiError && error.code === "NETWORK_ERROR") {
        toast.warning("Cannot reach the server", {
          description: "Make sure the backend is running on port 8000.",
        });
        return;
      }

      // Domain/HTTP error: surface the request_id for support.
      if (error instanceof ApiError) {
        toast.error("Check failed", {
          description: error.requestId
            ? `${error.message} (ref: ${error.requestId})`
            : error.message,
        });
        return;
      }

      // ZodError or unexpected throw: treat as bug, log-friendly message.
      toast.error("Unexpected response", {
        description: "The server returned an unexpected shape.",
      });
    },
  });
}
