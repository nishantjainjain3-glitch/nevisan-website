/**
 * Lighthouse CI configuration — Core Web Vitals budgets for nevisan.in
 *
 * Run locally:
 *   npm install -g @lhci/cli
 *   npx lhci autorun --config=./lighthouserc.cjs
 *
 * Or via GitHub Actions (see .github/workflows/lighthouse.yml).
 */

const PORT = 3100;
const BASE_URL = `http://localhost:${PORT}`;

// All pages to audit — covers home + key conversion + tea guide URLs
const AUDIT_URLS = [
  `${BASE_URL}/`,
  `${BASE_URL}/bulk/`,
  `${BASE_URL}/journal/`,
  `${BASE_URL}/compare/`,
  `${BASE_URL}/how-to-brew/`,
  `${BASE_URL}/faq/`,
  `${BASE_URL}/locations/`,
  `${BASE_URL}/quiz/`,
  `${BASE_URL}/contact.html`,
  `${BASE_URL}/privacy-policy.html`,
  `${BASE_URL}/terms-of-service.html`,
  `${BASE_URL}/reviews/`,
  `${BASE_URL}/tea/`,
  `${BASE_URL}/tea/for-morning/`,
  `${BASE_URL}/tea/lemongrass-vs-spearmint/`,
];

/** Core Web Vitals budgets — Google's "good" thresholds. */
const LCP_BUDGET_MS = 2500;
const TBT_BUDGET_MS = 200; // INP lab proxy
const CLS_BUDGET = 0.1;

module.exports = {
  ci: {
    collect: {
      startServerCommand: `npx serve --port ${PORT} .`,
      startServerReadyPattern: "Ready",
      startServerReadyTimeout: 120000,
      url: AUDIT_URLS,
      numberOfRuns: 3,
      settings: {
        preset: undefined, // mobile (default)
        onlyCategories: [
          "performance",
          "seo",
          "accessibility",
          "best-practices",
        ],
      },
    },
    assert: {
      aggregationMethod: "median-run",
      assertions: {
        "largest-contentful-paint": ["error", { maxNumericValue: LCP_BUDGET_MS }],
        "cumulative-layout-shift": ["error", { maxNumericValue: CLS_BUDGET }],
        "total-blocking-time": ["error", { maxNumericValue: TBT_BUDGET_MS }],
        "interaction-to-next-paint": ["warn", { maxNumericValue: TBT_BUDGET_MS }],
        "categories:performance": ["error", { minScore: 0.9 }],
        "categories:seo": ["error", { minScore: 0.95 }],
        "categories:accessibility": ["error", { minScore: 0.95 }],
        "categories:best-practices": ["error", { minScore: 0.9 }],
      },
    },
    upload: {
      target: "filesystem",
      outputDir: "./.lighthouseci",
    },
  },
};
