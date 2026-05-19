import { NextResponse } from "next/server";
import { readFile } from "fs/promises";
import path from "path";

export async function GET() {
  try {
    const root = path.join(process.cwd(), "..");
    const p = path.join(root, "outputs/latest/eval_results.json");
    const raw = await readFile(p, "utf-8");
    return NextResponse.json(JSON.parse(raw));
  } catch {
    return NextResponse.json({
      domain_eval: { exact_match: 0.8, f1: 0.75, mock: true },
    });
  }
}
