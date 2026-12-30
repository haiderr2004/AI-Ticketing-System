# From a ticket to a handoff

These are fictional exercises. Each separates what the software returned from what a technician still needs to verify. Run `python3 demo/try_ticket.py` and paste the quoted text.

## Remote access

> My tunnel disconnects every minute

The router returned **networking · medium · Infrastructure Team**. The closest case shared “tunnel”, “disconnects” and “minute”. Its similarity score of 0.77 measures vocabulary overlap. It cannot tell us whether the VPN gateway is healthy.

**Reply to the user**

> When the VPN drops, can you still load a public website? Please tell me the time of the next disconnect and whether anyone else on your team sees it.

**Next decision** · If public sites fail too, start with the local connection. If the tunnel stays up and only internal names fail, compare name resolution with the approved internal service address. If several users lost access together, check monitoring and the incident queue before opening another incident.

**Handoff draft** · One user reports repeated tunnel disconnects. Scope, timestamps and local connectivity are unconfirmed. Please compare the reported time with gateway session logs once available. No configuration changes made.

## Sign-in after replacing a phone

> Authenticator prompts repeat since I changed phones.

The router returned **access_request · medium · Help Desk** and guide **KB-MFA-001**. A new phone is a clue. It does not prove that the person requesting an account change owns the account.

**Reply to the user**

> Did you start the sign-in that caused the prompt? If you don’t recognize it, decline it. Please share the approximate time and application name. Keep any verification codes private.

**Next decision** · Escalate unexpected prompts for security review. For a recognized sign-in, verify identity through the approved process, then compare the sign-in result, authentication method and applicable access policy. Preserve policy evidence before considering a registration change.

**Handoff draft** · User reports repeated prompts after a device change. Awaiting confirmation that the sign-ins were intentional. No MFA reset performed. Request a review of sign-in events and registration status by an authorized analyst.

## A wrong queue

Open **Wrong queue** in the [review demo](../demo/SupportOps.html). The phrase “across two teams” describes who is affected. The stronger clue is that messages bounce back. Select `email_calendar` and record that reasoning. Request the non-delivery error code and determine whether the failures affect internal or external recipients. Leave the cause open until you have evidence.

[Evaluation notes](evaluation.md) · [Documentation](README.md)
