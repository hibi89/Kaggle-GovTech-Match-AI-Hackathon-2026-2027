# CITYFIT · Final design v1.0

[GovTech Match AI Hackathon](https://www.kaggle.com/competitions/gov-tech-match-ai-hackaton/overview) · [한국어](DESIGN.ko.md)

> What is the smallest realistic change that would make a solution usable by this city?

## Design inputs

RuleLens evidence checks, Lab 20–21 organizational constraints and risk budgets, explicit constraint ordering and one-variable city comparisons. These are design references. The public deliverable must run independently of private services and unpublished code.

## New capability and processing sequence

Use competition data, a public model running on Kaggle and keyless web search. Attach sources to requirements, label each satisfied, unmet or unknown, then filter mandatory constraints. Search subsets of changeable conditions and return minimal feasible sets with evidence, alternatives and next questions.

## Decision rules and failure handling

Keep fixed budget and legal constraints locked. Unknown features or prices require confirmation. Separate monthly agent cost from vendor quotes. Return no fit when appropriate.

## Interactive proof

Ask for pothole reports with photos via WhatsApp. Change the free pilot workload from 200 to 201 reports. Inspect the published cap in the directory and the alternative workflow. Then test an unrelated lunar query.

## Evaluation plan

Compare with keyword ranking. Audit mandatory constraint violations, citation support, abstention accuracy and sensitivity to city facts.

Freeze inputs and versions before comparing. Preserve the changed condition, expected decision, observed result, supporting evidence and unresolved cases for each run. Keep unseen counterexamples separate. Investigate every new critical failure before release.

## Delivery checklist

Public Run All notebook with explanations before code cells and an interactive last cell. Keep competition data separate under its noncommercial terms. Prepare Apache-2.0 code, CC BY 4.0 writeup and a public video up to five minutes.

## Scope

See [implementation](CITYFIT.ipynb), [methods and limitations](WRITEUP.md) and [checks](verify.py). The city profile is editable. Publisher evidence is advisory. Missing terms stay unknown.

The in-house ML engine and IL LABS Quality Engine (QE) are excluded from development, verification and delivery. Keep project-specific tests and required competition technology. Run the open model on Kaggle and retain keyless web search. Change one budget or infrastructure constraint and check the revised shortlist against the cited sources.
