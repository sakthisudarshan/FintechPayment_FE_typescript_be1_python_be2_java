export function run_knip(): void {
  console.log("TypeScript Tool Trigger: knip");
}
if (process.argv[1]?.includes("run_knip.ts")) run_knip();
