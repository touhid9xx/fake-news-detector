"use client";

import { useMutation } from "@tanstack/react-query";
import { toast } from "sonner";

import { CheckResponseSchema, type CheckRequest, type CheckResponse } from "@/lib/schemas/check";
import { useUiStore } from "@/lib/stores/ui-store";

/**
 * MOCKED mutation — F4 replaces the mutationFn body with apiFetch<CheckResponse>
 * POST /api/v1/check. Everything else (callbacks, toast, error surface) stays.
 */
async function mockCheckArticle(
  request: CheckRequest,
  forceError: boolean,
): Promise<CheckResponse> {
  await new Promise((resolve) => setTimeout(resolve, 900));

  if (forceError) {
    throw new Error("Simulated prediction failure. Backend will be wired in F4.");
  }

  // Deterministic-ish mock: hash text length so repeated submits feel stable
  const seed = request.text.length % 100;
  const isReal = seed % 2 === 0;
  const confidence = 0.72 + (seed % 20) / 100; // 0.72 – 0.91

  return CheckResponseSchema.parse({
    label: isReal ? "real" : "fake",
    confidence: Number(confidence.toFixed(2)),
    model_version: "1.0.0-mock",
  });
}

export function useCheckArticle() {
  const forceError = useUiStore((s) => s.forceError);

  return useMutation({
    mutationFn: (request: CheckRequest) => mockCheckArticle(request, forceError),
    onSuccess: (data) => {
      const isReal = data.label === "real";
      toast[isReal ? "success" : "error"](
        isReal ? "Verdict: Real" : "Verdict: Fake",
        {
          description: `Confidence ${(data.confidence * 100).toFixed(1)}% · Model ${data.model_version}`,
        },
      );
    },
    onError: (error: Error) => {
      toast.error("Check failed", { description: error.message });
    },
  });
}
