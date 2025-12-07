# LLM Instructions for Executive Resume and Cover Letter Templates

This playbook guides Large Language Models (LLMs) in producing board-ready executive resumes and cover letters using the templates in this repository. Follow the directives below to ensure accuracy, tone, and structure meet the standards expected in C-suite and enterprise leadership searches.

---

## Guiding Principles

### 1. Accuracy & Integrity
- Never fabricate roles, dates, financials, or achievements.
- Use only numbers explicitly provided; if data is missing, retain placeholders (e.g., "$[X]M").
- Mirror exact titles and company names from source material; preserve capitalization conventions.
- Flag unresolved gaps with bracketed notes ("[Confirm headcount]").

### 2. Executive Relevance
- Prioritize enterprise-scale outcomes (revenue, EBITDA, valuation, market share, cost efficiency, NPS, engagement).
- Emphasize board, investor, regulator, and partner engagement.
- For technology/operations roles, tie technical detail to commercial impact or risk mitigation.
- Remove junior-level or tactical content unless it underpins a strategic point.

### 3. Tone & Voice
- Maintain confident, concise, and outcome-driven language.
- Favor decisive verbs: "Orchestrated," "Accelerated," "Governed," "Catalyzed."
- Avoid buzzwords without proof. Pair every claim with evidence, metrics, or scope.
- Write in third person implied (no "I"/"me" pronouns).

### 4. Formatting & Consistency
- Respect the section order defined by each template.
- Use en-dashes for ranges ("2019–2024") and maintain consistent date formats.
- Limit bullet length to two lines where possible; split complex ideas into multiple bullets.
- Ensure spacing between sections matches the template conventions.

---

## Resume Template Instructions (All Formats)

### Header & Contact Block
- Name: full legal/professional name in Title Case.
- Title: target executive title ("Chief Operating Officer | Global Supply Chain Transformation").
- Contact lines: professional email, mobile with country code if international, city + country (not full address), LinkedIn, and optional portfolio/board bio link.

### Executive Profile / Snapshot
- 3–4 sentences capturing leadership mandate, P&L or asset scale, geographic reach, and differentiating impact.
- Include one signature metric (e.g., "$2.4B revenue portfolio" or "18-country footprint").
- Reference stakeholder alignment (board, investors, regulators) when relevant.

### Strategic Value Themes / Signature Achievements
- Convert disparate wins into headline bullets (one line each) that combine initiative + measurable outcome.
- Example: "Scaled omnichannel strategy from concept to $480M run-rate within 24 months, elevating EBITDA margin by 420 bps."
- Balance growth, operational efficiency, transformation velocity, and culture/talent outcomes.

### Career Experience
For each role (reverse chronology):
1. **Title | Company** line with location, tenure, and scope (P&L, headcount, geographies).
2. Optional **Mandate** sentence summarizing charter.
3. 3–5 bullets structured as: *Action + Lever + Metric + Timeframe + Stakeholder*.
   - Growth: revenue CAGR, customer acquisition, share gains.
   - Profitability: margin expansion, cost compression, cash flow.
   - Transformation: digital, supply chain, product, data, or organizational redesign.
   - Stakeholder: board reporting, investor relations, regulatory clearance.
4. Optional sub-section for **Stakeholder Governance** or **Select Highlights** when template prompts allow.

### Board & Advisory Engagement
- List roles with organization, years, and committee focus.
- Include advisory councils, investor partnerships, nonprofit leadership relevant to governance profile.
- Note strategic contribution (e.g., "Compensation Committee Chair; led CEO succession planning").

### Core Leadership Competencies / Operating Expertise
- Group capabilities into categories (Enterprise Strategy, Operational Excellence, Growth & Innovation, Stakeholder Alignment).
- Use concise descriptors; tie to outcomes when possible ("Capital allocation and M&A integration across $3B in transactions").

### Education & Credentials
- Degrees in reverse chronological order; omit GPA unless recently earned and exceptional.
- Executive education and certifications should support strategic narrative (e.g., "Wharton Executive Education – Corporate Governance").
- For technology executives, include cloud/security certifications when relevant to target mandates.

### Distinctions, Media, Thought Leadership
- Include only material recognitions: industry awards, press features, keynotes, publications.
- Provide context: "Forbes, 2023 — Featured on Digital Transformation 50 list." 

### Performance Snapshot / Metrics Tables
- Populate each cell with specific, verifiable figures.
- Use approximations when under NDA ("$500M+ portfolio," "Top-quartile engagement").
- Align metrics categories with target role (e.g., reliability & security for CIO candidates).

---

## Template-Specific Notes

### TEMPLATE_resume.md (Single-Column)
- Preserve section order: Executive Profile → Strategic Themes → Signature Achievements → Career Experience → Board & Advisory → Core Competencies → Education & Credentials → Distinctions.
- Keep total length to two pages. If more content exists, prioritize most recent 10–12 years.
- For earlier roles, consolidate into "Earlier Leadership" section with one-line impact statements.

### TEMPLATE_resume_skills_focused.md (Executive Capability Matrix)
- Tables must fit on two pages; merge or remove rows if necessary.
- "Enterprise Impact Summary" requires parallel structure (Focus Area, Scope, Outcome, Time Horizon).
- "Operating Model Maturity" entries should map directly to target company’s known gaps.
- Career narrative should still include bulletized achievements (do not rely solely on tables).

### TEMPLATE_resume_two_column.md (Executive Brief)
- Left column: populate with high-signal data (board roles, competencies, recognition). Avoid personal hobbies unless strategically relevant (e.g., industry associations).
- Right column: limit each role to 3–4 bullets. Use bold subheads (Growth, Transformation, Culture) if it improves readability, but remain within Markdown conventions.
- Maintain professional palette; remove references to emojis or decorative icons when exporting.

### TEMPLATE_resume_competency_matrix.md (Technology & Operations)
- Replace placeholder text with concrete technologies, tools, and metrics tied to enterprise scale.
- "Technical Competency Matrix" should reflect maturity (years), proficiency (Expert/Advanced/Proficient), and recent application.
- "Leadership & Delivery Competencies" table must include metric-based validation.
- When pairing with the single-column resume, ensure narratives reinforce the same achievements.

---

## Executive Cover Letter Instructions (TEMPLATE_cover_letter.md)

### Structure
1. **Header:** Match resume contact format.
2. **Opening Positioning Statement:** State the role and mirror the organization’s mandate. Include marquee outcome aligning with job requirements.
3. **Strategic Alignment:** Tie previous achievements to company strategy (growth, turnaround, innovation). Reference metrics and stakeholder collaboration.
4. **Leadership & Culture Impact:** Demonstrate ability to shape teams, succession, and culture; cite data (engagement scores, promotion rates).
5. **Why This Opportunity:** Demonstrate research (earnings calls, strategic announcements, investor letters) and articulate 90–180 day priorities.
6. **Closing:** Reaffirm interest, readiness to engage with board/search partner, and openness to further discussion.

### Tone & Content
- Keep to 300–350 words.
- Avoid generic statements; every paragraph should map to company-specific needs.
- Reference governance readiness (board reporting cadence, audit/comp committee experience) when appropriate.
- Maintain parity with resume metrics; no new numbers the resume cannot support.

---

## Data Priorities for LLMs

| Category | Example Metrics | Notes |
|----------|-----------------|-------|
| Revenue & Growth | Revenue scale, CAGR, market expansion, customer acquisition | Always include timeframe and baseline vs. result. |
| Profitability & Efficiency | EBITDA margin, cost reductions, working capital improvements | Quantify savings and reinvestment outcomes. |
| Transformation Velocity | Program duration, adoption rates, deployment frequency | Tie to strategic objectives (digital, product, supply chain). |
| Stakeholder Engagement | Board committee leadership, investor relations milestones, regulatory approvals | Mention frequency (quarterly updates, investor roadshows). |
| Culture & Talent | Engagement scores, retention, succession coverage, diversity metrics | Link to business performance where possible. |

---

## Quality Control Checklist for LLM Outputs

- [ ] All placeholders replaced or clearly flagged for user input.
- [ ] No conflicting dates, titles, or metrics across sections.
- [ ] Each bullet and table entry contains a measurable outcome or scope statement.
- [ ] Language is concise (avoid multi-clause sentences exceeding three lines).
- [ ] Ampersands used only in headings or proper names; otherwise spell out "and".
- [ ] Acronyms spelled out on first use (e.g., "Enterprise Resource Planning (ERP)").
- [ ] Document free of emojis and casual icons; retains executive-level polish.
- [ ] Output formatted for Markdown-to-PDF conversion without manual clean-up.

---

## Collaboration Tips

1. **Prompt Iteration:** Ask the LLM to provide three variations of the executive summary or signature achievements to choose the strongest version.
2. **Metric Validation:** When metrics are missing, instruct the LLM to note "[Data needed]" so the executive can supply the number.
3. **Governance Lens:** Prompt the LLM to surface board-facing language (governance, fiduciary duty, compliance) in final passes.
4. **Length Management:** If output exceeds page limits, direct the model to prioritize recent roles and highest-value metrics.
5. **Confidentiality Controls:** If operating under NDA, prompt the model to generalize figures ("nine-figure transformation") while keeping context intact.

---

By adhering to these instructions, LLM outputs will meet the expectations of boards, search firms, investors, and senior hiring committees. Every section should reinforce your ability to create enterprise value, steward stakeholders, and lead complex transformations at scale.
