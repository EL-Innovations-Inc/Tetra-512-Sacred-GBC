ADDENDUM CLAUSES FOR THE EL INNOVATIONS PROPRIETARY LICENSE
(Paste the numbered clauses into the existing LICENSE file. The "Guidance" items
are posture notes, not clauses to paste.)

--------------------------------------------------------------------------------
CLAUSE A — PATENT MARKING  [add only after confirming filing status]
--------------------------------------------------------------------------------
Replace the generic patent sentence in Section 3 of the LICENSE with specific
marking once you have confirmed which filings are public:

    "The Software is protected by one or more patents and/or pending patent
     applications, including without limitation [PATENT/APPLICATION NOS.]. A
     current list is maintained at https://[your-domain]/patents (virtual
     marking)."

Do NOT list any application that is unfiled or not yet public, and confirm the
GBC's own filing status before publishing numbers or any public repository.
Virtual marking (a URL you keep current) is the low-maintenance option and lets
you update the list without re-issuing the notice.

--------------------------------------------------------------------------------
CLAUSE B — EXPORT CONTROL AND SANCTIONS
--------------------------------------------------------------------------------
    "EXPORT CONTROL. The Software may be subject to export-control and sanctions
     laws, including those of Canada. You will not export, re-export, or transfer
     the Software, or use it, in violation of such laws, and you represent that
     you are not located in, under the control of, or a national or resident of
     any jurisdiction subject to comprehensive sanctions, and are not a party with
     whom dealings are prohibited."

Given the dual-use nature of perception/sensor-fusion technology and the defense
vertical, confirm the Canadian export-control classification of the Software with
counsel before distributing internationally or into defense.

--------------------------------------------------------------------------------
CLAUSE C — THIRD-PARTY COMPONENTS / OPEN-SOURCE NOTICES
--------------------------------------------------------------------------------
    "THIRD-PARTY COMPONENTS. The Software may include or be distributed with
     third-party components that are subject to their own license terms, which
     are identified in the accompanying NOTICES file (if any). Those terms govern
     your use of those components to the extent of any conflict with this
     License."

Tetra-512 itself is zero-dependency and clean. This clause matters for your
Android builds (e.g., ML Kit, ARCore, NDK libraries), which carry their own
notice/attribution obligations. Maintain a NOTICES file listing any bundled
third-party components and their licenses when you ship those builds.

--------------------------------------------------------------------------------
CLAUSE D — U.S. GOVERNMENT / RESTRICTED RIGHTS  [only if selling to US gov]
--------------------------------------------------------------------------------
    "If acquired by or on behalf of the U.S. Government, the Software is
     'commercial computer software' and 'commercial computer software
     documentation,' and is provided with only those rights granted to all other
     end users under this License."

Include only if you pursue US federal/defense procurement.

--------------------------------------------------------------------------------
GUIDANCE 1 — TRADE-SECRET POSTURE DIFFERS BY CHANNEL (not a clause)
--------------------------------------------------------------------------------
The LICENSE asserts trade-secret protection. That assertion is fully defensible
for SOURCE CODE and for enterprise/NDA contexts. It is weaker for anything
extractable from a BINARY you distribute broadly via self-serve, because broad
public distribution erodes secrecy for what the binary reveals. Keep the clause,
but be deliberate: rely on copyright + patent + contract (the EULA) for the
self-serve binary, and reserve the trade-secret claim primarily for source and
enterprise deals. Don't publish source until the GBC's filing status is confirmed.

--------------------------------------------------------------------------------
GUIDANCE 2 — THE NOTICE IS OUTBOUND ONLY; SECURE INBOUND IP (not a clause)
--------------------------------------------------------------------------------
The LICENSE protects what leaves EL Innovations. It does nothing to confirm that
EL Innovations OWNS the IP in the first place. Before anyone other than you
touches the code:
  - Have every contractor sign an IP assignment + confidentiality agreement
    assigning all work product and improvements to EL Innovations.
  - Have any future employee covered by an invention-assignment clause.
This matters for IRAP/SR&ED (they care who owns the IP) and for any serious
licensee's due diligence. A founder-to-company IP assignment confirming your own
pre-incorporation work vests in EL Innovations is also worth having on file.

--------------------------------------------------------------------------------
GUIDANCE 3 — STANDARD CONTRACT BOILERPLATE LIVES IN THE AGREEMENTS (not the notice)
--------------------------------------------------------------------------------
Severability, entire-agreement, amendment, waiver, and assignment provisions are
correctly omitted from a one-way notice but are required in the EULA, MSA, and
enterprise license — all of which now contain them.
