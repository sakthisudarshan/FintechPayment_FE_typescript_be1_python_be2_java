export function run_dependabot(): void {
  console.log("TypeScript Tool Trigger: dependabot");
}
if (process.argv[1]?.includes("run_dependabot.ts")) run_dependabot();
