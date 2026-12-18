# After-action report: Billboard hijack

**Exercise date:** 18 December 2026
**Author:** Osagie Kingsley Omoruyi
**Type:** lab reproduction of the digital billboard hijacks seen in the news (explicit or political content on public screens). Everything ran in Docker on an internal network: a signage CMS, a player that renders the screen, a legitimate publisher and an attacker container. The defacement was a red "UNAUTHORISED CONTENT" placeholder, never real imagery. No real display was scanned or touched.

## 1. Summary

As found, the CMS had a public admin page with a shared admin/admin account. The attacker signed in with it and the screen showed "UNAUTHORISED CONTENT" within seconds; nothing blocked or flagged it. After hardening (shared login disabled, a named publisher identity, content signed with a key held in Azure Key Vault, and a player that checks the signature and the version itself), six attacks failed. Two of them show why the screen must check for itself: content written straight into a compromised CMS server was rejected by the player, and a replay of a genuinely signed older message was accepted by the CMS but rejected by the player. Two Microsoft Sentinel rules now flag shared-account or unsigned publishing and any tamper attempt.

## 2. Results

| Phase | Attempt | Result |
|---|---|---|
| As found | Staff publish v1 with the shared admin account | Displayed |
| As found | Attacker signs in with admin/admin and publishes the defacement | **Displayed: screen defaced** |
| Hardened | Publisher publishes v3 with its token and a Key Vault signature | Displayed |
| Hardened | H1 shared admin/admin login | 403: shared login disabled |
| Hardened | H2 publish with no token | 401: not a publisher |
| Hardened | H3 stolen publisher token, unsigned content | 400: must be signed |
| Hardened | H4 stolen token, attacker signs with own key | 400: signature invalid |
| Hardened | H5 CMS server compromised, content file overwritten | **Player rejected: signature missing** |
| Hardened | H6 replay of signed v3 after v4 | **CMS accepted (valid signature); player rejected: version 3 is not newer than 4** |
| Hardened | Screen after all attacks | Legitimate v4 |

Screens: open the files in `screens/` in a browser (1 legitimate, 2 defaced, 3 hardened legitimate, 4 after all attacks).

## 3. Controls and why each matters

| Control | Stops | Real-world equivalent |
|---|---|---|
| No shared or default accounts | The usual way in (T1078.001) | Entra ID sign-in for the CMS, UK PSTI ban on default passwords |
| Named publisher identity with MFA, Conditional Access and just-in-time rights | Stolen or guessed passwords | PIM-eligible "Signage publishers" group |
| Content signed by a non-exportable key | Anyone without the key, even with CMS access | Azure Key Vault or an HSM, signing in the publishing workflow |
| Player verifies signature and version | Compromised CMS, CDN or network; replay of old content | Pinned public key and last version in protected storage (TPM) |
| Detection rules R9 and R10 | Silent misuse and probing | Microsoft Sentinel on CMS and player logs |

## 4. Gaps and next steps

- The publisher token stands in for an Entra-issued token; a real build puts the CMS behind Entra authentication with Conditional Access and a publishing approval step.
- The player keeps its last version in memory; on a real device it must survive a restart, or replay protection resets.
- Add "published outside the schedule" to R9; add key rotation and a signed key list for revocation.

## 5. Lesson

The billboard stories need no clever malware: an exposed admin page and a shared password are enough. Fix the identity, sign the content, and make the screen check for itself; then even a fully compromised CMS cannot change what the public sees.
