export function run_biome(): void {
  console.log("TypeScript Tool Trigger: biome");
}
if (process.argv[1]?.includes("run_biome.ts")) run_biome();
