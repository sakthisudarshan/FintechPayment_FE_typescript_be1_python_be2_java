export function run_fast_check(): void {
  console.log("TypeScript Tool Trigger: fast-check");
}
if (process.argv[1]?.includes("run_fast_check.ts")) run_fast_check();
