"use client";

import { AlertTriangle, Eye, EyeOff } from "lucide-react";

import { Button } from "@/components/ui/button";
import { useUiStore } from "@/lib/stores/ui-store";

export function SkeletonToggle() {
  const showSkeletonPreview = useUiStore((s) => s.showSkeletonPreview);
  const toggleSkeleton = useUiStore((s) => s.toggleSkeletonPreview);
  const forceError = useUiStore((s) => s.forceError);
  const toggleForceError = useUiStore((s) => s.toggleForceError);

  return (
    <div className="flex gap-2">
      <Button
        type="button"
        variant="outline"
        size="sm"
        onClick={toggleSkeleton}
        className="text-xs"
      >
        {showSkeletonPreview ? (
          <>
            <EyeOff className="mr-2 h-3.5 w-3.5" />
            Hide skeleton
          </>
        ) : (
          <>
            <Eye className="mr-2 h-3.5 w-3.5" />
            Preview skeleton
          </>
        )}
      </Button>
      <Button
        type="button"
        variant={forceError ? "destructive" : "outline"}
        size="sm"
        onClick={toggleForceError}
        className="text-xs"
      >
        <AlertTriangle className="mr-2 h-3.5 w-3.5" />
        {forceError ? "Error mode ON" : "Force error"}
      </Button>
    </div>
  );
}
