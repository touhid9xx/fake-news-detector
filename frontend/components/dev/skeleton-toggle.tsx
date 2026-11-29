"use client";

import { Eye, EyeOff } from "lucide-react";

import { Button } from "@/components/ui/button";
import { useUiStore } from "@/lib/stores/ui-store";

export function SkeletonToggle() {
  const showSkeletonPreview = useUiStore((s) => s.showSkeletonPreview);
  const toggle = useUiStore((s) => s.toggleSkeletonPreview);

  return (
    <Button
      type="button"
      variant="outline"
      size="sm"
      onClick={toggle}
      className="text-xs"
    >
      {showSkeletonPreview ? (
        <>
          <EyeOff className="mr-2 h-3.5 w-3.5" />
          Hide skeleton preview
        </>
      ) : (
        <>
          <Eye className="mr-2 h-3.5 w-3.5" />
          Preview loading skeleton
        </>
      )}
    </Button>
  );
}
