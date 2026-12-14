# Visitor messages

**Draft for review · 14 December 2026**

The [local CGI trial](../README.md) uses HTTP with test data and a separate
JSON file for each message. It supersedes the shared file design below.

## Purpose

Let visitors send comments, corrections and questions without publishing
the site owner's email address. Visitors can leave both name and email
blank. The owner can read submissions privately at a convenient time.

## Visitor experience

Place **Contact** last in the main menu under **Home → What this site is**,
immediately after **Elo Ratings**. It opens a form using the site's existing layout.
The introduction could read as follows.

> Comments, suggestions and corrections are welcome. You can leave your
> name and email blank. If you would like a reply, please include your
> email address.
>
> If you opened this form from another page on this site, its title and
> link will accompany your message. You can comment on any topic.

| Field | Required | Behaviour |
| --- | --- | --- |
| Name | No | Accept a name or pseudonym. |
| Email address | No | Check the format only when supplied. |
| Subject | No | Accept a short description in the visitor's own words. |
| Relevant page URL | No | Let the visitor paste a link to the page in question. |
| Message | Yes | Accept multiple lines of plain text. |

Use visible labels and keyboard-accessible controls. Confirm receipt only
after saving the message. If saving fails, explain the problem and keep
the entered text available for retry.

## Where the visitor opened Contact

When the visitor selects Contact, capture the current artifact's title
and public URL before navigation changes the view. Include the public
filter settings so the owner can reproduce the view. Omit debug flags
and unrelated URL parameters. Keep this information in memory for this
form and send it only when the visitor submits the message.

Leave Subject and Relevant page URL blank for the visitor. In the inbox,
show the captured title and URL separately under **Opened Contact from**.
For example, someone reading Career Comparisons might report a mistake
on Elo Ratings. Keep both links even when they differ.

If Contact opens directly or the previous artifact is unknown, omit the
context. Never substitute Contact itself or a page from an earlier visit.

## Proposed first version

Keep the public site static apart from a small submission handler. The
owner reads a local HTML inbox. This avoids operating an email delivery
service or adding an administrator login to the public site.

1. The form sends the fields over HTTPS to the handler on the existing host.
2. The handler validates the fields, assigns a unique reference and UTC
   timestamp, and appends one record to a private file outside the web root
   and the deployment directory.
3. The owner retrieves a copy over an authenticated, encrypted connection.
   Reading messages leaves the server copy intact.
4. A local Python utility generates an HTML report, newest first, with
   the reference, date and subject (if supplied) above each message. Missing contact
   details are shown as blank. The owner opens the report in a browser.

One JSON record per line would preserve multiline messages and allow the
report to be regenerated without editing the original correspondence.
The handler must coordinate simultaneous writes. The report must display
visitor content as plain text, including any HTML or scripts.

The trade-off is that the owner must check for new messages. A private
web inbox is another option if checking from several devices matters.
It would require authenticated access and additional maintenance.

If message volume makes sorting worthwhile, a future version of the inbox
could use AI to suggest categories after receipt. Visitors would still
only need to write their message. The first version needs no classification.

## Hosting and privacy checks

Before choosing a language or writing the handler, establish whether the
production host provides HTTPS, a supported server-side runtime, private
writable storage and secure retrieval. A static HTML page alone cannot
append messages to a server file.

Agree on submission size limits, spam controls, retention and deletion
of server and local copies. Explain how messages are used on the form.
Check what the host logs before making any promises about anonymity.
Replying from a personal mailbox would reveal that address to the recipient.

If the host cannot support private storage and processing, reconsider
Formspree. In that case use the agreed notification subject prefix
`[Sumo-Tools]` followed by the visitor's subject or, if blank, `Website feedback`.

## Checks before release

- Open Contact from a filtered view and enter a different page URL.
  Verify both links and the original artifact title in the inbox.
- Open Contact directly and submit just a message. Check that no earlier
  page or invented subject appears in the inbox.
- Submit a correction without contact details and a question with a reply
  address. Verify that both appear once in the report.
- Preserve Japanese text, line breaks and literal HTML in the report.
- Test simultaneous submissions and an unsuccessful write.
- Verify that public visitors cannot retrieve correspondence and that a
  site rebuild and deployment leave stored messages untouched.

## Decisions for review

1. Is a locally generated inbox convenient enough for routine use?
2. How long should correspondence be kept, and how should it be cleared?
