import { z } from "zod";

export const VerdictSchema = z.enum(["real", "fake"]);
export type Verdict = z.infer<typeof VerdictSchema>;

export const CheckResponseSchema = z.object({
  label: VerdictSchema,
  confidence: z.number().min(0).max(1),
  model_version: z.string().min(1),
});

export type CheckResponse = z.infer<typeof CheckResponseSchema>;

export const CheckRequestSchema = z.object({
  text: z
    .string()
    .trim()
    .min(20, "Article must be at least 20 characters.")
    .max(50_000, "Article exceeds 50,000 characters."),
});

export type CheckRequest = z.infer<typeof CheckRequestSchema>;
