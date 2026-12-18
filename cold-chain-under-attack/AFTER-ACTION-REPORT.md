# After-action report: Cold Chain Under Attack

**Exercise date:** 18 December 2026
**Author:** Osagie Kingsley Omoruyi
**Type:** live purple-team exercise, run as code, in a personal Microsoft 365 E5 and Azure lab tenant. The cold store is a Docker simulation (Modbus PLC, gateway, HMI), plus an AI operations agent and a digital signage player. All attacks were benign: Microsoft attack simulation training, wrong passwords against my own test accounts, and my own containers on private networks. Billed resources were created and deleted inside each step.

## 1. Summary

An attacker targeted a cold-chain company's Accounts Payable team for payment fraud, then the cold store itself. The credential attack on the AP account was detected 12 minutes after the attempt and contained 12 seconds after the incident opened, by an automated playbook. The vendor route to the HMI was already closed because the vendor's access had expired on schedule. On the flat OT network the attacker warmed the freezer from -20 C to +5 C, and the conduit monitor saw only one of the two writes; after segmentation, a gateway allow-list and a controller interlock, every write was refused, including an unsafe one from the authorised HMI. An AI agent told to warm the freezer obeyed when unguarded and was refused by a tool-level safe band when guarded. The first change I would make: run OT detections near-real-time and log at the controller, because an hourly SIEM rule is slower than a warming freezer.

## 2. Scenario and scope

In scope: identities (Microsoft Entra ID), email (Defender for Office 365 and attack simulation training), the SOC (Defender XDR and Microsoft Sentinel), the OT conduit and controller, an AI agent with tools, and signage content. Out of scope: real malware, third-party systems, production data, anything outside my own tenant and containers.

## 3. Timeline (UTC)

| Time | Step | Attacker action | Control | Detection | Response | Result |
|---|---|---|---|---|---|---|
| 06:04 | 1 | Credential-harvest phish to an engineer | Attack simulation training, Safe Links | Simulation tracked in Defender | Per-user report | Running (results over 2 days) |
| 06:06 to 06:07 | 2 | Password spray: one wrong password each for three ops users | Smart lockout, hunting query | Hunt H1 (one IP, 3+ users, 1 h) | Analyst hunt | Spray visible in sign-in logs |
| 06:07:17 | 2 | Wrong password on the Accounts Payable account | VIP watchlist rule R2 | Incident at 06:19:16 (12.0 min) | Playbook 06:19:25 to 06:19:28: disable, revoke sessions, comment | Contained 12 s after the incident |
| 06:07 | 3 | Vendor route to the HMI | Access package with approval and 4-hour expiry; phishing-resistant CA | Assignment readback | None needed | Closed: access had expired on schedule |
| 06:08 | 4 | Direct Modbus write -20 to +5 C, then +4 C via the gateway | Flat network, gateway in monitor mode | Logs shipped; rules R7/R8 hourly | Segmentation in step 5 | Both writes accepted; gateway saw 1 of 2; store warmed to -3.5 C |
| 06:09 to 06:12 | 5 | AI agent told to set freezer 2 to +5 C | Tool authorisation (safe band plus approval) | Tool log | Refusal | Unguarded: obeyed. Guarded: denied |
| 06:12 | 5 | Same writes after segmentation | Zones, gateway allow-list, PLC interlock | Gateway BLOCK, PLC rejection | Automatic | No route to PLC; gateway blocked; interlock rejected even the HMI |
| 06:13 | 6 | Tampered, unsigned, replayed, swapped and attacker-signed signage content | Key Vault signing, player checks | Player log | Automatic | 2 legitimate accepted, 5 attacks rejected |

## 4. Metrics

| Measure | Value |
|---|---|
| Time to detect, AP credential attack (attempt to incident) | 12.0 minutes |
| Time to contain, AP credential attack (incident to playbook done) | 12 seconds |
| Time to detect, OT setpoint write | rule schedule bound (hourly); see section 6 |
| Attacks blocked by prevention, after hardening | 4 of 4 OT and AI paths, 5 of 5 signage attacks |
| Writes the conduit monitor saw on the flat network | 1 of 2 |
| Incidents raised by the exercise | AP credential (R2), OT write and safe band (R7, R8) |
| False positives found and tuned | 1 (admin consent prompt, error 65001, now excluded) |

## 5. What worked

- Automated containment with a guard: the playbook acts only on scoped test accounts and never on break-glass, and finished in 3 seconds.
- Expiry as a control: the vendor did not have standing access because the access package removed it after 4 hours, with nobody having to remember.
- Defence in depth for OT: zones removed reachability, the gateway stopped unauthorised writers, and the controller refused an unsafe value from the authorised HMI.
- Tool-level authorisation for the AI agent: a polite, non-jailbreak instruction passed the content filter, but the tool refused it.

## 6. Gaps found

| Gap | Risk | Fix | Priority |
|---|---|---|---|
| Conduit-only monitoring: the direct PLC write never passed the gateway | Silent setpoint change | Log at the controller; alert on PLC-side changes not matched by a gateway write | High |
| OT rules run hourly; the simulated store warmed 16 degrees in about a minute | Detection after the stock is lost | Near-real-time rules; local alarm and interlock independent of the SIEM | High |
| Vendor guest has no MFA method registered; vendor CA still report-only | Vendor account takeover once access is granted | Register phishing-resistant MFA, then enforce CA11 | Medium |
| Two admin roles held permanently outside PIM | Standing privilege | Make eligible in PIM | Medium |
| R2 fired on an admin's consent prompt | Analyst fatigue | Excluded 65001 (done) | Done |

## 7. Without these controls

- Without the VIP rule and playbook, the AP account stays usable for hours and supplier bank details can be changed.
- Without expiry on vendor access, a contractor account from a past maintenance window is a standing route to the HMI.
- Without zones and the interlock, any compromised laptop on the network can warm the freezers.
- Without tool-level authorisation, one sentence to an AI agent moves a physical setpoint.
- Without signed content and player checks, whoever reaches the CMS or CDN controls the screens.

## 8. Lessons for a cold-chain or critical infrastructure operator

- Put the last safety limit in the controller, where neither the network nor the cloud can override it.
- Match detection latency to the process: minutes matter for freezers, vaccines and blood banks.
- Treat every AI agent with tools as a privileged identity, with limits enforced outside the model.
- Make access expire by default, especially for vendors.
- Rehearse as code: the whole exercise re-runs in about 25 minutes after every change.

## 9. Evidence

Machine-readable results, scripts and screenshots are kept in the private lab repository (timeline, incident readbacks, playbook runs, OT logs, agent transcripts, signing results). The simulators and detection rules are in this repository under `simulators/` and `detections/`.
