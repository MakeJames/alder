import js from "@eslint/js";
import globals from "globals";
import json from "@eslint/json";
import markdown from "@eslint/markdown";
import css from "@eslint/css";
import shell from "@eslint/shell";
import html from "@html-eslint/eslint-plugin";
import { defineConfig, globalIgnores } from "eslint/config";

export default defineConfig([
  globalIgnores(["**/node_modules/**", "**/dist/**", "**/.venv/**", "**/.git/**", "**/.cache/**"]),
  { files: ["**/*.{js,mjs,cjs}"], plugins: { js }, extends: ["js/recommended"], languageOptions: { globals: globals.browser } },
  { files: ["**/*.jsonc"], plugins: { json }, language: "json/jsonc", extends: ["json/recommended"] },
  {
    files: ["**/*.md"],
    plugins: { markdown },
    language: "markdown/commonmark",
    extends: ["markdown/recommended"],
    ignores: [".github/**"],
  },
  { files: ["**/*.sh", "**/*.bash"], plugins: { shell }, language: "shell/bash", extends: ["shell/recommended"] },
  {
    files: ["**/*.css"],
    plugins: { css },
    language: "css/css",
    extends: ["css/recommended"],
    rules: {
      "css/relative-font-units": "error",
        "css/selector-complexity": ["error", { "maxIds": 1, "maxClasses": 3, "maxAttributes": 2, "maxPseudoClasses": 2, "maxTypes": 2, "maxCombinators": 3 }],
    },
  },
  {
    files: ["**/*.html"],
    plugins: { html },
    language: "html/html",
    extends: ["html/recommended"],
    rules: {
      "html/indent": ["error", 2],
      "html/no-duplicate-class": "error",
      "html/no-duplicate-id": "error",
      "html/no-whitespace-only-children": "error",
      "html/no-aria-hidden-on-focusable": "error",
      "html/no-empty-headings": "error",
      "html/no-redundant-role": "error",
      "html/require-content": "error",
      "html/require-img-alt": "error",
      "html/require-input-label": "error",
      "html/no-invalid-role": "error",
      "html/lowercase": "error",
      "html/no-trailing-spaces": "error",
    },
  },
]);
