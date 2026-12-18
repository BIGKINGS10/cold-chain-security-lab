# Securing a cold chain end to end: identity, SOC, OT, AI agents and digital signage

Portfolio of Osagie Kingsley Omoruyi, security engineer (SC-300, SC-500, SC-100). Built in a personal Microsoft 365 E5 and Azure lab, December 2026.

The plan started from two kinds of attack in the news: someone takes over a public digital billboard, or pushes up the temperature of a freezer or a blood bank fridge. They rarely need clever malware: an exposed portal, a shared password and no monitoring are enough. This repository shows both attacks reproduced in a lab, the controls that stop them, and the architecture that ties them together.

| Piece | What it shows |
|---|---|
| [Cold Chain Under Attack](cold-chain-under-attack/AFTER-ACTION-REPORT.md) | Purple-team exercise run as code: phish, password spray, Accounts Payable account contained 12 seconds after the incident, vendor route closed by expiry, freezer setpoint attack on a flat OT network, AI agent misuse, segmentation and interlock |
| [Billboard hijack](billboard-hijack/AFTER-ACTION-REPORT.md) | A screen defaced in seconds with a shared admin password; then six attacks defeated by a named publisher, Key Vault signing and player-side checks |
| [Zero Trust architecture](architecture/zero-trust-architecture.md) | The design behind both: identity, endpoints, data, infrastructure, network, OT, AI, SecOps, control mapping and a 30/60/90-day roadmap |
| [Detections](detections/) | Microsoft Sentinel KQL rules used in the exercises |
| [Simulators](simulators/) | The Docker cold store (Modbus PLC, gateway, HMI) and signage system (CMS, player) |

## Headline results

- Accounts Payable credential attack: detected in 12 minutes, contained in 12 seconds by a guarded playbook.
- Flat OT network: the attacker warmed the freezer from -20 C to +5 C and the conduit monitor saw only one of two writes. Segmented: every write refused, including an unsafe one from the authorised HMI.
- AI agent: obeyed a request to warm the freezer when unguarded; refused by a tool-level safe band when guarded.
- Billboard: defaced in seconds as found; after hardening, a compromised CMS and a replay of a genuinely signed message were both rejected by the screen.

## Ground rules

Every attack was benign and aimed only at my own test accounts and containers: Microsoft attack simulation training, wrong passwords, and simulators on private Docker networks. No real device or display was scanned or touched. No employer or client material is used. Tenant identifiers and account names are removed.

## Run the simulators

Requires Docker. Both run on internal networks with nothing published to the host.

```
cd simulators/ot-cold-store && docker compose -f compose.flat.yml up -d --build
docker exec seclab-ot-attacker-1 python attacker.py plc 5      # write +5 C straight to the PLC
docker compose -f compose.flat.yml down && docker compose -f compose.segmented.yml up -d
docker exec seclab-ot-attacker-1 python attacker.py gw 5       # blocked by the gateway and the interlock
```

```
cd simulators/billboard && MODE=asfound VERIFY=0 docker compose up -d --build
docker exec seclab-bb-attacker-1 python client.py login admin admin   # works as found
```

The hardened billboard needs a publisher key pair in `simulators/billboard/keys/publisher.pem` (the lab used an Azure Key Vault key) and `MODE=hardened VERIFY=1 PUBLISHER_TOKEN=<token>`.

## Licence

Code: MIT. Text: CC BY 4.0.
