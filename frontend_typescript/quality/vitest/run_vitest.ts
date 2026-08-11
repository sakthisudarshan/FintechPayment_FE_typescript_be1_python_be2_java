export function run_vitest(): void {
  console.log("TypeScript Tool Trigger: vitest");
}
if (process.argv[1]?.includes("run_vitest.ts")) run_vitest();
