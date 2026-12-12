# Copilot Documentation and Testing Checklist

## 1. Custom Skills

| Skill | Relevant Test | Unrelated Control Test |
|---|---|---|
| promotion-analysis | Analyze promotion impact by pairing observations for the same meal and center. | Explain the project folder structure without analyzing promotions. |
| demand-kpis | Calculate weekly demand and revenue KPIs. | Explain README.md and AGENTS.md without calculating KPIs. |

## 2. demand-kpis Test

- Relevant test: Analyze demand, validate joins, and calculate weekly demand and revenue.
- Skill invocation: Confirmed in Copilot execution log (`Read skill demand-kpis`).
- Output: `reports/demand_kpis.csv` created.
- Validation: Results checked against `analysis.py`.
- Raw data: No changes detected in `data/raw`.
- Control test: Explain README.md and AGENTS.md without calculating KPIs.
- Control result: No `demand-kpis` invocation appeared in the execution log.
- Status: Passed.

## 3. promotion-analysis Test

- Relevant test: Analyze promotion impact by meal and center.
- Skill invocation: Confirmed in Copilot execution log (`Read skill promotion-analysis`).
- Output: Promotion analysis completed and result files created.
- Control test: Explain the project folder structure and docs folder.
- Control result: No `promotion-analysis` invocation appeared in the execution log.
- Status: Passed.

## 4. Find Skills

- Skill name: Credit Risk Data Analysis Pipeline
- Publisher: github
- Source: GitHub Feed
- Type: Skill
- Purpose: Data cleaning, data quality assessment, missing-value analysis, and variable screening.
- Relevance: Its data-quality and preprocessing methods can support initial inspection of the Sufra Express dataset.
- Limitation: Designed for credit-risk modeling, not restaurant demand analysis.
- Installation: Yes.
- Test: Reviewed the Sufra Express data-quality workflow.
- Execution log: Read skill confirmed.
- Status: Passed.

## 5. Custom Instructions (Rules)

### data.instructions.md
- Apply to: `notebooks/**`
- Never change raw data.
- Check row counts and order totals after joins.

### report.instructions.md
- Apply to: `reports/**`
- Trace every number to an analysis output.
- Distinguish association from causality.

## 6. Final Review

- Two custom skills created and tested.
- Relevant and unrelated control tests completed for both custom skills.
- One ready-made skill found, installed, and tested.
- Two custom instruction files created and reviewed.
- Raw data must remain unchanged.