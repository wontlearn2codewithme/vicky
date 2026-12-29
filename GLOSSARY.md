# Vicky

Vicky helps one Household turn purchase evidence into trustworthy shared Expenses, spending insights, and a reusable shopping list. Its optional agent provides another way to use the same product capabilities.

## Product and collaboration

**Vicky**:
The Household expense product. Avoid: TicketWise, Ticketwise.

**Vicky Agent**:
The optional agent capability within **Vicky**, not a separate product. Avoid: separate agent app.

**Ask Vicky**:
The user-facing invocation for **Vicky Agent**.

**Household**:
One Owner and up to four Members who share Expenses, metrics, corrections, and one shopping list. A user belongs to at most one **Household** during the MVP.

**Owner**:
The **Household** role responsible for membership, billing, ownership transfer, and **Household** deletion.

**Member**:
A **Household** participant who can collaborate on shared Expenses, metrics, corrections, and the shopping list. The **Owner** is also a **Member**.

**Direct experience**:
The conventional Vicky interface, available regardless of **Household entitlement** or agent opt-in. Avoid: regular app, non-agent app.

**Agentic experience**:
The optional **Vicky Agent** layer over the same product capabilities as the **Direct experience**. Avoid: chat-only app.

**Household entitlement**:
The Household-level commercial permission to use **Vicky Agent**. It is distinct from each **Member**'s personal agent opt-in.

**Activity entry**:
A Household-visible record of an applied change and its acting **Member**. It does not contain private Chat content.

**Discovery analysis**:
The maintainer-confirmed shared understanding produced by interactive discovery and used to create a specification or GitHub issues. It is not route approval.

**Planning hand-off**:
Validated product, requirements, research, and dependency evidence recorded on a GitHub issue for maintainer review. It does not authorize execution by itself.

**GitHub issue**:
The canonical development work item. Each actionable design or implementation issue has one deliverable and one owning agent stage. Avoid: ticket in durable project documentation.

**Quantified Tasks**:
The planning method used to assess actionable development work through Impact, Gravity, Distance, Friction, and Relativity, with Origin and Caught for defects.

**Route approval**:
A maintainer's authorization for a specific agent stage and execution route. It is distinct from a **Member**'s product **Approval** of a **Proposal**.

## Expenses

**Expense**:
The canonical financial record for a **Purchase** or **Refund**, with or without a **Receipt**. Avoid: using Receipt as the umbrella record.

**Purchase**:
An **Expense** kind representing money spent.

**Refund**:
A negative **Expense** kind representing money returned, optionally linked to an original **Purchase** without rewriting it.

**Receipt**:
An optional image or PDF source document used to extract or correct an **Expense**. Avoid: Expense, Purchase.

**Processing**:
The lifecycle state in which an **Expense** awaits extraction or processing.

**Needs review**:
The lifecycle state in which an extracted **Expense** requires correction or explicit financial confirmation before it affects metrics.

**Confirmed**:
The lifecycle state in which an **Expense** is explicitly approved and eligible for metrics.

**Failed**:
The lifecycle state in which processing did not produce a reviewable **Expense**.

**Line item**:
An individual purchased or refunded item within an **Expense**.

**Category**:
One of the fixed, translated classifications assigned to a **Line item**.

**Other**:
The **Category** for **Line items** that do not fit another fixed **Category**. Avoid: Unallocated.

**Unallocated**:
The reconciliation amount that aligns allocated **Line item** totals with the authoritative **Expense** total. It is not a **Category**. Avoid: Other.

**Authoritative total**:
The final total of a **Confirmed Expense**, used for overall and merchant metrics without assuming its **Line items** sum perfectly.

**Raw name**:
Merchant or item text preserved from its source.

**Normalized name**:
A searchable and groupable form of a **Raw name**. It is not proof of retailer-grade product identity.

**Correction mapping**:
A Household-private suggestion derived from prior corrections. It never silently rewrites **Confirmed** history or trains across Households.

## Shopping

**Shopping list**:
The single active list shared by a **Household**. Checking an item does not create or modify an **Expense**.

**Recurring item**:
A shopping-list item that becomes active again after a defined interval following a check event. Recurrence does not create a notification, **Expense**, or purchase.

## Agent interaction

**Chat**:
The private conversational component of the **Agentic experience**. It is not the whole application or a Household activity log.

**Generated surface**:
An adaptive interface within the **Agentic experience** that presents tool-produced facts or **Proposals**. It is not an authoritative financial record.

**Proposal**:
A suggested operation that has not necessarily been applied to Household data.

**Approval**:
A **Member**'s explicit acceptance of a specific **Proposal** before a consequential operation can run. Editing or cancelling a **Proposal** is not **Approval**.
