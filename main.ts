import { copyFile, mkdir, readFile, stat } from "node:fs/promises";
import path from "node:path";

const PNG_SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);
const MAX_IMAGE_BYTES = 1024 * 1024;
const IMAGE_NAME = "entry.png";

// The script's own directory, from argv[1]: the grader may invoke this
// program from any working directory, so nothing here may depend on
// process.cwd(). process.argv[1] is the path node was asked to run.
function scriptDirectory(): string {
  const entry = process.argv[1];
  if (!entry) {
    throw new Error("cannot locate the entry script (argv[1] is empty)");
  }
  return path.dirname(path.resolve(entry));
}

function outputDirectory(): string {
  return process.env.MAKEFUN_OUTPUT_DIR || "/output";
}

async function main(): Promise<void> {
  const source = path.join(scriptDirectory(), IMAGE_NAME);
  const bytes = await readFile(source);
  if (bytes.length === 0 || bytes.length > MAX_IMAGE_BYTES) {
    throw new Error(
      `entry.png is ${bytes.length} bytes; expected 1..${MAX_IMAGE_BYTES}`,
    );
  }
  if (!bytes.subarray(0, PNG_SIGNATURE.length).equals(PNG_SIGNATURE)) {
    throw new Error("entry.png does not start with the PNG magic bytes");
  }
  const outDir = outputDirectory();
  await mkdir(outDir, { recursive: true });
  const target = path.join(outDir, IMAGE_NAME);
  await copyFile(source, target);
  const written = await stat(target);
  console.log(`wrote ${written.size} bytes to ${target}`);
  // Prove the output is the image, byte for byte: read it back and compare.
  const check = await readFile(target);
  if (!check.equals(bytes)) {
    throw new Error(`output at ${target} differs from ${source}`);
  }
  console.log(`verified ${check.length} bytes, identical to the source`);
}

main().catch((error: unknown) => {
  console.error(error instanceof Error ? error.message : String(error));
  process.exitCode = 1;
});
