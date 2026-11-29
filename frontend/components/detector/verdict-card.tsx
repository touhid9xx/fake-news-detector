"use client";

import { motion } from "framer-motion";
import { ShieldAlert, ShieldCheck } from "lucide-react";

import { ConfidenceMeter } from "@/components/detector/confidence-meter";
import { EmptyIllustration } from "@/components/detector/empty-illustration";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { CheckResponse } from "@/lib/schemas/check";

type VerdictCardProps =
  | { state: "empty" }
  | { state: "loading" }
  | { state: "success"; result: CheckResponse }
  | { state: "error"; message: string };

export function VerdictCard(props: VerdictCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
    >
      <Card className="glass h-full border-border/60">
        <CardHeader>
          <CardTitle className="text-sm text-muted-foreground">
            Verdict
          </CardTitle>
        </CardHeader>
        <CardContent>
          {props.state === "empty" && (
            <div className="space-y-6">
              <EmptyIllustration />
              <ConfidenceMeter value={null} />
            </div>
          )}

          {props.state === "loading" && (
            <div className="space-y-4 py-6">
              <Skeleton className="mx-auto h-16 w-16 rounded-full" />
              <Skeleton className="mx-auto h-4 w-1/2" />
              <Skeleton className="h-2 w-full" />
              <Skeleton className="h-3 w-1/3" />
            </div>
          )}

          {props.state === "success" && (
            <SuccessPanel result={props.result} />
          )}

          {props.state === "error" && (
            <div className="space-y-3 py-8 text-center">
              <ShieldAlert className="mx-auto h-12 w-12 text-verdict-fake" />
              <p className="text-sm font-medium text-verdict-fake">
                Could not classify
              </p>
              <p className="mx-auto max-w-xs text-xs text-muted-foreground">
                {props.message}
              </p>
            </div>
          )}
        </CardContent>
      </Card>
    </motion.div>
  );
}

function SuccessPanel({ result }: { result: CheckResponse }) {
  const isReal = result.label === "real";

  return (
    <motion.div
      key={result.label + result.confidence}
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
      className="space-y-5"
    >
      <div className="flex flex-col items-center gap-3 text-center">
        <div
          className={
            isReal
              ? "rounded-full bg-verdict-real/15 p-4 text-verdict-real"
              : "rounded-full bg-verdict-fake/15 p-4 text-verdict-fake"
          }
        >
          {isReal ? (
            <ShieldCheck className="h-10 w-10" />
          ) : (
            <ShieldAlert className="h-10 w-10" />
          )}
        </div>
        <div>
          <p
            className={
              isReal
                ? "text-2xl font-bold text-verdict-real"
                : "text-2xl font-bold text-verdict-fake"
            }
          >
            {isReal ? "Real" : "Fake"}
          </p>
          <p className="text-xs text-muted-foreground">
            Model {result.model_version}
          </p>
        </div>
      </div>

      <ConfidenceMeter value={result.confidence} variant={result.label} />
    </motion.div>
  );
}
