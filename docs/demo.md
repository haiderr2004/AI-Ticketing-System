# Record a 100-second support case

Use a clean browser window, hide personal tabs, silence notifications and set the capture to 1080p if available. Open demo/SupportOps.html locally. Keep one terminal ready with python3 demo/try_ticket.py. Use the project window only. No real ticket data, settings files or keys should appear.

| Time | On screen | Suggested narration |
|---|---|---|
| 0–12 s | False alarm | “A request to download a guide was flagged as an urgent infrastructure issue. The old rules matched the word down inside download.” |
| 12–25 s | Outage | “I separated the type of request from its impact. A VPN setup question is low priority. An entire office losing access is critical.” |
| 25–43 s | Live terminal. Type “My tunnel disconnects every minute” | “This is a live local prediction. With no direct keyword match, Python looks for a similar resolved example. It shows the matching words and a troubleshooting guide.” |
| 43–55 s | Similar case | “This screen replays the results. The similarity score measures text overlap. It doesn't tell me that the diagnosis is correct.” |
| 55–78 s | Wrong queue. Select email_calendar and enter “Bounced messages, not a Teams app issue”. Save and expand review history. | “Here it got the queue wrong. The user meant two groups of people. I can override the suggestion and explain why.” |
| 78–91 s | Evaluation | “On 24 synthetic development tickets, exact category and priority matches went from 12 to 21. Three examples still need review.” |
| 91–100 s | Export review | “I can export the decisions and use the mistakes to design the next test. This demo has no permission to change accounts.” |

If using a live model later, identify it by its verified model ID and show one validated output plus a fallback. Never describe the offline run as a Qwen demonstration. Reset clears session decisions. Export first.
