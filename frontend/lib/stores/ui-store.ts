import { create } from "zustand";

interface UiState {
  showSkeletonPreview: boolean;
  toggleSkeletonPreview: () => void;
  forceError: boolean;
  toggleForceError: () => void;
}

export const useUiStore = create<UiState>((set) => ({
  showSkeletonPreview: false,
  toggleSkeletonPreview: () =>
    set((s) => ({ showSkeletonPreview: !s.showSkeletonPreview })),
  forceError: false,
  toggleForceError: () => set((s) => ({ forceError: !s.forceError })),
}));
