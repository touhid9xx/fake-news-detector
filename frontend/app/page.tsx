"use client";

import { motion } from "framer-motion";
import { Sparkles } from "lucide-react";
import { useState } from "react";

import { DetectorForm } from "@/components/detector/detector-form";
import { VerdictCard } from "@/components/detector/verdict-card";
import { SkeletonToggle } from "@/components/dev/skeleton-toggle";
import type { CheckResponse } from "@/lib/schemas/check";
import { useUiStore } from "@/lib/stores/ui-store";

type VerdictState =
  | { state: "empty" }
  | { state: "loading" }
  | { state: "success"; result: CheckResponse }
  | { state: "error"; message: string };

export default function HomePage() {
  const showSkeletonPreview = useUiStore((s) => s.showSkeletonPreview);
  const [verdict, setVerdict] = useState<VerdictState>({ state: "empty" });

  // When skeleton preview is on, it overrides the real verdict state
  const displayed = showSkeletonPreview
    ? { state: "loading" as const }
    : verdict;

  return (
    <div className="space-y-10">
      <motion.section
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: "easeOut" }}
        className="space-y-4 text-center"
      >
        <div className="inline-flex items-center gap-2 rounded-full border border-border/60 bg-card/60 px-4 py-1.5 text-xs font-medium text-muted-foreground backdrop-blur">
          <Sparkles className="h-3.5 w-3.5 text-primary" />
          Embedding + LSTM · CPU inference
        </div>
        <h1 className="text-4xl font-bold tracking-tight sm:text-5xl md:text-6xl">
          <span className="text-gradient">Real or fake?</span>
          <br />
          <span className="text-foreground">Know in seconds.</span>
        </h1>
        <p className="mx-auto max-w-xl text-base text-muted-foreground">
          Paste an article. Our model reads the text and returns a verdict with
          confidence — cached when possible, queued when long.
        </p>
      </motion.section>

      <div className="flex justify-end">
        <SkeletonToggle />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <DetectorForm
          onResult={(result) => setVerdict({ state: "success", result })}
          onError={(message) => setVerdict({ state: "error", message })}
        />
        <VerdictCard {...displayed} />
      </div>
    </div>
  );
}
