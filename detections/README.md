# Detections

Microsoft Sentinel analytics rules used in the two exercises, as KQL. Table and watchlist names are generic here (the lab used prefixed names). Each rule ran as a scheduled rule with incident creation and alert grouping.

| Rule | Detects | Frequency | ATT&CK |
|---|---|---|---|
| R2 | Failed sign-in by a high-value (VIP) account | 15 min | T1110 |
| R7 | Modbus write to the setpoint from anything but the HMI | 1 h | ICS T0855, T0836 |
| R8 | Setpoint outside the safe band | 1 h | ICS T0836 |
| R9 | Signage content published by a shared or non-publisher account, or unsigned | 1 h | T1491.002, T1078.001 |
| R10 | Signage tamper attempts (denied, failed, rejected) | 1 h | T1491 |

Lesson from the exercise: R7 and R8 at one hour are slower than the physical process they protect. In production, run OT rules as near-real-time rules and keep a controller-side interlock.
