"use client";

import { motion } from "framer-motion";

import { ConfidenceMeter } from "@/components/detector/confidence-meter";
import { EmptyIllustration } from "@/components/detector/empty-illustration";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

interface VerdictCardProps {
  state: "empty" | "loading";
}

export function VerdictCard({ state }: VerdictCardProps) {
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
          {state === "empty" ? (
            <div className="space-y-6">
              <EmptyIllustration />
              <ConfidenceMeter value={null} />
            </div>
          ) : (
            <div className="space-y-4 py-6">
              <Skeleton className="mx-auto h-16 w-16 rounded-full" />
              <Skeleton className="mx-auto h-4 w-1/2" />
              <Skeleton className="h-2 w-full" />
              <Skeleton className="h-3 w-1/3" />
            </div>
          )}
        </CardContent>
      </Card>
    </motion.div>
  );
}
