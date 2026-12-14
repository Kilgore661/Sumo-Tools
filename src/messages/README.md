# Messages (legacy)

The CGI trial was retired on 14 December 2026. This folder preserves its
code and design history. The active [standalone Contact page](../products/make_site89/prose/Contact.html)
uses Formspree and has no dependency on this package.

Start with the [scope and architecture review](docs/Review.md) before
extending the trial or choosing a public service. The
[draft proposal](docs/Proposal.md) describes the visitor
experience, the proposed storage and retrieval process, and the questions
to resolve about the current web host.

## Historical trial at commit 5b6be2c

Apache starts [the CGI handler](cgi/sumo89-contact.py) on each POST.
The local copy lives at `A:\local\cgi-bin\sumo89-contact.py`. The first
line selects the local server's Python interpreter. Keep the sibling
directory `A:\local\sumo89-contact-trial` writable by Apache and outside
the document root. Normal site builds update the form only.

The trial stores one JSON file per reference. It uses a hard link to
publish a completed file without overwriting an earlier submission.
If no matching receipt arrives within ten seconds, the form retains the
draft in the open page. Retrying unchanged fields reuses the reference.
Reloading or leaving the page can discard the draft.

## Reading messages

Double-click **View messages.cmd** with the A drive connected, or run
`python -m src.messages.viewer` from the repository root. Each run reads
the JSON files and opens a fresh snapshot in the default browser. Run it
again to see new messages. Refreshing the browser alone reloads the same
snapshot. The viewer never edits the inbox.

The archived viewer can use a trial build's `runtime/url-rules.json`.
Current builds no longer generate it. Without it, URLs display as text.

The report contains private correspondence and remains at
`%LOCALAPPDATA%\Sumo-Tools\messages.html` until replaced or deleted.
Use `--no-open` to generate it without opening a browser.

There is no public deployment or rate limiting yet.

Keep live correspondence, private reports and credentials outside the
repository and the generated site.
