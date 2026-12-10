# Inboxmate

A local Django inbox organizer. It classifies messages into work, meetings, job alerts, movies and entertainment, bills and finance, shopping, travel, newsletters, personal, spam, and other. Meeting dates are extracted and sent to Google Calendar through Composio when that toolkit is connected. Subscription messages are presented for an individual keep/unsubscribe decision.

## Configure

1. Create and activate a Python virtual environment, then run `pip install -r requirements.txt`.
2. Copy `.env.example` to `.env` and set `COMPOSIO_API_KEY`, `AI_API_KEY`, and `AI_MODEL` for your provider. Django loads this file when it starts. Keep `.env` private.
3. In Composio, connect Gmail and Google Calendar for the `COMPOSIO_USER_ID` above. Enable tool access for Gmail search/read/trash, unsubscribe if your Gmail toolkit exposes it, and Calendar event creation.
4. Run `python manage.py migrate` followed by `python manage.py runserver` and visit `http://127.0.0.1:8000/`.
   The dashboard and reply workspace include a decorative sakura-petal effect; it respects the visitor's reduced-motion preference.
5. Press **Sync 20 & mark read** to classify the next page of Inbox, Spam, and Sent messages, across all dates. Sync reads sender, subject, preview, and timestamp (not full message bodies), scans in batches of 20, applies an `Inboxmate/<Category>` Gmail label to new messages, and marks the fetched messages as read. Previously sorted messages are skipped; older incomplete rows are retried.
6. Use the category cards to filter the email list. It shows 10 messages per page with numbered links. The separate Subscriptions section shows only actionable subscription emails, also 10 per page, with its own numbered links.

### About the Composio MCP link

`https://connect.composio.dev/mcp` is Composio Connect's shared MCP endpoint. Add it to an MCP-compatible AI client to let that client connect apps and call tools. It is not a project API key and adding the URL by itself does not connect Gmail or Calendar to this Django process. This app currently uses Composio's Python SDK, so it needs a Composio project API key and the Gmail/Calendar accounts connected in that same Composio project. Composio recommends its SDK or a per-user MCP session endpoint when building an application. See [Composio Connect](https://docs.composio.dev/docs/composio-connect) and [Using sessions via MCP](https://docs.composio.dev/docs/sessions-via-mcp).

## Sync manually

Sync runs only when you click **Sync 20 & mark read** in the dashboard. It requires the project environment and integrations to be configured as described above; if they are missing or unavailable, the dashboard displays an error and no emails are processed. Each click processes one batch of up to 20 messages. Click again to continue through Inbox, Spam, and Sent.

## Mail handling

- Sync includes messages already in Gmail's Spam folder and shows them as Spam in the dashboard, while leaving them in Spam. Inbox messages classified as spam are moved to Trash only at confidence 0.97 or higher; uncertain messages are labeled for review and left in the inbox.
- Sync covers all dates in Gmail Inbox, Spam, and Sent, marking messages in each fetched batch as read, including messages already classified on an earlier run. It does not scan Drafts or archived mail, and does not mark the entire mailbox as read at once. Sent messages are never moved to Trash by the spam rule. Category labels do not archive messages; they remain in Inbox unless they meet the high-confidence spam rule above.
- Gmail labels use the `Inboxmate/` prefix. Existing messages categorized before this feature are not relabeled unless they are reprocessed.
- Sync uses targeted Gmail tool lookups once per batch and uses the batch-modify action to apply each category label to a group of messages in one request, reducing sync latency.
- The app never unsubscribes on its own. Each candidate has separate **Unsubscribe** and **Keep** actions. When you click **Unsubscribe**, it fetches only the message headers: RFC 8058 one-click lists receive the required HTTPS POST, ordinary HTTPS List-Unsubscribe links are opened directly, and safe public HTTPS redirects are followed with a limit. RFC 2369 `mailto` commands are sent through Gmail. Some sender pages still require browser confirmation; messages without an unsubscribe instruction must be handled through Gmail or the sender's site.
- Routine sync stores sender, subject, preview, and received date. It does not retain full message bodies. In the reply workspace, **Fetch email, analyze & save draft** fetches the selected message by Gmail message ID, displays its sanitized HTML alternative when available (with remote images and active content blocked), then saves a reply to Gmail Drafts. Plain text is used if no HTML alternative is available. It never sends the message; review and send it from Gmail yourself. If Gmail draft creation is unavailable, the generated text is retained in this app and the page explains the issue.
- Calendar events are created only when a detected meeting has an actual timestamp and the connected Calendar toolkit exposes an event-creation action. Routine sync only uses the preview, so a date present only in the full body is not detected. If the toolkit's event schema does not match, the date is still shown in the local upcoming list for review.

## Safety and deployment

This is a personal local dashboard, not yet a multi-user production deployment. Before exposing it on a network, set `DJANGO_DEBUG=false`, configure `DJANGO_SECRET_KEY`, `ALLOWED_HOSTS`, HTTPS, authentication, and a production database. Do not commit API keys or the local database.
