# Digital Product Studio

An offline-first digital product generator. It creates **8 editable starter toolkits** across business, finance/productivity, creator marketing, education, creative branding, developer tools, and home organization.

## Product range
- Small Business Operations Dashboard
- Personal Finance & Savings Planner
- Creator Content Studio
- Freelance Client Experience Kit
- Study Smart Semester Planner
- Brand & Social Launch Kit
- Developer Project Launch Kit
- Home & Life Organization Planner

Each product includes relevant editable CSV and/or Markdown source files, a coordinated SVG cover, and a styled product preview page. The generated library includes a visual catalog, seller-listing drafts, a quality checklist, and a ZIP bundle.

## Build locally
```bash
python -m unittest discover -s tests -v
python -m factory.build
```
Output is written to `dist/`. Open `dist/index.html` to browse the catalog.

## GitHub Actions
Go to **Actions → Build digital products → Run workflow**. A successful run uploads the `dist/` folder as the `digital-products-bundle` artifact.

## Important limitations
This project generates structured starter products with Python's standard library. It does not use a paid AI service, generate original AI illustrations, upload products to marketplaces, or process PayPal payments. Marketplace publication and payment setup remain manual and depend on the seller platform and country eligibility. GitHub Actions and artifact storage are subject to GitHub plan limits.

These are product foundations, not guaranteed bestsellers or finished bespoke designs. Review every file, test spreadsheet formulas in your chosen app, replace examples, proofread, and verify all added assets' commercial licenses before listing. Do not market unimplemented features.
