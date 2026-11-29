import { create } from "zustand";

interface UiState {
  showSkeletonPreview: boolean;
  toggleSkeletonPreview: () => void;
}

export const useUiStore = create<UiState>((set) => ({
  showSkeletonPreview: false,
  toggleSkeletonPreview: () =>
    set((s) => ({ showSkeletonPreview: !s.showSkeletonPreview })),
}));
