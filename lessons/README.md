# Guided lab | From support request to verified decision

Work on one lesson per session. Begin with a prediction, run the experiment and keep a short note on anything that surprised you. Use fictional requests throughout.

## 1. Type a ticket (10 minutes)

Run `python3 demo/try_ticket.py`. Compare “How do I connect to the VPN?” and “Everyone lost VPN access”. Which field stayed the same? Which word changed urgency? Read [the priority function](../backend/services/routing.py). Category identifies the work. Priority reflects the impact and urgency.

## 2. Reproduce the original bug (15 minutes)

Select False alarm in the offline demo. In a Python console try `"down" in "download"`. Compare that with `from backend.services.routing import contains` and `contains("download", "down")`. Verify that “the server is down” still matches. Explain a false positive in plain language.

Run `python3 lessons/first_ticket.py` to inspect the local fallback. This teaching harness substitutes configuration, schemas and labels so no external packages are needed. It does not validate database behaviour or call a model.

## 3. Understand the local classifier (20 minutes)

Try “Tunnel disconnects every minute”, then just “tunnel”. Look at EXAMPLES and nearest in routing.py. Identify the shared terms. Why does an uncommon word carry more weight? Why require two terms and a margin over the second candidate? Describe one situation where the model should defer.

## 4. Follow one saved request (30 minutes)

Follow [NewTicket](../frontend/src/pages/NewTicket.jsx), [the API client](../frontend/src/api/client.js), [TicketCreate](../backend/models/schemas.py), [create_ticket](../backend/routers/tickets.py), [the queue](../backend/services/job_queue.py), [the worker](../backend/worker.py) and [the processor](../backend/services/ticket_processor.py). Flush allocates an ID. Commit makes the ticket and pending job durable together. A 201 response acknowledges creation, not completed triage. Try the [local API walkthrough](../docs/setup.md).

## 5. Review a generated draft (25 minutes)

Read [retrieve](../backend/services/technician_guidance.py) and [run_triage](../backend/services/llm_service.py). Point to the approved guide, untrusted ticket fields, schema validation, critical priority guard and fallback. Explain why valid JSON does not guarantee a truthful answer. Find the fake provider tests in [test_triage](../backend/tests/test_triage.py). Do not enable a live server until you can identify exactly what leaves the machine.

## 6. Be the reviewer (15 minutes)

Open case 4113. Correct its classification and explain the mistake. Export the review and check what was stored. Ask a peer to write five unseen tickets. Label them before testing and record every disagreement. Describe one improvement that could make another case worse.

## Interview checkpoint

Explain the project in 60 seconds without the code. Include the user problem, one failure, the original and revised results, a human decision and one thing you have not tested. Then reproduce one case live.
