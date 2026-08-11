export function run_dependency_cruiser(): void {
  console.log("TypeScript Tool Trigger: dependency-cruiser");
}
if (process.argv[1]?.includes("run_dependency_cruiser.ts")) run_dependency_cruiser();
