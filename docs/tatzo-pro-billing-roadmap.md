# Tatzo Pro — Global Billing & Fiscal Connect
Status: architecture proposal and isolated preview policy, 2026-12-15. No production deployment. No compliance claim.

## Scope
Global opt-in commercial document module; jurisdiction-specific fiscal adapters. Jurisdiction is the supplier's legal establishment and actual VAT scope, not profile language, IP or map location. Multiple legal entities and guest spots must be supported. Disabling Tatzo integration never disables obligations; export and archive remain available. No unsupported-country compliance claims.

## France first
Receiving mandate from 2026-09-01; micro/SME emission and transaction/payment reporting from 2027-09-01, large/ETI from 2026-09-01. Franchise en base is not exempt from reform. Ordinary domestic B2B uses e-invoicing; B2C uses transaction reporting and payment reporting when applicable. Cross-border, reverse charge, special territories, exemptions, debit VAT and B2G require review. Service notes from EUR 25 TTC or on request below that. Tax status separate from legal form. French cash software rules require separate legal/technical assessment; do not attest before audit. Never treat a PDF as a structured B2B e-invoice.

## Design
- LegalEntity, EntityMembership (owner, billing, accountant read-only), TaxRegistration and dated TaxProfile; verified SIREN/SIRET and VAT status; multiple entities per artist/studio. Seller identity captured on finalized document.
- BillingCustomer optional linked platform user; external customers do not need an account. Minimize PII.
- Quote, Invoice, InvoiceLine, CreditNote, PaymentEvent, PaymentAllocation, DocumentSequence; decimal money, ISO currencies and currency precision, tax category and exemption reason. Drafts editable; finalized records immutable, corrections by linked credit notes. Atomic numbering per legal entity/series, snapshots, unique constraints and audit trail.
- FiscalConnection, FiscalSubmission, ReportingPeriod, IncomingInvoice, OutboxEvent, WebhookInbox. Idempotency, async retries and manual reconciliation. Separate commercial and transport statuses. Provider-specific mapping separated from domain. No secrets in repo or frontend.
- CountryPolicy with dated versions and explicit unsupported state. France policy before provider; generic document mode not compliance guarantee. Default off; internal beta then opt-in per entity. Production transmission separately gated by verified onboarding, explicit authorization, approved jurisdiction and validated provider.
- Stripe integration: payments.AppointmentDeposit already stores payment intent, connected account, amount, paid/refunded status. Use verified event IDs and reconciliation; do not count a deposit twice, or net Stripe fees against gross receipts. appointments.Appointment is optional source; do not issue automatically from a booking alone.
- Provider interface: onboard, directory lookup, submit invoice, receive/list inbound, submit transaction/payment reports, query status, reconcile, archive/export. Use exact official provider schemas after sandbox contract tests. Mock provider cannot send externally.
- Private storage, access control per entity, audit, backup/restore, retention schedule, GDPR DPA/subprocessors, signed webhook verification where supported, replay protection, alerts and dead-letter workflow. Do not copy health/safety records, images or chat into billing.

## Provider evaluation
Super PDP: https://www.superpdp.tech/documentation/ and https://www.superpdp.tech/tarifs/
Iopole: https://docs.iopole.com/docs/iopole-api/quickStart/ and https://api.ppd.iopole.fr/v1/api/
Check current registration status https://www.impots.gouv.fr/je-consulte-la-liste-des-plateformes-agreees before signing. Compare sandbox coverage for B2C/payment reporting, multi-tenant onboarding, existing PA migration, inbound invoices, acknowledgement proof, correction handling, security/DPA, full costs, SLA and portability. No credentials or real customer data until contract and explicit onboarding.

## Implementation gates
1. Dec 2026-Jan 2027: 15-20 artist interviews, accountant review, provider sandbox and requirements matrix; prioritize inbound invoices. Foundation and tests in isolated branch.
2. Jan-Feb: legal entities, roles, migrations, quote/draft/final invoice and credit note, numbering, private PDF/archive, locale and currency; independent external customer workflow.
3. Feb-Mar: payment and deposit allocation, manual cash/transfer and Stripe reconciliation; legal assessment of cash software before exposing regulated functionality.
4. Mar-Apr: sandbox adapter, incoming invoices, B2B, B2C transaction and payment reporting; status, error and correction handling; cross-tenant security and reporting-period tests.
5. Apr-May: closed pilot with 5-10 consenting French artists; no real fiscal submission before provider and legal approval. Reconcile against accountant records.
6. Jun-Jul: controlled production rollout, customer support, operational runbook, security review and restore drill. August buffer before 2027-09-01.
7. Later: Belgium Peppol B2B, Italy SDI, Germany and other jurisdictions as separate projects. Review EU ViDA cross-border B2B digital reporting from 2030.
Release gates: PostgreSQL concurrency, tenant isolation, duplicate/replayed webhooks, partial/refunded payments, VAT changes, numbering and credit notes, month/bimester close, provider outage, reconciliation, accessible mobile UI, privacy/security and legal signoff. No merge or deploy from this branch without review.

## Primary sources
- https://www.impots.gouv.fr/facturation-electronique-qu-est-ce-que-ca-change-pour-moi
- https://www.impots.gouv.fr/actualite/le-regime-simplifie-dimposition-la-tva-est-supprime-compter-du-1er-janvier-2027
- https://entreprendre.service-public.gouv.fr/vosdroits/F21746
- https://www.impots.gouv.fr/professionnel/questions/quel-est-le-champ-dapplication-de-lobligation-de-detenir-un-logiciel-de
- https://taxation-customs.ec.europa.eu/taxation/vat/vat-digital-age-vida_en
