export function run_sonarjs(): void {
  console.log("TypeScript Tool Trigger: sonarjs");
}
if (process.argv[1]?.includes("run_sonarjs.ts")) run_sonarjs();
