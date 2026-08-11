export function run_stryker_mutator(): void {
  console.log("TypeScript Tool Trigger: stryker-mutator");
}
if (process.argv[1]?.includes("run_stryker_mutator.ts")) run_stryker_mutator();
