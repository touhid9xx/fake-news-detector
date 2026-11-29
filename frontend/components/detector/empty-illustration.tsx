"use client";

import { motion } from "framer-motion";
import { FileSearch } from "lucide-react";

export function EmptyIllustration() {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.35, ease: "easeOut" }}
      className="flex flex-col items-center justify-center gap-3 py-12 text-center"
    >
      <div className="relative">
        <div className="absolute inset-0 rounded-full bg-primary/20 blur-2xl" />
        <div className="relative rounded-full bg-muted p-5">
          <FileSearch className="h-10 w-10 text-muted-foreground" />
        </div>
      </div>
      <p className="max-w-xs text-sm text-muted-foreground">
        No verdict yet. Paste an article on the left and submit to see the
        result here.
      </p>
    </motion.div>
  );
}
