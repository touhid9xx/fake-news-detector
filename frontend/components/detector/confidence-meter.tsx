"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

interface ConfidenceMeterProps {
  value: number | null;
  variant?: "real" | "fake" | "neutral";
  className?: string;
}

export function ConfidenceMeter({
  value,
  variant = "neutral",
  className,
}: ConfidenceMeterProps) {
  const pct = value === null ? 0 : Math.max(0, Math.min(100, value * 100));

  const fillClass =
    variant === "real"
      ? "bg-gradient-to-r from-verdict-real/70 to-verdict-real"
      : variant === "fake"
        ? "bg-gradient-to-r from-verdict-fake/70 to-verdict-fake"
        : "bg-gradient-to-r from-primary/60 to-primary";

  return (
    <div className={cn("space-y-2", className)}>
      <div className="flex items-baseline justify-between">
        <span className="text-xs font-medium text-muted-foreground">
          Confidence
        </span>
        <span className="text-sm font-semibold tabular-nums">
          {value === null ? "—" : `${pct.toFixed(1)}%`}
        </span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
        <motion.div
          key={value ?? "empty"}
          initial={{ width: 0 }}
          animate={{ width: `${pct}%` }}
          transition={{ duration: 0.7, ease: "easeOut" }}
          className={cn("h-full rounded-full", fillClass)}
        />
      </div>
    </div>
  );
}
