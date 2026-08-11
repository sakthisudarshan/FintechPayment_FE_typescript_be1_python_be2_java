export function run_lizard(): void {
  console.log("TypeScript Tool Trigger: lizard");
}
if (process.argv[1]?.includes("run_lizard.ts")) run_lizard();
