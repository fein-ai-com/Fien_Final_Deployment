# India Fintech Compliance Working Checklist

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Important note

This checklist is a product/engineering planning aid, not legal advice. Review with qualified counsel and compliance specialists before launch.

## References to review

| Reference | URL |
| --- | --- |
| SEBI Investment Advisers Regulations | https://www.sebi.gov.in/legal/regulations/dec-2024/securities-and-exchange-board-of-india-investment-advisers-regulations-2013-last-amended-on-december-16-2024-_90151.html |
| SEBI Research Analysts Regulations | https://www.sebi.gov.in/legal/regulations/feb-2025/securities-and-exchange-board-of-india-research-analysts-regulations-2014-last-amended-on-february-10-2025-_92320.html |
| RBI Master Direction on Payment Aggregators | https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=12896 |
| MeitY Digital Personal Data Protection Act, 2023 | https://www.meity.gov.in/content/digital-personal-data-protection-act-2023 |
| CERT-In Directions under Section 70B | https://www.cert-in.org.in/Directions70B.jsp |
| SEBI CSCRF for Regulated Entities | https://www.sebi.gov.in/legal/circulars/aug-2024/cybersecurity-and-cyber-resilience-framework-cscrf-for-sebi-regulated-entities-res-_85964.html |
| UIDAI Aadhaar Paperless Offline e-KYC | https://uidai.gov.in/en/contact-support/have-any-question/307-faqs/aadhaar-online-services/aadhaar-paperless-offline-e-kyc.html |
| DigiLocker verification | https://verify.digilocker.gov.in/ |


## Working control checklist

| Area | Questions for sign-off | Evidence |
| --- | --- | --- |
| Investment advice/research | Are features educational, research, advice or execution-only? What registration/license is required? | Legal memo, product copy review, AI policy, disclaimers. |
| Broker integration | Is fien.si acting as broker, sub-broker, referral partner, technology provider or client-side tool? | Contracts, disclosures, provider approvals. |
| Payments | Is fien.si a merchant using a payment gateway or acting as payment aggregator? | RBI/payment counsel review, gateway terms, reconciliation records. |
| KYC | What KYC data is collected, retained and shared? | Provider contracts, consent text, retention policy. |
| DPDP/privacy | Are consent, notice, data minimization and grievance processes implemented? | Privacy notice, consent logs, DSAR process. |
| Cybersecurity | Do incident reporting, logging, vulnerability management and access controls meet applicable obligations? | Runbooks, incident log, security test reports. |
| AI governance | Are AI limitations, advice boundaries, monitoring and user feedback implemented? | Prompt policies, eval reports, audit logs. |
| Marketing | Are claims, performance statements and risk disclosures reviewed? | Approved copy, disclaimer version, campaign approvals. |


## Launch gate

No live-money/live-order launch until legal/compliance has signed the exact product flows, copy, provider roles and evidence requirements.
