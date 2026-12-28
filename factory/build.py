from __future__ import annotations

import csv
import html
import json
import shutil
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"

PRODUCTS = [
    {
        "slug": "personal-budget-planner",
        "title": "Personal Budget Planner",
        "category": "Productivity & Finance",
        "description": "An editable monthly budget workbook starter with income, expense, savings, and review sections.",
        "files": {
            "budget.csv": [
                ["Date", "Type", "Category", "Description", "Planned", "Actual", "Difference"],
                ["2026-01-01", "Income", "Salary", "Example income - replace me", "0", "0", "=F2-E2"],
                ["2026-01-02", "Expense", "Housing", "Example expense - replace me", "0", "0", "=E3-F3"],
            ],
            "monthly-review.md": "# Monthly money review\n\n- What went well?\n- Which category exceeded its plan?\n- What can I adjust next month?\n- Savings goal progress:\n\nReplace all examples with your own figures. This is an organizational template, not financial advice.\n",
        },
    },
    {
        "slug": "habit-tracker",
        "title": "30-Day Habit Tracker",
        "category": "Productivity & Wellness",
        "description": "A simple 30-day habit tracker with daily check-in columns and a reflection guide.",
        "files": {
            "habit-tracker.csv": [["Habit"] + [f"Day {i}" for i in range(1, 31)] + ["Notes"]] + [
                ["Example: read 10 minutes"] + [""] * 30 + ["Replace with your own habit"],
                ["Example: take a short walk"] + [""] * 30 + [""],
            ],
            "reflection.md": "# 30-day reflection\n\n1. Which habit felt easiest to maintain?\n2. What got in the way?\n3. What small adjustment will help next month?\n4. What progress are you proud of?\n",
        },
    },
    {
        "slug": "social-content-calendar",
        "title": "Social Media Content Calendar",
        "category": "Creator & Marketing",
        "description": "A reusable four-week planning calendar for social content, calls to action, and performance notes.",
        "files": {
            "content-calendar.csv": [
                ["Week", "Day", "Platform", "Content pillar", "Post idea", "Hook", "Call to action", "Status", "Performance notes"],
                ["1", "Monday", "Choose platform", "Education", "Answer one common customer question", "A practical tip your audience can use today", "Save this post", "Idea", ""],
                ["1", "Wednesday", "Choose platform", "Behind the scenes", "Show how a product is made", "A look at the process", "Ask a question", "Idea", ""],
                ["1", "Friday", "Choose platform", "Product", "Explain one product benefit with an honest example", "A problem this product helps organize", "Learn more", "Idea", ""],
            ],
            "planning-guide.md": "# Content planning guide\n\nChoose a clear audience, rotate educational, community, and product content, and adapt each idea to the platform. Avoid unsupported claims, copied work, and engagement bait. Track results and revise the next cycle.\n",
        },
    },
    {
        "slug": "client-onboarding-kit",
        "title": "Freelance Client Onboarding Kit",
        "category": "Small Business",
        "description": "A practical client intake questionnaire, onboarding checklist, and project kickoff guide for freelancers.",
        "files": {
            "client-questionnaire.md": "# Client intake questionnaire\n\n- Client / organization:\n- Main contact:\n- Project goal:\n- Intended audience:\n- Deliverables requested:\n- Preferred communication channel:\n- Target milestones:\n- Required brand assets / access:\n- Approval contact:\n- Questions or constraints:\n",
            "onboarding-checklist.md": "# Client onboarding checklist\n\n- [ ] Confirm project scope and deliverables\n- [ ] Agree on timeline and milestones\n- [ ] Confirm pricing and payment terms in a separate signed agreement\n- [ ] Collect required materials securely\n- [ ] Confirm communication and feedback process\n- [ ] Schedule kickoff meeting\n- [ ] Record approvals and change requests\n",
            "kickoff-guide.md": "# Project kickoff guide\n\nUse this guide to align on goals, responsibilities, deliverables, timeline, feedback rounds, and what is outside the agreed scope. Adapt it to local laws and your contract. It is not legal advice.\n",
        },
    },
]

def write_csv(path: Path, rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        csv.writer(handle).writerows(rows)

def write_printable_html(folder: Path, title: str, description: str, csv_name: str) -> None:
    safe_title, safe_desc = html.escape(title), html.escape(description)
    body = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{safe_title}</title><style>body{{font:16px/1.6 system-ui,sans-serif;max-width:850px;margin:48px auto;padding:0 20px;color:#20242a}}h1{{font-size:2rem}}.note{{background:#f2f4f7;padding:16px;border-radius:10px}}@media print{{.note{{background:white;border:1px solid #ddd}}}}</style><body><h1>{safe_title}</h1><p>{safe_desc}</p><div class="note"><strong>How to use:</strong> Open the accompanying CSV in a spreadsheet app, replace sample content, and customize the layout before use.</div><h2>Personalize this template</h2><p>Add your name or brand, choose accessible fonts, and verify every field suits your intended audience.</p><p><small>Generated starter template · {date.today().isoformat()}</small></p></body></html>"""
    (folder / "printable-preview.html").write_text(body, encoding="utf-8")

def build(output: Path = DIST) -> Path:
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    catalog = []
    for product in PRODUCTS:
        folder = output / product["slug"]
        folder.mkdir()
        (folder / "README.md").write_text(
            f"# {product['title']}\n\n{product['description']}\n\nCategory: {product['category']}\n\nCustomize and proofread before commercial use.\n",
            encoding="utf-8",
        )
        for filename, content in product["files"].items():
            path = folder / filename
            if filename.endswith(".csv"):
                write_csv(path, content)
            else:
                path.write_text(content, encoding="utf-8")
        csv_files = [name for name in product["files"] if name.endswith(".csv")]
        if csv_files:
            write_printable_html(folder, product["title"], product["description"], csv_files[0])
        catalog.append({key: product[key] for key in ("slug", "title", "category", "description")})
    (output / "catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    (output / "SELLER-LISTINGS.md").write_text(
        "# Seller listing drafts\n\n" + "\n".join(
            f"## {p['title']}\n\n**Category:** {p['category']}\n\n{p['description']}\n\n**Suggested tags:** digital download, editable template, productivity, small business\n"
            for p in PRODUCTS
        ),
        encoding="utf-8",
    )
    bundle = output / "digital-products-bundle.zip"
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(output.rglob("*")):
            if file.is_file() and file != bundle:
                archive.write(file, file.relative_to(output))
    return bundle

if __name__ == "__main__":
    print(f"Created bundle: {build()}")
