export function run_grype(): void {
  console.log("TypeScript Tool Trigger: grype");
}
if (process.argv[1]?.includes("run_grype.ts")) run_grype();
