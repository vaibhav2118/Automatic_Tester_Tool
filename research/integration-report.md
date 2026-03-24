# TestGenie: Open-Source Agent & Automation Integration Report

This report evaluates 5 candidate open-source repositories to enhance TestGenie's browser automation, interaction realism, and reporting capabilities.

## Candidate Evaluation

### 1. ghost-cursor-playwright

- **Summary**: A specialized library that generates human-like mouse movements (Bezier curves, overshooting, inertia) for Playwright.
- **Metadata**:
  - URL: https://github.com/bn-l/ghost-cursor-play
  - License: MIT
  - Language: TypeScript/JavaScript
  - Maturity: Active, adapts the popular `ghost-cursor` library.
- **Suitability (5/5)**: Directly improves the "Mimetic Cursor" feature in TestGenie.
- **Blockers**: None.

### 2. SeleniumBase

- **Summary**: A comprehensive Python framework for web automation that includes a built-in Recorder, Case Plans, and visual "Guided Tours".
- **Metadata**:
  - URL: https://github.com/seleniumbase/SeleniumBase
  - License: MIT
  - Language: Python
  - Maturity: Very High (5k+ stars, daily updates).
- **Suitability (5/5)**: Provides the "recorder-to-script" and "test-case generation" capabilities in Python, matching our backend.
- **Blockers**: Large dependency tree.

### 3. Crawlee

- **Summary**: The industry-standard web scraping and crawling library for Node.js.
- **Metadata**:
  - URL: https://github.com/apify/crawlee
  - License: Apache 2.0
  - Language: TypeScript
  - Maturity: Very High (10k+ stars).
- **Suitability (4/5)**: Excellent for the "Exploration Engine" and broken link detection.
- **Blockers**: Node.js based (requires bridge if integrated into Python core).

### 4. Dakka

- **Summary**: A browser extension that records user journeys and exports them to Playwright, Cypress, or Puppeteer.
- **Metadata**:
  - URL: https://github.com/getdakka/dakka
  - License: Apache 2.0
  - Language: JavaScript (Extension)
  - Maturity: Moderate.
- **Suitability (4/5)**: Solves the "Manual Session -> Script" requirement.
- **Blockers**: Chromium-only extension.

### 5. jsreport

- **Summary**: A powerful reporting platform that converts HTML/CSS to PDF/Excel with advanced templating.
- **Metadata**:
  - URL: https://github.com/jsreport/jsreport
  - License: MIT (Free version available)
  - Language: Node.js
  - Maturity: Professional / Enterpise grade.
- **Suitability (3/5)**: Matches the "Premium Reporting" goal but might be overkill.
- **Blockers**: Complex setup as a service.

---

## POC Selection

1. **ghost-cursor-playwright**: To replace our basic `bezier_move` with industry-grade mouse motion.
2. **SeleniumBase (Recorder)**: To demonstrate Python-based script generation from actions.

---

## Licensing & Risk Notes

- **GPL Risk**: None identified in selected candidates.
- **Native Deps**: SeleniumBase requires driver management (handled internally by the lib).
