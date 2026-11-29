export const queryKeys = {
  check: {
    all: ["check"] as const,
    detail: (taskId: string) => ["check", taskId] as const,
  },
} as const;
