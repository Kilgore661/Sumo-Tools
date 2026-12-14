# Messages

This folder is for developing the Sumo-Tools contact form and the private
inbox used to read visitor feedback.

Start with the [draft proposal](docs/Proposal.md). It describes the visitor
experience, the proposed storage and retrieval process, and the questions
to resolve about the current web host.

Open **Home → What this site is → Contact**. Only the local trial at
[192.168.0.146](http://192.168.0.146/sumo-tools89/?page=contact) enables
sending. Use synthetic data only. HTTP is unencrypted. Other hosts show
the disabled preview.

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

The viewer checks both URL fields against the latest local site build's
`files/output/make_site89/runtime/url-rules.json`. Recognised links open in
a new tab. Invalid site links appear in red and unrelated URLs remain text.
If the file is missing, run `python -m src.products.make_site89 --build-only`
with the current site data bundle, then regenerate the inbox.

The report contains private correspondence and remains at
`%LOCALAPPDATA%\Sumo-Tools\messages.html` until replaced or deleted.
Use `--no-open` to generate it without opening a browser.

There is no public deployment or rate limiting yet.

Keep live correspondence, private reports and credentials outside the
repository and the generated site.
