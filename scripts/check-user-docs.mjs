import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const MAX_ASSET_BYTES = 500 * 1024;
const ROOT_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const GUIDE_DIR = path.join(ROOT_DIR, "docs", "user-guide");
const DE_DIR = path.join(GUIDE_DIR, "de");
const EN_DIR = path.join(GUIDE_DIR, "en");
const ASSETS_DIR = path.join(GUIDE_DIR, "assets");

function listMarkdownFiles(dir) {
  if (!fs.existsSync(dir)) {
    return [];
  }
  return fs
    .readdirSync(dir, { withFileTypes: true })
    .filter((entry) => entry.isFile() && entry.name.endsWith(".md"))
    .map((entry) => entry.name)
    .sort();
}

function collectMarkdownFilesRecursive(dir) {
  const results = [];
  if (!fs.existsSync(dir)) {
    return results;
  }
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      results.push(...collectMarkdownFilesRecursive(full));
    } else if (entry.isFile() && entry.name.endsWith(".md")) {
      results.push(full);
    }
  }
  return results.sort();
}

function stripFencedCodeBlocks(content) {
  const lines = content.split(/\r?\n/);
  const kept = [];
  let inFence = false;
  let fenceMarker = "";
  for (const line of lines) {
    const match = line.match(/^\s*(`{3,}|~{3,})/);
    if (match) {
      const marker = match[1][0];
      if (!inFence) {
        inFence = true;
        fenceMarker = marker;
        kept.push("");
        continue;
      }
      if (marker === fenceMarker) {
        inFence = false;
        fenceMarker = "";
        kept.push("");
        continue;
      }
    }
    kept.push(inFence ? "" : line);
  }
  return kept.join("\n");
}

function extractHeadingLevels(content) {
  const cleaned = stripFencedCodeBlocks(content);
  const levels = [];
  for (const line of cleaned.split("\n")) {
    const match = line.match(/^(#{1,6})\s+\S/);
    if (match) {
      levels.push(match[1].length);
    }
  }
  return levels;
}

function extractRelativeTargets(content) {
  const cleaned = stripFencedCodeBlocks(content).replace(/`[^`\n]+`/g, "");
  const targets = [];
  const regex = /(!?)\[[^\]]*\]\(([^)]+)\)/g;
  let match;
  while ((match = regex.exec(cleaned)) !== null) {
    const isImage = match[1] === "!";
    let raw = match[2].trim();
    if (raw.startsWith("<") && raw.endsWith(">")) {
      raw = raw.slice(1, -1).trim();
    }
    const spaceIndex = raw.search(/\s/);
    if (spaceIndex !== -1) {
      raw = raw.slice(0, spaceIndex);
    }
    if (
      !raw ||
      raw.startsWith("#") ||
      raw.startsWith("http://") ||
      raw.startsWith("https://") ||
      raw.startsWith("mailto:")
    ) {
      continue;
    }
    const withoutFragment = raw.split("#")[0].split("?")[0];
    if (!withoutFragment) {
      continue;
    }
    targets.push({ isImage, target: withoutFragment });
  }
  return targets;
}

function relFromRoot(fullPath) {
  return path.relative(ROOT_DIR, fullPath).split(path.sep).join("/");
}

function run() {
  const errors = [];

  for (const requiredDir of [GUIDE_DIR, DE_DIR, EN_DIR]) {
    if (!fs.existsSync(requiredDir)) {
      errors.push(`Missing required directory: ${relFromRoot(requiredDir)}`);
    }
  }

  const deFiles = listMarkdownFiles(DE_DIR);
  const enFiles = listMarkdownFiles(EN_DIR);
  const deSet = new Set(deFiles);
  const enSet = new Set(enFiles);

  if (deFiles.length === 0) {
    errors.push("No Markdown files found in docs/user-guide/de/");
  }
  if (enFiles.length === 0) {
    errors.push("No Markdown files found in docs/user-guide/en/");
  }

  for (const file of deFiles) {
    if (!enSet.has(file)) {
      errors.push(`Missing English counterpart for docs/user-guide/de/${file}`);
    }
  }
  for (const file of enFiles) {
    if (!deSet.has(file)) {
      errors.push(`Missing German counterpart for docs/user-guide/en/${file}`);
    }
  }

  for (const file of deFiles) {
    if (!enSet.has(file)) {
      continue;
    }
    const deLevels = extractHeadingLevels(fs.readFileSync(path.join(DE_DIR, file), "utf8"));
    const enLevels = extractHeadingLevels(fs.readFileSync(path.join(EN_DIR, file), "utf8"));
    if (deLevels.length !== enLevels.length || deLevels.some((level, index) => level !== enLevels[index])) {
      errors.push(
        `Heading structure mismatch for ${file}: de=[${deLevels.join(",")}] vs en=[${enLevels.join(",")}]`
      );
    }
  }

  const referencedAssets = new Set();
  const allMarkdownFiles = collectMarkdownFilesRecursive(GUIDE_DIR);

  for (const mdFile of allMarkdownFiles) {
    const content = fs.readFileSync(mdFile, "utf8");
    const targets = extractRelativeTargets(content);
    for (const { isImage, target } of targets) {
      const resolved = path.resolve(path.dirname(mdFile), target);
      if (!fs.existsSync(resolved)) {
        errors.push(
          `Broken ${isImage ? "image" : "link"} in ${relFromRoot(mdFile)}: "${target}" does not exist`
        );
        continue;
      }
      if (isImage && resolved.startsWith(ASSETS_DIR + path.sep)) {
        referencedAssets.add(resolved);
      }
    }
  }

  if (fs.existsSync(ASSETS_DIR)) {
    for (const entry of fs.readdirSync(ASSETS_DIR, { withFileTypes: true })) {
      const full = path.join(ASSETS_DIR, entry.name);
      if (entry.isDirectory()) {
        errors.push(
          `Unexpected subdirectory in docs/user-guide/assets/: ${relFromRoot(full)} (screenshots are English-only and stored directly in docs/user-guide/assets/)`
        );
        continue;
      }
      if (!entry.isFile() || entry.name === ".gitkeep") {
        continue;
      }
      const stat = fs.statSync(full);
      if (stat.size > MAX_ASSET_BYTES) {
        errors.push(
          `Asset exceeds ${MAX_ASSET_BYTES} bytes (${stat.size} bytes): ${relFromRoot(full)}`
        );
      }
      if (entry.name.toLowerCase().endsWith(".png") && !referencedAssets.has(full)) {
        errors.push(`Unreferenced screenshot asset: ${relFromRoot(full)}`);
      }
    }
  }

  if (errors.length > 0) {
    for (const error of errors) {
      console.error(`docs:check error: ${error}`);
    }
    process.exit(1);
  }

  console.log(
    `docs:check passed (${deFiles.length} bilingual pages, ${allMarkdownFiles.length} markdown files, ${referencedAssets.size} referenced assets).`
  );
}

run();
