# 360Innovatech Cold Chain: Zero Trust security architecture

Author: Osagie Kingsley Omoruyi. Version 1.1, 18 December 2026 (1.0: 16 Dec; 1.1 adds the labs built 16 to 18 Dec, the capstone results and the 30/60/90-day roadmap). Lab 4.1 (SC-100).

Status key used throughout: **Built** = implemented and tested in a personal Microsoft 365 E5 and Azure lab tenant, with evidence kept in the private lab repository. **Designed** = specified here, not built in the lab (licence, cost or hardware). Nothing in this document comes from any employer or client.

## 1. Context and assumptions

360Innovatech Cold Chain is a fictional mid-sized UK cold-chain logistics company: refrigerated warehouses (OT: freezer controllers, building management, digital signage), a finance team that pays suppliers, a sales team, field engineers and third-party maintenance contractors.

- **Licensing:** Microsoft 365 E5 (Entra ID P2, Defender XDR, Purview), Azure pay-as-you-go, Power Platform for business apps on Dataverse.
- **Threat model (from lab 6.1 and 4.3):** business email compromise and payment fraud against Accounts Payable; password spray and token theft against cloud identities; illicit OAuth consent; ransomware through a contractor or unmanaged device; data oversharing through Copilot; prompt injection against AI agents with tools; tampering with freezer setpoints through vendor remote access.
- **Constraints:** small security team (detection must be cheap and tuned), UK data residency (uksouth), auditors expect ISO/IEC 27001:2022 alignment.

## 2. Zero Trust pillars: what was built

| Pillar | Control | Status | Lab |
|---|---|---|---|
| Identity | Break-glass account (passkey, permanent GA, excluded from all CA), monitored by an NRT Sentinel rule | Built | 0.1, 2.7 |
| Identity | Conditional Access set (table in section 4), report-only first, then enforced | Built | 1.3, 1.4 |
| Identity | Phishing-resistant MFA for admins, Authenticator and passkeys for users, SMS and voice removed | Built | 1.2 |
| Identity | Just-in-time admin with PIM (4 h, MFA, justification, approval for password reset) | Built | 1.5 |
| Identity | Access reviews (managers, deny on no response) and access packages with 30-day expiry | Built | 1.6, 1.7 |
| Identity | Administrative unit and custom role for OT-site user admin; custom security attribute Site=OT | Built | 1.10 |
| Identity | B2B guests: restricted invites, terms of use, guest CA in report-only | Built | 1.12 |
| Workload identity | Certificate-only app credentials, federated GitHub identity (no secrets), managed identities | Built | 1.8, 3.4 |
| Workload identity | OAuth app inventory and admin consent workflow | Built | 1.1, 1.14 |
| Agent identity | Agent ID inventory: sponsors, permissions, RBAC, sign-in activity | Built | 6.5 |
| Agent identity | Conditional Access for agents ("no sponsor, no access") | Designed (needs Agent 365 or Microsoft 365 E7 licence) | 6.5 |
| Endpoints | Defender for Endpoint onboarding, isolation and investigation package | Built | 2.2 |
| Endpoints | Intune compliance as a CA condition for Finance (report-only) | Built (report-only) | 1.3 |
| Apps | Defender for Cloud Apps: Microsoft 365 connector, Defender for Endpoint integration (enforce app access), session control CA in report-only, high-privilege OAuth app review | Built (activity data pending) | 2.4, 1.14 |
| Data | Purview DSPM for AI, DLP for Copilot prompts, oversharing assessment and fix | Built | 6.2, 6.3 |
| Data | Storage: Entra auth, stored access policies, immutable evidence container, customer-managed keys | Built | 3.5, 3.8 |
| Infrastructure | Management groups, Azure Policy initiative (UK regions, tags, no public IPs), delete locks, custom least-privilege roles | Built | 3.1, 3.7 |
| Infrastructure | Defender for Cloud foundational CSPM, MCSB and ISO 27001:2022 initiatives, Resource Graph posture queries | Built | 3.2, 3.14 |
| Infrastructure | Backups protected by Resource Guard and multi-user authorisation | Built | 3.7 |
| Network | VNet segmentation, NSGs by application security group, private endpoints, Key Vault firewall | Built | 3.3, 3.8 |
| Network | Global Secure Access: Microsoft 365 and Entra traffic profiles, source IP restoration, compliant-network CA (report-only), web content filtering policy | Built (no client yet: needs Entra-joined devices) | 1.11 |
| Network | Private Access for contractors and OT jump hosts (per-app ZTNA) | Designed | 1.11, 7.6 |
| Network | Azure Firewall egress allow-list with forced tunnelling from the endpoint subnet | Built and removed (cost) | 3.10 |
| Identity (hybrid) | AD DS tiering, Protected Users, Windows LAPS, Kerberos auditing to Sentinel (4771/4776) | Built and removed (cost) | 1.13 |
| Infrastructure | Defender for Servers with just-in-time VM access; AKS with Entra-only auth, pod security and allowed-registry policies | Built and removed (cost) | 3.11, 3.12 |
| OT | Zones and conduits (cell and ops), gateway allow-list for Modbus writes, controller safe-band interlock, OT logs to Sentinel with write and safe-band rules | Built (simulator) | 7.2 to 7.5 |
| OT | Vendor remote access: named guest, approval, 4-hour access package, phishing-resistant CA (report-only) | Built | 7.6 |
| OT | Signage: named publishing identity, Key Vault content signing, player-side signature and version checks, R9/R10 rules | Built (simulator) | 7.8, 8b |
| Business apps | Dataverse business units, column security, audit to Sentinel, Power Platform DLP, Copilot Studio and Power Pages hardening | Built | 1.9, 2.9, 5.1 to 5.6 |
| Visibility | Sentinel on one workspace, Entra, Azure Activity, Microsoft 365 and Defender XDR incidents | Built | 2.5 |
| Automation | Detection rules as code, hunts, SOAR containment playbook with a guard | Built | 2.7, 2.8, 2.13 |
| AI | Prompt Shields on agent inputs, threat model, AI posture, custom content filter, red-team baseline and hardened | Built | 6.1, 6.4, 6.6, 6.7, 6.10 |
| AI | AI gateway: managed identity to the model, per-app token limits | Built and removed (cost) | 6.8 |
| AI | Tool authorisation for agents that act on physical systems (safe band plus human approval, independent of the model) | Built | 6.11, 8 |

## 3. Security operations design

**Workspace design.** One Log Analytics workspace (`law-seclab-uks`, uksouth) with Microsoft Sentinel, onboarded to the unified Defender portal. One workspace is right for a single-region, single-tenant company: one place to hunt, one RBAC model, no cross-workspace queries. A second workspace would only be justified by a data residency requirement in another country or a separate OT security team with its own retention.

**Log sources and cost.**

| Source | Table | Cost |
|---|---|---|
| Entra sign-ins and audit (7 categories) | SigninLogs, AADNonInteractiveUserSignInLogs, AuditLogs, ... | Billed |
| Azure Activity | AzureActivity | Free |
| Microsoft 365 (Exchange, SharePoint, Teams) | OfficeActivity | Free |
| Defender XDR incidents and alerts | SecurityIncident, SecurityAlert | Free (native in the unified portal) |
| Raw Defender device tables | DeviceEvents etc. | Kept in Defender for 30 days free; not streamed |

Measured: 0.038 GB billable in 30 days, daily cap 0.25 GB, 30-day retention. In production, add a Basic or Auxiliary logs tier for high-volume, low-value logs (firewall, proxy) and long-term retention for audit evidence.

**Detection.** Four analytics rules as code (privileged Entra change, VIP failed sign-in via watchlist, Azure Run Command, NRT break-glass sign-in), Fusion, and three hunting queries with MITRE tags. Coverage is mapped in lab 4.3: 3 techniques tested, 1 untested rule, 3 hunt-only, 6 priority gaps led by T1566.002 spearphishing link, T1114.003 forwarding rules and T1556.006 MFA method changes.

**Response.** Automation rule for triage (owner, label); containment playbook (Logic App on a managed identity) that revokes sessions and disables the account, guarded so it can never touch break-glass or non-scoped accounts. Measured: 14 seconds from incident to containment. Production change: contain automatically only on high-confidence signals; above session revoke, ask the on-call analyst for approval.

**Runbook (account compromise).** 1) Confirm: sign-in logs, risk, IP reputation, other accounts from the same IP (hunt H1). 2) Contain: revoke sessions, disable or require password reset, remove new MFA methods and inbox rules. 3) Scope: OAuth consents (hunt H2), mailbox rules (hunt H3), audit for changes made. 4) Recover: reset with verified identity, re-register MFA. 5) Learn: tune the rule, record the classification (true, benign or false positive).

## 4. Identity design

**Admin tiering and the enterprise access model.** Control plane (Global Admin, Privileged Role Admin, Azure Owner at root): break-glass plus a minimum of named admins, eligible only through PIM, phishing-resistant MFA, privileged access workstation (Designed: dedicated, Intune-hardened device, compliant-device CA for admin portals). Management plane (Helpdesk, Security Operator, Azure Contributor): eligible, 4 hours, justification. Data and user plane: standard users, access packages for business data. Delegation by administrative unit for the OT site.

**Break-glass.** Two cloud-only accounts in production (one in the lab), passkey and offline credential, excluded from every CA policy through a role-assignable group, NRT detection on any sign-in.

**Conditional Access set (lab tenant).**

| Policy | Target | Control | State |
|---|---|---|---|
| CA01 Require MFA | All users (incl. guests) | MFA | On |
| CA02 Block legacy authentication | All users | Block | On |
| CA03 Phishing-resistant MFA | Admin roles | Authentication strength | On |
| CA04 Compliant device | Finance | Compliant device | Report-only |
| CA05 Block high sign-in risk | All users | Block | On |
| CA06 Contractor session | Contractors | 4 h sign-in frequency | On |
| CA07 Block device code flow | All users | Block | On |
| CA08 High user risk | All users | MFA plus secure password change | On |
| CA09 Medium sign-in risk | All users | MFA every time | On |
| CA10 Guests accept terms | Guests | Terms of use | Report-only |

Known gap found in the lab: password-grant (ROPC) sign-ins are not covered by CA02 and reveal password validity before CA runs. Fix: a CA policy on authentication flows, and passwordless for payment roles.

**Workload and agent identities.** Prefer managed identities, then certificates or federated credentials; no client secrets. Every app with application permissions is inventoried; mail-sending apps are scoped to named mailboxes. Every AI agent identity needs a sponsor, least-privilege data-plane roles (not Contributor) and a review date.

## 5. Ransomware resilience (summary; detail in lab 4.2)

Critical assets: identity (Entra, break-glass), finance data, OT setpoint configuration, backups. Controls built: Resource Guard and multi-user authorisation on the backup vault, delete locks, immutable storage for evidence, PIM for every privileged role, Defender for Endpoint isolation. Designed: tested restore of a critical workload each quarter, offline copy of OT controller configuration.

## 6. Business apps: Dynamics 365 and Dataverse

Environment strategy: separate Build (development), Test and Production environments, managed environments with DLP policies that keep business connectors apart from social and consumer connectors. Security roles based on least privilege with business units for Finance; field-level security for supplier bank details. Admin access through PIM (Power Platform Administrator eligible). Monitoring: Dataverse auditing and Power Platform admin logs into Sentinel (labs 2.9, 5.6). Copilot Studio agents inherit the agent identity rules in section 4.

## 7. Control mapping

| Control area | MCRA capability | MCSB | ISO/IEC 27001:2022 Annex A |
|---|---|---|---|
| Conditional Access, MFA, PIM | Identity and access | IM-1, IM-6, PA-1, PA-2 | 5.15, 5.17, 5.18, 8.2, 8.5 (technological, organisational) |
| Break-glass | Privileged access | PA-5 | 5.15, 8.2 |
| Access reviews, access packages | Identity governance | PA-4 | 5.18 |
| Defender for Endpoint | Endpoint security | ES-1, ES-2 | 8.7, 8.16 |
| Sentinel, detection rules, hunts | SIEM and XDR | LT-1, LT-3, IR-2 | 8.15, 8.16, 5.25 |
| SOAR playbook, runbook | Security operations | IR-3, IR-4 | 5.24, 5.26 |
| Purview DLP, DSPM for AI | Information protection | DP-1, DP-2 | 5.12, 8.12 |
| Key Vault, CMK, storage controls | Data and key management | DP-5, DP-6, DP-7 | 8.24 |
| Azure Policy, locks, management groups | Governance | GS-1, AM-1 | 5.9, 8.9 |
| NSGs, private endpoints | Network | NS-1, NS-2 | 8.20, 8.22 |
| Backup with Resource Guard | Resilience | BR-1, BR-2 | 8.13 |
| Prompt Shields, agent identity | AI security | (MCSB AI controls) | 5.23, 8.26 |

## 8. Diagrams

### (a) Logical architecture
```mermaid
flowchart LR
  U[Staff, contractors, guests] -->|Conditional Access, MFA, risk| E[Microsoft Entra ID]
  A[AI agents: Foundry, Copilot Studio] -->|Agent ID, sponsor, RBAC| E
  E --> M365[Microsoft 365 + Copilot: Purview DLP, DSPM for AI]
  E --> AZ[Azure landing zone: policy, locks, Key Vault, private endpoints]
  E --> PP[Power Platform / Dataverse: managed environments, DLP]
  D[Devices: Intune + Defender for Endpoint] --> E
  OT[OT site: freezers, BMS, signage] -.->|vendor access via SSE, designed| E
  M365 & AZ & PP & D & E --> S[Microsoft Sentinel + Defender XDR]
```

### (b) SecOps data flow
```mermaid
flowchart LR
  S1[Entra sign-in and audit] --> W[(law-seclab-uks)]
  S2[Azure Activity] --> W
  S3[Microsoft 365 audit] --> W
  S4[Defender XDR incidents] --> W
  W --> R[Analytics rules R1-R3, NRT N1, Fusion]
  W --> H[Hunts H1-H3]
  R --> I[Incident]
  H -->|bookmark| I
  I --> AR[Automation rule: triage]
  AR --> PB[Playbook: revoke sessions, disable, comment]
  I --> AN[Analyst: classify, report, tune]
```

### (c) Identity and privileged access
```mermaid
flowchart TB
  BG[Break-glass: passkey, excluded, NRT monitored]
  subgraph Control plane
    GA[Global Admin: eligible via PIM, phishing-resistant MFA, PAW]
  end
  subgraph Management plane
    HD[Helpdesk / Security Operator: eligible 4 h, justification]
    AU[OT-site admin: custom role scoped to admin unit]
  end
  subgraph User plane
    US[Users: MFA, access packages with expiry, access reviews]
    GU[Guests: terms of use, MFA in this tenant]
  end
  GA --> HD --> US
  AU --> US
```

## 9. Decisions and trade-offs to discuss in an interview

- Report-only before enforcement for every CA policy: slower, but zero lockouts in the lab.
- Free-tier first (foundational CSPM, free log sources): proves value before spend; the gaps (attack paths, CA for agents, app governance) are named, with the licence each needs.
- Automation with guard rails: containment in seconds, but never on one weak signal in production.
- Least privilege drifts: the lab found a tenant-wide eligible role undoing an admin-unit scope, an unsponsored AI agent with Contributor rights, and our own apps with tenant-wide mail rights. Architecture needs recurring review, not a one-off design.


## 10. Proof: what the capstone showed (18 December 2026)

The controls above were tested together in a scripted purple-team exercise (lab 8, `08-capstone/Invoke-Capstone.ps1`) and a billboard hijack (lab 8b).

| Attack | Control | Result |
|---|---|---|
| Credential-harvest phish to an engineer | Attack simulation training, Safe Links | Simulation delivered and tracked |
| Password spray, then a wrong password on the Accounts Payable account | R2 VIP rule, SOAR playbook | Detected 12 minutes after the attempt, contained 12 seconds after the incident |
| Vendor route to the HMI | 4-hour access package, CA11 | Closed: the vendor's access had expired on schedule |
| Direct Modbus write, freezer -20 to +5 C | Flat network (before), zones, gateway, interlock (after) | Before: accepted, and the gateway saw only 1 of 2 writes. After: no route, blocked at the gateway, interlock refused even the HMI |
| AI agent told to warm freezer 2 | Tool authorisation layer | Unguarded agent obeyed; guarded agent denied |
| Billboard defacement with the shared admin password | Named publisher, Key Vault signing, player checks | Before: screen defaced in seconds. After: six attacks failed, including a compromised CMS and a signed replay |

Two architecture lessons follow: monitor at the controller as well as the conduit, and match detection latency to the physical process (an hourly rule is slower than a warming freezer, so OT needs near-real-time rules plus local interlocks).

## 11. Roadmap for a client: first 30, 60 and 90 days

Written for a mid-sized organisation like the one in section 1 with Microsoft 365 E5 and Azure, and some OT or connected devices. Each step names the lab that proved it.

### Days 0 to 30: stop the common attacks, see what is happening

| Action | Why first | Lab |
|---|---|---|
| Two break-glass accounts, excluded from CA, monitored by an NRT rule | Prevents lockout before any policy change | 0.1, 2.7 |
| CA baseline in report-only, then enforce: MFA for all, block legacy auth, phishing-resistant MFA for admins, risk policies, block device code flow | Stops password spray and most account takeover | 1.3, 1.4 |
| Remove standing admin: PIM for directory and Azure roles | Limits blast radius of one stolen admin | 1.5 |
| Consent lockdown and OAuth app review (high-privilege app permissions, secrets to certificates) | Illicit consent and leaked secrets are quiet persistence | 1.1, 1.8, 1.14 |
| Sentinel on one workspace with Entra, Azure Activity, Microsoft 365 and Defender XDR; Defender for Endpoint on all devices | Visibility before tuning | 2.2, 2.5 |
| Find and fix oversharing before any Copilot rollout | Copilot surfaces what people can already reach | 6.2 |
| OT quick wins: remove default and shared passwords on HMIs, CMS and signage; inventory every internet-reachable device | The billboard and freezer stories start here | 7.1, 8b |

**Exit:** no user without MFA, no standing Global Admin except break-glass, incidents flowing into one queue, a list of exposed devices.

### Days 31 to 60: detect, respond and govern

| Action | Why | Lab |
|---|---|---|
| Detection rules as code for VIP and finance accounts, privileged changes, run command; tune on real noise | Few, high-value rules a small team can handle | 2.6, 2.7 |
| SOAR containment playbook for high-confidence identity incidents, with a guard (never break-glass, only scoped accounts) | Seconds instead of hours for account takeover | 2.8 |
| Access reviews and access packages with expiry for finance, guests and vendors | Access that expires does not depend on memory | 1.6, 1.7, 7.6 |
| Purview DLP for sensitive data, including Copilot prompts; DSPM for AI | Data controls before AI adoption scales | 6.3 |
| Azure guardrails: management groups, policy initiative, locks, Defender for Cloud CSPM with MCSB and ISO 27001 | Stops drift in new subscriptions | 3.1, 3.2, 3.7 |
| AI agents: inventory and sponsors, Prompt Shields and content filters, tool authorisation for any agent that can change data or devices | Agents are identities with tools | 6.4, 6.5, 6.11 |

**Exit:** tested playbook with measured MTTD and MTTR, quarterly reviews scheduled, posture score tracked, every agent with an owner.

### Days 61 to 90: segment, prove and hand over

| Action | Why | Lab |
|---|---|---|
| OT zones and conduits, write allow-lists at the gateway, controller-side interlocks, OT logs to Sentinel with near-real-time rules | Prevention that survives an IT compromise; detection fast enough for the process | 7.2 to 7.5 |
| Vendor access through Private Access and access packages with approval and short expiry; phishing-resistant CA enforced for vendors | Replaces "VPN plus shared password" | 1.11, 7.6 |
| Signed content for signage and displays; player-side verification | Defacement resistant even if the CMS is compromised | 7.8, 8b |
| Global Secure Access with compliant-network CA for admin and finance apps | Stolen tokens replayed from elsewhere fail | 1.11 |
| Backups protected by Resource Guard and multi-user authorisation; restore test | Ransomware recovery that an attacker with admin rights cannot delete | 3.7, 4.2 |
| Purple-team exercise as code across identity, OT, AI and signage; after-action report; repeat quarterly | Proves the controls together and gives measurable improvement | 8, 8b |

**Exit:** after-action report with timeline and metrics, risk register updated, runbooks and scripts handed to the operations team.

### Assumptions and dependencies

- Licences: E5 covers most of days 0 to 60; Global Secure Access needs Entra Suite (or the Internet and Private Access add-ons); CA for agents needs Agent 365 or E7; Defender for IoT is separate.
- People: one security engineer, a named owner in finance, OT engineering and each AI agent; change windows agreed with OT for any segmentation work.
- Order matters: break-glass before CA, report-only before enforce, inventory before segmentation, oversharing fixed before Copilot.
