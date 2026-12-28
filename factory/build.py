from __future__ import annotations

import csv
import html
import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"

PRODUCTS = [
    {"slug":"small-business-dashboard","title":"Small Business Operations Dashboard","category":"Business","eyebrow":"PLAN • TRACK • GROW","description":"A practical weekly operating system for solo founders: sales pipeline, cash overview, priorities, and weekly review.","accent":"#d9efdf","files":{
        "sales-pipeline.csv":[["Lead","Company","Source","Potential value","Stage","Next action","Follow-up date","Owner"],["Example lead","Northstar Studio","Referral","850","Discovery","Send discovery questions","2027-01-05","You"],["Example lead","Moss & Co","Website","1200","Proposal","Prepare tailored proposal","2027-01-07","You"]],
        "weekly-priorities.csv":[["Week of","Priority","Why it matters","Next step","Due date","Status"],["2027-01-04","Improve onboarding","Reduce setup friction","Review first 3 client journeys","2027-01-08","Not started"],["2027-01-04","Follow up warm leads","Keep pipeline moving","Send personal follow-up","2027-01-06","Not started"]],
        "weekly-review.md":"# Weekly founder review\n\n## Wins\n- What moved forward?\n- Which customer problem did I learn more about?\n\n## Numbers to review\n- Revenue received:\n- Outstanding invoices:\n- Qualified leads:\n- Conversion notes:\n\n## Next week\nChoose no more than three priorities. Give each one a clear next action and a realistic due date.\n"},"tags":["small business","startup","operations","spreadsheet"]},
    {"slug":"personal-finance-planner","title":"Personal Finance & Savings Planner","category":"Finance & Productivity","eyebrow":"MAKE MONEY FEEL CLEARER","description":"A calm, editable monthly money-planning pack with budget categories, savings goals, and a guided review.","accent":"#e7e2fb","files":{
        "monthly-budget.csv":[["Month","Type","Category","Planned","Actual","Difference","Notes"],["2027-01","Income","Primary income","3000","3000","=E2-D2","Replace sample values"],["2027-01","Expense","Housing","950","950","=D3-E3",""],["2027-01","Expense","Groceries","320","295","=D4-E4",""],["2027-01","Savings","Emergency fund","250","250","=E5-D5",""]],
        "savings-goals.csv":[["Goal","Target amount","Current amount","Target date","Next small step"],["Emergency fund","3000","500","2027-12-31","Set an automatic monthly transfer"],["Travel fund","1200","150","2027-08-01","Compare expected trip costs"]],
        "monthly-money-review.md":"# Monthly money check-in\n\n1. What felt predictable this month?\n2. Which expense surprised me, and why?\n3. Did I make progress on a savings goal?\n4. What is one realistic adjustment for next month?\n\nUse this as an organization tool, not investment, tax, or financial advice. Verify formulas and currency settings in your spreadsheet app.\n"},"tags":["budget","savings","personal finance","planner"]},
    {"slug":"creator-content-studio","title":"Creator Content Studio","category":"Creator & Marketing","eyebrow":"FROM IDEA TO PUBLISHED","description":"A four-week content planning system with reusable hooks, campaign tracking, and repurposing prompts for creators.","accent":"#fce5d7","files":{
        "content-calendar.csv":[["Publish date","Platform","Content pillar","Format","Working title","Opening hook","Call to action","Status","Result / learning"],["2027-01-04","Instagram","Education","Carousel","3 mistakes beginners make","If you are starting out, avoid these three traps…","Save for later","Idea",""],["2027-01-06","TikTok","Behind the scenes","Short video","How I make one product","Here is the process behind the finished result…","Follow for more","Idea",""],["2027-01-08","Newsletter","Story","Email","A lesson from this week","I used to think… until…","Reply with your experience","Idea",""]],
        "repurposing-prompts.md":"# One idea, five formats\n\nStart with one useful idea. Adapt it rather than copy-pasting it.\n\n- Short video: demonstrate one step in under a minute.\n- Carousel: break the idea into 5–7 clear steps.\n- Newsletter: add context, a story, and a practical takeaway.\n- Blog: answer the question comprehensively with examples.\n- Community post: ask a specific, respectful discussion question.\n\n## Quality check\n- Is the claim accurate and supportable?\n- Does the opening match the content?\n- Is the call to action relevant?\n- Have permissions and attribution been checked?\n"},"tags":["content calendar","social media","creator","marketing"]},
    {"slug":"freelance-client-kit","title":"Freelance Client Experience Kit","category":"Small Business","eyebrow":"A BETTER CLIENT JOURNEY","description":"A polished client intake, project kickoff, feedback log, and handover toolkit for independent service providers.","accent":"#dcecf7","files":{
        "client-intake.csv":[["Field","Client response"],["Business / organization",""],["Main contact and role",""],["Project goal",""],["Target audience",""],["Deliverables requested",""],["Success criteria",""],["Existing brand assets",""],["Constraints / dependencies",""],["Approval contact",""]],
        "project-tracker.csv":[["Task","Owner","Start","Due","Status","Dependency / notes"],["Kickoff and discovery","Both","","","Not started","Confirm scope and goals"],["First draft","Freelancer","","","Not started","Use approved brief"],["Client review","Client","","","Not started","Consolidate feedback"],["Final delivery","Freelancer","","","Not started","Confirm file formats"]],
        "feedback-log.csv":[["Date","Deliverable","Feedback","Priority","Agreed action","Resolved"],["","First draft","Example: clarify section two","Medium","Revise wording","No"]],
        "handover-checklist.md":"# Project handover\n\n- [ ] Confirm all agreed deliverables are included\n- [ ] Check filenames, links, and file permissions\n- [ ] Include concise usage notes\n- [ ] Confirm ownership and license terms in the signed agreement\n- [ ] Share final invoice if applicable\n- [ ] Request feedback or testimonial only with permission\n\nAdapt this pack to your contract and local requirements; it is not legal advice.\n"},"tags":["freelance","client onboarding","project management","business"]},
    {"slug":"study-smart-planner","title":"Study Smart Semester Planner","category":"Education","eyebrow":"STUDY WITH A PLAN","description":"A semester overview, assignment tracker, focused study log, and reflection prompts for independent learners.","accent":"#f9edc9","files":{
        "semester-map.csv":[["Course","Key outcome","Study hours per week","Assessment date","Important resources"],["Course A","Understand core concepts","4","2027-02-15","Add links / book details"],["Course B","Complete practical exercises","3","2027-02-22","Add links / book details"]],
        "assignment-tracker.csv":[["Course","Assignment","Due date","Priority","Estimated hours","Status","Next action"],["Course A","Research summary","2027-01-20","High","3","Not started","Read brief and collect sources"],["Course B","Practice set 1","2027-01-24","Medium","2","Not started","Complete questions 1–5"]],
        "study-session-log.csv":[["Date","Subject","Goal","Focus minutes","What I learned","Next session"],["2027-01-04","Course A","Review chapter 1","40","Summarize key terms","Practice recall questions"]],
        "weekly-reflection.md":"# Weekly learning reflection\n\n- What can I explain without looking at my notes?\n- Which topic needs another example?\n- Did I practice retrieval, not just reread?\n- What is the smallest useful next step?\n\nPlan realistic sessions and include breaks. Adapt dates to your actual course schedule.\n"},"tags":["student planner","study tracker","education","semester"]},
    {"slug":"brand-social-kit","title":"Brand & Social Launch Kit","category":"Creative & Branding","eyebrow":"BUILD A CONSISTENT PRESENCE","description":"A lightweight brand direction worksheet, asset inventory, and launch checklist for a new creator or small brand.","accent":"#f4dce9","files":{
        "brand-foundations.md":"# Brand foundations\n\n## Purpose\nWhat do you help people do, make, or understand?\n\n## Audience\nDescribe the people you serve and the problem they are trying to solve.\n\n## Personality\nChoose three attributes and explain how each should appear in writing and visuals.\n\n## Message\nWrite one plain-language promise. Avoid claims you cannot substantiate.\n\n## Visual direction\n- Primary color and accessible contrast:\n- Supporting colors:\n- Heading typeface:\n- Body typeface:\n- Image / illustration direction:\n",
        "asset-inventory.csv":[["Asset","Purpose","Format","Location","Owner / license","Status"],["Logo","Primary identity","SVG / PNG","Add link","Confirm rights","Needed"],["Profile image","Social profiles","PNG / JPG","Add link","Confirm rights","Needed"],["Brand colors","Visual consistency","HEX values","Add values","Original selection","Draft"],["Typography","Readable hierarchy","Font names","Add source","Check license","Draft"]],
        "launch-checklist.md":"# Brand launch checklist\n\n- [ ] Confirm audience and core message\n- [ ] Check logo readability at small sizes\n- [ ] Verify color contrast and text legibility\n- [ ] Prepare profile and banner assets\n- [ ] Write a clear bio and contact route\n- [ ] Check licenses for fonts, images, and icons\n- [ ] Preview on mobile and desktop\n- [ ] Publish a useful introductory post\n"},"tags":["brand kit","creative business","social media","identity"]},
    {"slug":"developer-project-kit","title":"Developer Project Launch Kit","category":"Developer Tools","eyebrow":"SHIP WITH LESS FRICTION","description":"Reusable project planning, issue triage, release notes, and README templates for indie developers and small teams.","accent":"#dce8e6","files":{
        "project-brief.md":"# Project brief\n\n## Problem\nWhat user problem are we solving?\n\n## Scope\n### In scope\n- \n### Out of scope\n- \n\n## Success signals\nDefine observable outcomes, not vanity metrics.\n\n## Risks and assumptions\n- \n\n## First milestone\nName the smallest useful release and its acceptance criteria.\n",
        "issue-triage.csv":[["Issue","Type","Impact","Reproducibility","Priority","Owner","Next action","Status"],["Example: onboarding link broken","Bug","High","Always","P1","","Reproduce and add regression test","Open"],["Example: add export option","Feature","Medium","N/A","P3","","Validate user need","Backlog"]],
        "release-notes-template.md":"# Release [version] — [date]\n\n## Highlights\n- \n\n## Improvements\n- \n\n## Fixes\n- \n\n## Breaking changes\n- \n\n## Upgrade notes\n- \n\nKeep notes user-focused. Mention known limitations and migration steps clearly.\n",
        "readme-template.md":"# Project name\n\nOne-sentence description of the problem this project solves.\n\n## Quick start\nList prerequisites and verified setup steps.\n\n## Usage\nShow a minimal, tested example.\n\n## Configuration\nDocument environment variables without publishing secrets.\n\n## Contributing\nExplain how to report issues and propose changes.\n\n## License\nState the actual license and ownership terms.\n"},"tags":["developer","project management","README","release notes"]},
    {"slug":"home-organization-planner","title":"Home & Life Organization Planner","category":"Lifestyle & Planning","eyebrow":"MAKE SPACE FOR WHAT MATTERS","description":"A flexible home reset, meal planning, recurring tasks, and household inventory pack for everyday organization.","accent":"#e5ebd8","files":{
        "weekly-home-reset.csv":[["Area","Task","Frequency","Estimated minutes","Assigned to","Done"],["Kitchen","Clear counters and wipe surfaces","Weekly","20","","No"],["Living space","Reset shared surfaces","Weekly","15","","No"],["Laundry","Wash and put away one load","As needed","45","","No"],["Admin","Review calendar and household needs","Weekly","15","","No"]],
        "meal-planner.csv":[["Day","Meal","Main ingredients","Prep notes","Shopping needed"],["Monday","","","",""],["Tuesday","","","",""],["Wednesday","","","",""],["Thursday","","","",""],["Friday","","","",""],["Saturday","","","",""],["Sunday","","","",""]],
        "home-inventory.csv":[["Item","Room","Quantity","Purchase date","Warranty / notes"],["Example: smoke alarm","Hallway","1","","Check manufacturer guidance"]],
        "weekly-reset-guide.md":"# A gentle weekly reset\n\n1. Pick a realistic time window.\n2. Choose the three areas that would make the biggest difference.\n3. Prepare supplies before starting.\n4. Delegate tasks clearly where possible.\n5. Stop when the planned time ends; perfection is not the goal.\n"},"tags":["home planner","meal planner","household","organization"]},
]

from factory.creative_catalog import EXTRA_PRODUCTS
from factory.packaging import create_preview_svg, create_promo_copy

PRODUCTS.extend(EXTRA_PRODUCTS)

def write_csv(path: Path, rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        csv.writer(handle).writerows(rows)

def cover_svg(product: dict) -> str:
    title = html.escape(product["title"])
    category = html.escape(product["category"].upper())
    accent = product["accent"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 760"><rect width="1200" height="760" rx="36" fill="{accent}"/><circle cx="1030" cy="110" r="210" fill="#ffffff" opacity=".38"/><circle cx="1080" cy="650" r="260" fill="#ffffff" opacity=".28"/><rect x="72" y="70" width="1056" height="620" rx="28" fill="#fff" opacity=".82"/><text x="125" y="165" font-family="Arial,sans-serif" font-size="24" letter-spacing="5" fill="#58616b">{category}</text><text x="125" y="290" font-family="Arial,sans-serif" font-size="62" font-weight="700" fill="#17212b">{title[:32]}</text><text x="125" y="365" font-family="Arial,sans-serif" font-size="30" fill="#58616b">A practical digital toolkit</text><rect x="125" y="445" width="420" height="145" rx="18" fill="{accent}"/><path d="M160 535h340M160 500h210M160 565h275" stroke="#34414b" stroke-width="10" stroke-linecap="round" opacity=".55"/><rect x="600" y="445" width="430" height="145" rx="18" fill="#f5f6f7"/><path d="M645 555l70-55 70 25 80-85 100 55" fill="none" stroke="#596a77" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>'''

def product_page(product: dict) -> str:
    title, category, desc = map(html.escape, (product["title"], product["category"], product["description"]))
    files = "".join(f"<li>{html.escape(name)}</li>" for name in product["files"])
    tags = " · ".join(product["tags"])
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | Digital Toolkit</title><style>
:root{{--ink:#18232d;--muted:#63717d;--paper:#fbfaf7;--line:#e6e8e8}}*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 Inter,ui-sans-serif,system-ui,sans-serif}}main{{max-width:980px;margin:0 auto;padding:42px 24px 80px}}a{{color:inherit}}.back{{text-decoration:none;color:var(--muted)}}.hero{{margin-top:28px;background:{product["accent"]};padding:clamp(28px,6vw,68px);border-radius:28px}}.eyebrow{{font-size:12px;letter-spacing:3px;font-weight:800}}h1{{font-size:clamp(36px,6vw,62px);line-height:1.05;max-width:760px;margin:20px 0}}.sub{{font-size:19px;max-width:680px;color:#46535d}}section{{background:white;border:1px solid var(--line);border-radius:20px;padding:28px;margin-top:22px}}h2{{margin-top:0}}li{{padding:5px 0}}.tags{{color:var(--muted);font-size:14px}}.fine{{font-size:13px;color:var(--muted)}}</style><body><main><a class="back" href="../index.html">← All products</a><header class="hero"><div class="eyebrow">{category.upper()}</div><h1>{title}</h1><p class="sub">{desc}</p></header><section><h2>What’s included</h2><ul>{files}</ul></section><section><h2>Make it yours</h2><p>Replace sample entries, check formulas and dates, and adapt the wording and visual identity to your workflow before use.</p><p class="tags">Suggested tags: {html.escape(tags)}</p></section><p class="fine">Digital download starter pack. No outcomes or earnings are guaranteed. Review all contents and applicable licenses before resale or redistribution.</p></main></body></html>'''

def catalog_page(catalog: list[dict]) -> str:
    cards = []
    for p in catalog:
        cards.append(f'''<a class="card" href="{p["slug"]}/index.html"><img src="{p["slug"]}/cover.svg" alt="Cover for {html.escape(p["title"])}"><div class="inside"><span>{html.escape(p["category"])}</span><h2>{html.escape(p["title"])}</h2><p>{html.escape(p["description"])}</p><b>Explore toolkit →</b></div></a>''')
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Studio North — Digital Toolkit Library</title><style>
*{box-sizing:border-box}body{margin:0;background:#f7f7f4;color:#18232d;font:16px/1.6 Inter,ui-sans-serif,system-ui,sans-serif}.wrap{max-width:1180px;margin:auto;padding:34px 24px 80px}.top{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #dedfda;padding-bottom:18px}.brand{font-weight:850;letter-spacing:1px}.pill{font-size:12px;border:1px solid #cdd2ce;border-radius:99px;padding:6px 12px}.hero{padding:76px 0 52px;max-width:760px}.eyebrow{letter-spacing:3px;font-size:12px;font-weight:800;color:#63717d}.hero h1{font-size:clamp(42px,7vw,76px);line-height:1.02;letter-spacing:-3px;margin:18px 0}.hero p{font-size:19px;color:#596771}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px}.card{display:block;text-decoration:none;color:inherit;background:white;border:1px solid #e4e5e1;border-radius:20px;overflow:hidden;transition:transform .2s,box-shadow .2s}.card:hover{transform:translateY(-4px);box-shadow:0 14px 35px #18232d12}.card img{display:block;width:100%;aspect-ratio:1.58;object-fit:cover}.inside{padding:20px}.inside span{font-size:12px;color:#64717b;text-transform:uppercase;letter-spacing:1.3px}.inside h2{font-size:21px;line-height:1.2;margin:10px 0}.inside p{font-size:14px;color:#64717b;min-height:68px}.inside b{font-size:14px}.foot{margin-top:48px;color:#6b747a;font-size:13px}</style><body><main class="wrap"><div class="top"><div class="brand">STUDIO NORTH / DIGITAL LIBRARY</div><div class="pill">EDITABLE TOOLKITS</div></div><header class="hero"><div class="eyebrow">THOUGHTFUL TOOLS FOR EVERYDAY WORK</div><h1>Make room for your next good idea.</h1><p>A growing collection of practical planners, business systems, creator resources, learning tools, and developer templates.</p></header><section class="grid">''' + "".join(cards) + '''</section><footer class="foot">Original starter templates · Customize and review before publication · No earnings or results guaranteed</footer></main></body></html>'''

def build(output: Path = DIST) -> Path:
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    catalog = []
    for product in PRODUCTS:
        folder = output / product["slug"]
        folder.mkdir()
        (folder / "cover.svg").write_text(cover_svg(product), encoding="utf-8")
        (folder / "preview.svg").write_text(create_preview_svg(product), encoding="utf-8")
        (folder / "product-promo.md").write_text(create_promo_copy(product), encoding="utf-8")
        (folder / "index.html").write_text(product_page(product), encoding="utf-8")
        (folder / "README.md").write_text(f"# {product['title']}\n\n{product['description']}\n\nCategory: {product['category']}\n\nCustomize sample entries, verify formulas and dates, and proofread before publication. Check licenses for any assets you add.\n", encoding="utf-8")
        for filename, content in product["files"].items():
            path = folder / filename
            if filename.endswith(".csv"):
                write_csv(path, content)
            else:
                path.write_text(content, encoding="utf-8")
        catalog.append({key: product[key] for key in ("slug", "title", "category", "description", "tags")})
    (output / "catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    (output / "index.html").write_text(catalog_page(catalog), encoding="utf-8")
    listings = ["# Seller listing drafts", "", "Review and adapt each listing to the marketplace rules. Do not claim features that are not included.", ""]
    for p in PRODUCTS:
        listings += [f"## {p['title']}", "", f"**Category:** {p['category']}", "", p["description"], "", f"**Suggested tags:** {', '.join(p['tags'])}", "", "**What buyers receive:** See the product folder for the exact file list. Customize screenshots and confirm all files open correctly before publishing.", ""]
    (output / "SELLER-LISTINGS.md").write_text("\n".join(listings), encoding="utf-8")
    (output / "QUALITY-CHECKLIST.md").write_text("# Pre-publication quality checklist\n\n- [ ] Open every file in its intended application\n- [ ] Replace or clearly label every sample entry\n- [ ] Verify spreadsheet formulas and date formats\n- [ ] Proofread all copy and check accessibility / contrast\n- [ ] Confirm all images, fonts, and icons have suitable commercial licenses\n- [ ] Create real screenshots from the final files\n- [ ] Confirm the marketplace permits the product and delivery format\n- [ ] Set accurate product description, price, refund terms, and support contact\n", encoding="utf-8")
    bundle = output / "digital-products-bundle.zip"
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(output.rglob("*")):
            if file.is_file() and file != bundle:
                archive.write(file, file.relative_to(output))
    return bundle

if __name__ == "__main__":
    print(f"Created bundle: {build()}")
