"use client";

import { motion } from "framer-motion";
import { FileSearch, ShieldCheck, Sparkles } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

export default function HomePage() {
  return (
    <div className="space-y-12">
      {/* Hero */}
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

      {/* Input card */}
      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.1, ease: "easeOut" }}
      >
        <Card className="glass border-border/60">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg">
              <FileSearch className="h-5 w-5 text-primary" />
              Analyze an article
            </CardTitle>
            <CardDescription>
              Paste the article text below. Minimum 20 characters; longer texts
              may be queued for async processing.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <textarea
              className="min-h-[180px] w-full resize-y rounded-lg border border-input bg-background/60 p-3 text-sm outline-none ring-offset-background placeholder:text-muted-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
              placeholder="Paste article text here…"
              disabled
            />
            <div className="flex items-center justify-between">
              <span className="text-xs text-muted-foreground">
                API wiring in F4
              </span>
              <Button disabled>
                <ShieldCheck className="mr-2 h-4 w-4" />
                Check article
              </Button>
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {/* Empty state / skeleton preview */}
      <motion.section
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.5, delay: 0.2 }}
        className="grid gap-4 sm:grid-cols-2"
      >
        <Card className="glass border-border/60">
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">
              Empty state (F2)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col items-center justify-center gap-3 py-8 text-center">
              <div className="rounded-full bg-muted p-4">
                <FileSearch className="h-8 w-8 text-muted-foreground" />
              </div>
              <p className="text-sm text-muted-foreground">
                No verdict yet. Submit an article to see the result.
              </p>
            </div>
          </CardContent>
        </Card>

        <Card className="glass border-border/60">
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">
              Loading skeleton (F2)
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Skeleton className="h-4 w-3/4" />
            <Skeleton className="h-4 w-1/2" />
            <Skeleton className="h-24 w-full" />
            <Skeleton className="h-4 w-2/3" />
          </CardContent>
        </Card>
      </motion.section>
    </div>
  );
}
