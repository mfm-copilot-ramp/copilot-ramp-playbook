---
title: How Copilot Credits work
description: "What Copilot agents and Cowork cost to run: the Copilot Credits rate card, why build size and run cost differ, and what a Microsoft 365 Copilot license covers."
---

# How Copilot Credits work — what an agent costs to run

Once you reach [Stage 6 · Copilot Studio](stages/stage-6-studio.md), your agents stop being free
personal helpers and start metering usage. Copilot Studio measures that usage in **Copilot Credits** —
and so do **Copilot Cowork**, **Autopilot**, and the **Work IQ APIs**. This page explains the model so the
numbers in the [Credit Estimator](credit-estimator.md) — and on your monthly bill — actually make sense.

??? tip "Everyday AI vs. advanced AI — where the meter starts"
    Microsoft now splits Copilot into two ways of paying
    ([USL vs. usage-based billing](https://learn.microsoft.com/microsoft-365/copilot/user-subscription-license-usage-based-billing)):

    - **Everyday AI** — Copilot Chat, Copilot in the Office apps, the built-in agents, and Agent Builder — is
      covered by the **Microsoft 365 Copilot user license (USL)**: a fixed price per user. **Auto**, the
      default mode, routes each request to a suitable model and reasoning effort. Picking a model yourself is
      also part of the USL: some models are included with fair use and others with limits.
    - **Advanced AI** — **Cowork**, **Code**, **Autopilot**, new agentic experiences in SharePoint, and the
      newest frontier models — runs on **usage-based billing** in **Copilot Credits**, and still requires the
      USL for access. An admin must set up a billing policy first. Microsoft says that, *coming soon*, users who
      hit a USL limit will be offered the choice to continue on credits or drop back to Auto.

    Copilot Studio agents also bill in Copilot Credits, but with a big exception for licensed employees —
    see [the Microsoft 365 Copilot license](#m365-discount) below.

!!! borrow "Borrow, don't build — this is grounded, but Microsoft owns the truth"
    Every rate on this page is taken from Microsoft's official billing docs, **re-verified 2026-11-30**.
    Rates and packaging change; for any customer-facing number, go to the source:

    - [Copilot Studio billing rates](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management) — the rate card
    - [Standard harness licensing](https://learn.microsoft.com/en-us/microsoft-copilot-studio/billing-licensing) — how you buy and pool credits
    - [Copilot Studio agent usage estimator](https://microsoft.github.io/copilot-studio-estimator/) — Microsoft's own forecasting tool for agent credits
    - [Microsoft Copilot Studio Licensing Guide](https://go.microsoft.com/fwlink/?linkid=2320995) and the
      [Copilot Credits Guide](https://go.microsoft.com/fwlink/?linkid=2368800) — the most complete, most current pricing (including dollar rates)

---

## The one idea to internalize: build size ≠ run cost { #size-vs-cost }

The single most common estimation mistake is treating "how big is this agent" and "how much will it
cost to run" as the same question. **They are two independent axes.**

- **Build size** — a T-shirt size (XS → XL) that measures the *effort to design, stand up, and own*
  the agent: how many actions and back-end systems it wires, whether it's autonomous, whether it uses
  voice. It's a **one-time** difficulty signal.
- **Run cost** — the **Copilot Credits per interaction × how many interactions per month**. It's an
  **ongoing, recurring** number driven mostly by *volume*.

These move independently:

!!! example "A tiny agent can outspend a complex one"
    A one-topic FAQ agent (**XS to build**) that answers 50,000 employee questions a month will burn
    far more credits than a multi-system, human-escalation workflow agent (**L to build**) that runs
    200 times a month. Size tells you how hard it was to build. Only volume × rate tells you the bill.

The [Credit Estimator](credit-estimator.md) reports these as two separate readouts on purpose —
**Build effort** and **Run cost** — with the exact drivers behind each.

---

## The unit: Copilot Credits (formerly "messages") { #the-unit }

**Copilot Credits are the common currency for Copilot Studio agent usage.** You get a pool of credits
with your licensing and it's **shared across the whole tenant** — every agent draws from the same pool.

!!! note "The rename you'll still see in old material"
    On **September 1, 2025**, the currency changed from **messages** to **Copilot Credits**. Per
    Microsoft, there was *no change* to the quantity per prepaid pack or to the pay-as-you-go rate —
    only the name. If a blog or screenshot says "messages," read it as "credits."

---

## The rate card — what each thing costs { #rate-card }

Every credit-bearing capability on the **standard harness**, straight from Microsoft's
[billing rates](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management)
(re-verified 2026-11-30):

| Agent capability | Rate |
| --- | --- |
| Classic answer (pre-authored, static reply) | **1 credit** |
| Generative answer (AI reads knowledge + responds) | **2 credits** |
| Agent action (a connector/tool step, deep reasoning, topic transition, Computer-Using Agent step) | **5 credits** |
| Tenant graph grounding (RAG over your Microsoft 365 Graph) | **10 credits** |
| Agent flow actions (each trigger execution counts as one action) | **13 credits per 100 actions** (~0.13 each) |
| Text & generative AI tools — basic | **1 credit per 10 responses** (0.1 per 1,000 tokens) |
| Text & generative AI tools — standard | **15 credits per 10 responses** (1.5 per 1,000 tokens) |
| Text & generative AI tools — premium (advanced reasoning) | **10 credits per 1,000 tokens** |
| Content processing tools | **8 credits per page** |
| Voice — classic / GenAI / premium GenAI | **10 / 35 / 75 credits per minute** |

A few things this table teaches:

- **Credits stack per interaction.** A single complex prompt can hit several meters at once. Microsoft's
  own worked example: an agent grounded in the tenant graph uses **12 credits** for one response —
  **10** for tenant graph grounding **+ 2** for the generative answer.
- **Voice is priced by the minute, not the turn**, and the per-minute rate already *includes* the core
  classic/generative/action activity during the call — so you don't add those on top.
- **Reasoning models bill twice.** A reasoning-capable model charges the normal feature rate **plus** the
  premium "Text & generative AI tools" meter — **10 credits per 1,000 tokens** — counted on *every* model call
  in the turn (planning, searching, answering). Tokens the model reads back from its **prompt cache aren't
  billed**, so concise instructions and fresh conversations for new topics keep this down. Microsoft's own
  worked example: one follow-up question to a reasoning-model support agent bills **141 credits** for tokens
  alone (461 if the same question starts a cold conversation). **GPT-5 Chat is a standard-rate model**, not a
  reasoning model.
- **Grounding on your own documents is not a separate line.** Answering over a SharePoint site or a set
  of files is part of the generative answer — it's the *tenant graph* grounding that adds the 10-credit
  meter.

---

## Volume is the multiplier — and autonomous ≠ interactive { #volume }

The rate card is only half the story; **volume is what actually sets the bill**, and how you count
volume depends on the agent's regime:

- **Interactive agents** are driven by people: cost ≈ *users × interactions per user per month × credits
  per interaction*. Reach and frequency dominate.
- **Autonomous (triggered) agents** are driven by events — a file lands, a message arrives, a schedule
  fires. Cost ≈ *events per month × credits per event*. There's **no per-user framing**, so the Microsoft
  365 Copilot discount below **does not apply** — every run is billed.

!!! tip "Estimate the two regimes separately"
    In the [Credit Estimator](credit-estimator.md), the **Detailed** and **Quick + Import** modes let you
    flag an agent as interactive *or* autonomous and dial in a **buffer** for the share of interactions
    that escalate or fire extra tools — so you plan for the *average* path **and** the busy one.

---

## The Microsoft 365 Copilot license — what it covers { #m365-discount }

If your users hold a **Microsoft 365 Copilot** license, most **employee-facing** agent usage on the
**standard harness** is **zero-rated** — it doesn't draw down the credit pool at all.

Per Microsoft's [billing rates](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management)
(re-verified 2026-11-30), every standard-harness meter — classic answers, generative answers, agent actions,
tenant graph grounding, agent flow actions, and the AI tools — shows **"No charge"** when it's used by a
Microsoft 365 Copilot-licensed user, for **business-to-employee** scenarios where the agent runs under that
user's own authenticated identity, subject to fair-use limits.

!!! note "Two Microsoft pages still disagree on scope"
    Earlier guidance limited the zero-rating to classic answers, generative answers, and tenant graph
    grounding in Copilot Chat, Teams, and SharePoint, and the
    [licensing page](https://learn.microsoft.com/en-us/microsoft-copilot-studio/billing-licensing) still says
    that as of 2026-11-30. The rate table extends "No charge" to every standard-harness feature for licensed
    employees, and the [Credit Estimator](credit-estimator.md) follows the rate table. If a deal depends on
    agent actions, flows, or AI tools being covered, confirm it in the
    [Licensing Guide](https://go.microsoft.com/fwlink/?linkid=2320995), which is the final word.

The exceptions that **still bill**, even for licensed users:

- **Microsoft Copilot harness agents** (formerly the *GitHub Copilot harness*) — never covered by the
  license; the rate card's "No charge" column explicitly excludes this harness. Billing starts **the moment
  you start building**, not at publish: describing the agent in natural language, previewing and testing it,
  and generating evaluations all consume credits. Microsoft bills this harness **per task, by complexity**,
  bundling model tokens, tools (including knowledge and MCP), and the harness itself, and shows per-task
  ranges only in a diagram on its
  [usage-based billing overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview).
  The estimator's **Light 100–300 · Medium 300–500 · Heavy &gt;500 credits per task** anchors come from that
  diagram — treat them as **illustrative**. See [Pick the engine](pick-the-engine.md).
- **Customer Conversation harness agents** — the harness for customer-facing voice and chat (contact
  center–style, also authored from the **Microsoft Contact Center Intelligence** portal) bills Copilot Credits
  by **conversation complexity** (light / medium / heavy) and **modality** (digital, GenAI voice, premium
  voice). Customer-facing use isn't employee-facing anyway.
- **Autonomous / triggered runs** — no licensed user's identity in the loop, and that includes the agent
  flows an autonomous run calls.
- **Agent flows** on any trigger other than **"When an agent calls the flow."**
- **Computer-Using Agent (CUA)** actions — never included in the Microsoft 365 Copilot license (billed at the
  agent action rate).
- **Unlicensed or external users** — anyone without the license pays the full rate card.

!!! note "One narrow generative-answer exception"
    Generative answers are billed **unless** the agent was created in **Agent Builder** in Microsoft 365
    *and* the response doesn't use tenant graph grounding (footnote 2 of the
    [rate card](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management)).

!!! info "Gross vs. net — what you actually pay"
    Because coverage flips entirely on the harness, the *same* agent at the *same* volume can cost very
    different real money. On the **standard** harness, licensed employees are zero-rated, so **net billable**
    can be far below **gross consumption** — sometimes ~$0 incremental. On the **Microsoft Copilot** and
    **Customer Conversation** harnesses, net always equals gross. The [Credit Estimator](credit-estimator.md) now models
    both: pick your harness and it shows gross consumption and net billable side by side.

!!! warning "Where over-runs come from"
    Capacity is enforced **monthly** and **unused credits don't carry over**. On prepaid capacity, enforcement
    triggers when the **tenant reaches 125%** of capacity: agents in environments drawing on that pool are
    **blocked, even mid-conversation**, until capacity is increased or resets. Environments with their own
    unused allocation, or linked to a **pay-as-you-go** plan, keep running (overage bills to the plan), and
    users signed in with a Microsoft 365 Copilot license might not be blocked. **Agent flows are enforced
    separately**: when an environment has no credits, new flow runs are rejected while the agent keeps
    answering, and a per-agent monthly limit set in the Power Platform admin center **doesn't stop the flows
    that agent calls**. Flow trigger checks are billed too, including polling checks that don't start a run.
    Surprises almost always trace back to one of four things: an **autonomous** agent nobody counted per-event, a **flow** on a
    non-"agent calls the flow" trigger, **volume** from users who *aren't* licensed, or a **Microsoft Copilot harness**
    agent billed from its first test run.

---

## How you get credits { #buying }

Copilot Credits are funded at the **tenant** level, and there are **three ways to buy them.** You can mix them — prepaid credits are always used before pay-as-you-go (below). Copilot Studio, Cowork, Autopilot, agentic SharePoint, and the Work IQ APIs all meter in the same currency; Copilot Studio capacity has been managed in the Power Platform admin center (and can now move to the Microsoft 365 admin center — see below), while Cowork and the other Microsoft 365 experiences are governed by **spending policies** in the Microsoft 365 admin center (**Copilot → Cost Management**).

| Model | What it is | Commitment | Where you buy it | Best for |
| --- | --- | --- | --- | --- |
| **Capacity packs** | License-based blocks of prepaid credits (**25,000 credits / month** per pack) | Subscription | Microsoft 365 Marketplace — managed & allocated in the **Power Platform admin center** | A steady, known monthly baseline |
| **Pre‑Purchase Plan (P3)** | A commitment of **discounted** credit units for a one‑year term | 1‑year prepay | Azure portal or Microsoft 365 admin center — shows as a **reservation** in Azure Cost Management | Committed annual volume you want to discount |
| **Pay‑as‑you‑go (PAYG)** | Metered billing to a linked Azure subscription — **$0.01 per credit** | None | An **Azure subscription** linked to the environment or billing policy | Getting started, spiky usage, and covering overflow |

!!! info "Prepaid first, pay-as-you-go last — why it matters for your bill"
    A spending policy **always uses prepaid credits first** (capacity packs or a Pre-Purchase Plan) before it
    moves to pay-as-you-go. Microsoft's current docs don't publish a fixed order *between* packs and P3, so
    don't plan on one.

    PAYG only kicks in *after* your prepaid capacity is exhausted — which is exactly why a small always-on PAYG link makes a useful **safety net** on top of prepaid capacity rather than a runaway cost.

**P3 vs. packs — the quick read:** both are *prepaid*, but **capacity packs** are a license subscription you buy in the M365 Marketplace and allocate per environment, while a **Pre‑Purchase Plan (P3)** is an Azure **reservation** — a one‑year commitment that trades flexibility for a **discount** on the credit rate. **PAYG** is the no‑commitment meter that backs both and catches the overflow.

!!! info "New: manage Copilot Studio spend from the Microsoft 365 admin center"
    Copilot Studio can now opt into the same **spending policies** that govern Cowork and the other
    Microsoft 365 experiences (**Copilot → Cost Management → Configuration → Add spending policy**, scope
    **Resources**). A resource-based policy can cover **specific agents** or **specific (or all)
    environments**, with a **monthly limit**, an optional **per-agent limit** (for example 10,000 credits per
    policy, 1,000 per agent), alert thresholds, and a billing method.

    - For anything a policy covers, it **replaces** that environment's Power Platform admin center capacity
      allocations and linked billing plans. Environments you don't move keep their Power Platform setup.
    - Start with **Specific environments**. Picking **All environments** moves every environment in the tenant,
      including new ones.
    - **Don't move environments that rely on AI Builder prompts**: these policies don't apply to AI Builder
      features or the credits they consume.
    - Suggested roles: Power Platform admins get **AI Administrator** to manage policies; environment admins
      get **AI Reader** to view consumption.

    Source: [Manage Copilot Studio costs in the Microsoft 365 admin center](https://learn.microsoft.com/copilot/implement/usage-based-billing-manage-copilot-studio-costs).

For the **dollar** conversion behind these, use the [Credit Estimator](credit-estimator.md) (it shows both pay‑as‑you‑go and prepaid pricing on every estimate) or the [Copilot Studio Licensing Guide](https://go.microsoft.com/fwlink/?linkid=2320995) for the authoritative rates.

---

## Watching spend — who sees what { #watching }

| Who | Where | What it shows |
| --- | --- | --- |
| **Any user** of Chat, Cowork, or Code | Type **`/cost`** in the session, or **Settings and more → Usage** in the Microsoft Copilot app | Approximate credits for the current session, plus credits used and remaining under your policy for the billing period. `/cost` itself uses no credits. |
| **Agent makers** | The agent's **Monitor** page in Copilot Studio | Total credits the agent consumed and, where available, which activities consumed them |
| **Power Platform admins** | Power Platform admin center → **Licensing → Copilot Studio** | Consumption by environment and agent, including the **Agent flow actions** line |
| **Microsoft 365 admins** | Microsoft 365 admin center → **Copilot → Cost Management** | Spending policies, limits, alerts, and consumption for usage-based experiences |

!!! tip "What `/cost` and Usage can't do"
    They're in-product **estimates**, not billing records, and they only cover the current billing period. Neither
    one can predict the cost of work you haven't started. Users can also sit inside a **group plan**: their own
    view can show credits remaining while the group's shared limit is already used up. Credit limits reset at
    00:00 UTC on the first of the month and don't carry over. Use the [Credit Estimator](credit-estimator.md)
    to look ahead. Source: [Understand your Copilot Credit usage](https://learn.microsoft.com/microsoft-365/copilot/usage-based-billing-copilot-credits-cost).

---

## Put a number on your agent { #estimate }

1. **Describe it or upload it** in the [Credit Estimator](credit-estimator.md). Quick mode takes a
   plain-English description; Detailed models it feature-by-feature; the Solution-package mode analyzes a
   real exported agent.
2. **Read the two axes** — Build effort (the T-shirt size) and Run cost (credits/month) — as *separate*
   answers.
3. **Sanity-check the regime** — interactive or autonomous — and whether your users are licensed, because
   that's what decides how much of the rate card you actually pay.

Estimating high and the number scares you? That's often a **right-sizing** signal — see
[When you've gone too far](right-sizing.md) before you build.

---

## Where this leads { #where-this-leads }

- [Stage 6 · Copilot Studio](stages/stage-6-studio.md) — where credit-bearing agents get built.
- [Credit Estimator](credit-estimator.md) — turn this model into a real number.
- [AI Builder → Copilot Credits](ai-builder-estimator.md) — already use AI Builder? AI Builder capacity add-ons and seeded credits reached **end of life on November 1, 2026** (existing credits run to the end of their contract) — map that usage to the Copilot Credits you'll need.
- [Right-sizing](right-sizing.md) — the cheapest agent is the one you didn't need to build.

---

## Sources { #sources }

All product and rate claims on this page are grounded in official Microsoft documentation, last
re-verified **2026-11-30**:

| Claim | Source | Retrieved |
| --- | --- | --- |
| Copilot Credits are the metering unit; full standard-harness rate card (1 / 2 / 5 / 10 credits, flows 13/100 incl. each trigger execution, AI tools basic/standard per 10 responses or 0.1/1.5 per 1K tokens, premium 10 per 1K tokens, 8/page, voice 10/35/75 per min); 10+2=12 stacking example; reasoning-model dual meter, every model call billed, prompt-cache reads unbilled, 141/461-credit worked example; GPT-5 Chat is standard-rate; "No charge" for M365 Copilot-licensed B2E users, excluding the Microsoft Copilot harness, CUA, and flows not started by "When an agent calls the flow"; Agent Builder generative-answer exception; 125% tenant enforcement, PAYG environments not blocked, separate agent flow enforcement, per-agent limits don't stop flows | [Billing rates — Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management) | 2026-11-30 |
| Everyday AI (USL, anchored by Auto; some models with fair use, others with limits) vs. advanced AI (usage-based billing: Cowork, Code, Autopilot, agentic SharePoint, frontier models); UBB requires a USL and an admin billing policy; USL-limit fallback to UBB "coming soon" | [USL and usage-based billing](https://learn.microsoft.com/microsoft-365/copilot/user-subscription-license-usage-based-billing) | 2026-11-30 |
| Three harnesses (Microsoft Copilot — formerly GitHub Copilot — Customer Conversation, standard); Microsoft Copilot harness bills per task from the moment you start building; Customer Conversation harness bills by conversation complexity and modality | [Harnesses overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) · [Overview of usage-based billing](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview) | 2026-11-30 |
| "messages → Copilot Credits" rename (Sept 1, 2025); credits pooled per tenant; pay-as-you-go / prepurchase / prepaid packs; monthly enforcement, no carryover; licensing page's narrower Chat/Teams/SharePoint zero-rating wording; Copilot Credits Guide | [Standard harness licensing — Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/billing-licensing) | 2026-11-30 |
| Three purchasing plans — **Capacity packs** (25,000 credits/month), **Pre‑Purchase Plan (P3)**, **Pay‑as‑you‑go**; P3 is a one‑year discounted **reservation**; spending policies use prepaid credits before pay-as-you-go | [Manage usage-based billing — M365 Copilot](https://learn.microsoft.com/microsoft-365/copilot/usage-based-billing-manage-copilot-credits) · [Capacity packs](https://learn.microsoft.com/microsoft-365/copilot/pay-as-you-go/copilot-capacity-packs) · [Pre‑Purchase Plan (P3)](https://learn.microsoft.com/azure/cost-management-billing/reservations/copilot-credit-p3) | 2026-11-30 |
| Copilot Studio resource-based spending policies in the Microsoft 365 admin center (specific agents or environments, monthly and per-agent limits, replaces Power Platform allocations for covered scope, not for AI Builder features, suggested AI Administrator / AI Reader roles) | [Manage Copilot Studio costs in the Microsoft 365 admin center](https://learn.microsoft.com/copilot/implement/usage-based-billing-manage-copilot-studio-costs) | 2026-11-30 |
| `/cost` and Usage views, group usage plans, monthly reset at 00:00 UTC, estimates not billing records | [Understand your Copilot Credit usage](https://learn.microsoft.com/microsoft-365/copilot/usage-based-billing-copilot-credits-cost) | 2026-11-30 |
> **Unofficial and community-built.** This page is not endorsed by or affiliated with Microsoft. It
> summarizes public documentation to help you learn — always confirm customer-facing numbers against the
> Microsoft sources linked above.
