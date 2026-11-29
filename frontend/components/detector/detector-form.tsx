"use client";

import { Loader2, ShieldCheck } from "lucide-react";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

import { CheckRequestSchema } from "@/lib/schemas/check";
import { useCheckArticle } from "@/hooks/use-check-article";

const MIN_LENGTH = 20;
const MAX_LENGTH = 50_000;

interface DetectorFormProps {
  onResult: (result: { label: "real" | "fake"; confidence: number; model_version: string }) => void;
  onError: (message: string) => void;
}

export function DetectorForm({ onResult, onError }: DetectorFormProps) {
  const [text, setText] = useState("");
  const trimmed = text.trim();
  const isValid = trimmed.length >= MIN_LENGTH && trimmed.length <= MAX_LENGTH;

  const mutation = useCheckArticle();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const parsed = CheckRequestSchema.safeParse({ text: trimmed });
    if (!parsed.success) {
      onError(parsed.error.issues[0]?.message ?? "Invalid input.");
      return;
    }
    mutation.mutate(parsed.data, {
      onSuccess: (data) => onResult(data),
      onError: (err) => onError(err.message),
    });
  };

  return (
    <Card className="glass border-border/60">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-lg">
          <ShieldCheck className="h-5 w-5 text-primary" />
          Analyze an article
        </CardTitle>
        <CardDescription>
          Paste the article text. Minimum {MIN_LENGTH} characters; very long
          texts may be queued for async processing.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            className="min-h-[200px] w-full resize-y rounded-lg border border-input bg-background/60 p-3 text-sm outline-none ring-offset-background placeholder:text-muted-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:opacity-60"
            placeholder="Paste article text here…"
            maxLength={MAX_LENGTH}
            disabled={mutation.isPending}
          />
          <div className="flex items-center justify-between gap-4">
            <span className="text-xs text-muted-foreground tabular-nums">
              {trimmed.length.toLocaleString()} / {MAX_LENGTH.toLocaleString()}
            </span>
            <Button type="submit" disabled={!isValid || mutation.isPending}>
              {mutation.isPending ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Checking…
                </>
              ) : (
                <>
                  <ShieldCheck className="mr-2 h-4 w-4" />
                  Check article
                </>
              )}
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
