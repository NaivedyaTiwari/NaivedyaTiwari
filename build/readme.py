"""Writes ../README.md. The pictures come from build.py; the plain-text section is below."""
import pathlib, re
from html import escape

ROOT = pathlib.Path(__file__).parent.parent
SITE = "https://naivedyatiwari.github.io/"


def pic(name, width="100%", href=None):
    svg = (ROOT / f"assets/{name}-dark.svg").read_text()
    alt = re.search(r'aria-label="([^"]*)"', svg)[1]
    out = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
           f'<img src="assets/{name}-light.svg" width="{width}" alt="{alt}"></picture>')
    return f'<a href="{escape(href)}">{out}</a>' if href else out


rows = [pic("hero", href=SITE), pic("about"), pic("stack"), pic("stats"), pic("career"), pic("projects")]
work = [("churn", "#c1"), ("pricing", "#c2"), ("evals", "#c3"), ("memory", "#c4"), ("worker", "#autonomous"), ("site", "")]
for a, b in zip(work[::2], work[1::2]):
    rows.append("".join(pic("project-" + f, "50%", SITE + h) for f, h in (a, b)))
rows.append(pic("published"))
rows.append("".join(pic("contact-" + f, "25%", h) for f, h in [
    ("portfolio", SITE), ("sahkarmi", "https://sahkarmi.ai"),
    ("linkedin", "https://www.linkedin.com/in/naivedya-tiwari"), ("email", "mailto:naivedya22@gmail.com")]))
rows.append(pic("footer"))

TEXT = """
<details>
<summary><b>Full experience, as text</b></summary>

### Naivedya Tiwari

Product Manager for AI systems and B2B SaaS, based in Bengaluru, India. I work on products where the output is probabilistic and "correct" is a judgment call: deciding what good looks like, then proving whether we have it. Five and a half years across testing, data engineering and product, with an MSc in Business Analytics and a Computer Science degree.

[Portfolio](https://naivedyatiwari.github.io/) · [LinkedIn](https://www.linkedin.com/in/naivedya-tiwari) · [naivedya22@gmail.com](mailto:naivedya22@gmail.com)

### Now

**Building [Sahkarmi](https://sahkarmi.ai)**: AI workers that each do one real job, every day. The first, Hisaab, finds wasted AI spend.

### Experience

**Product Manager, Jeeva AI** · Pune, India (HQ San Francisco) · Jun 2025 to Sep 2026<br>
B2B SaaS agentic AI platform serving 10,000+ paid users across 10+ stakeholder teams.

- Made the case to the CEO for an AI notetaker and an AI inbox, then took both from requirement to launch. Feature adoption grew 35 to 40%.
- Traced a retention problem to failures in the core AI agent and a long onboarding flow. Cut onboarding to a single agentic prompt and drove fixes that reduced reported issues by 45 to 50%.
- Built an LLM evaluation framework covering hallucination rate, latency and context loss, with RAG retrieval validation and LangSmith tracing, and used it as a release gate.
- Owned product-led growth across onboarding, pricing, credits and referrals, with controlled A/B tests. On pricing, acquisition met forecast and unit economics fell short; I reported both.
- Reviewed a shipped memory feature, found users could not correct what it stored about them, and made the case to pull and rebuild it.
- Scoped and delivered seven integrations: Salesforce, HubSpot, Zoho, Airtable, Notion, Coda and Google Sheets.
- Led a 10-person QA function alongside product, after being promoted from QA Engineer within the first month.
- Worked with enterprise customers on escalations, and ran enablement sessions with an 8-person customer success team.
- Introduced structured ticketing, so each requirement could be traced from definition to test.
- Operated SOC 2 change and access controls: production approval gates, change records and access reviews.

**Software Engineer, Carelon Global Solutions** · Bengaluru, India · Sep 2021 to Jul 2023

- Designed high-volume data pipelines in SQL, Python and cloud-native services, improving processing performance by 40%.
- Defined KPIs with business stakeholders and delivered Tableau dashboards.
- Automated recurring data validation and quality checks in Python.
- Wrote T-SQL stored procedures, triggers and tuned queries on SQL Server and Azure SQL Managed Instance.
- Wrote the data flow diagrams and runbooks used by business and technical teams.

**Software Engineer, Dexter Offices** · Bengaluru, India · May 2019 to Jul 2021

- Led the move from manual to automated regression testing with Selenium and JavaScript, cutting regression cycles by 40%.
- Supported UAT across 500+ client deployments in Agile sprints.
- Created test cases, checklists and workflows that cut turnaround time by 30%.
- Ran functional, UI and content validation at 95%+ accuracy against defined standards.

### Education

- **MSc, Business Analytics**, University College Cork, Ireland, 2023 to 2024
- **B.Tech, Computer Science**, SRM University, Chennai, India, 2017 to 2021

### Skills and tools

- **Product:** prioritisation, requirements and acceptance criteria, A/B testing, pricing, Agile and Scrum, UAT, release management, Jira, Confluence, Notion, Figma, Miro
- **AI:** LLM evaluation, RAG retrieval validation, prompt and prompt-chain testing, agentic workflow testing, failure-mode analysis, LangSmith
- **Data:** SQL, T-SQL, Python, MongoDB, ETL frameworks, Tableau, Excel, PostHog, GA4
- **Technical:** REST APIs, Postman, Selenium, JavaScript, GitHub, Azure SQL Managed Instance, AWS Cognito, Salesforce, HubSpot, Zoho, Airtable

### Published

- *Database Management Systems*, book, co-author
- *Digital Awareness Cyber Security*, book, co-author
- *One Click Medicine Discovery in Real Time*, AIP, 2024
- *Effect of Different Weather and Incidence of Respiratory Disease*, research paper

</details>
"""
(ROOT / "README.md").write_text('<p align="center">\n' + "\n".join(rows) + "\n</p>\n" + TEXT)
