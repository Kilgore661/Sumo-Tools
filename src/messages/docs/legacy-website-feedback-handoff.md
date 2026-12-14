# Legacy website feedback handoff

> This earlier Formspree brief is retained for reference. See the
> [current proposal](Proposal.md) for the latest design.

## Follow-up after deployment · 14 December 2026

Formspree now delivers feedback by email. The missing piece is a local tool
to retrieve messages with the `[Sumo-Tools]` subject prefix and present them
for review, for example as a private HTML table with one row per submission.
The legacy viewer reads CGI files and cannot retrieve email.

## Original handoff

Use this prompt in the conversation where my website files or repository are available:

> Please inspect my website’s existing code and add a simple feedback form that fits its current stack, styling, and layout. Make the code changes in the project, choosing the right integration for the site (plain HTML for a static or server-rendered page; use the existing JavaScript or React setup only if the site uses it). Keep the implementation small and accessible, and tell me which files you changed and how to publish the update.
>
> **Form requirements**
>
> - Submit to my Formspree endpoint: `https://formspree.io/f/xrpkpnyp`
> - Include a visible, required **Subject** field.
> - Include a visible, required **Feedback** message field.
> - Include a visible **Email** field that is optional, for visitors who want a reply. Validate it as an email when provided. Do not require it.
> - Set the notification email’s subject to `WEB SITE FEEDBACK: <the visitor’s subject>`, so I can filter messages by the fixed `WEB SITE FEEDBACK:` prefix.
> - Keep my personal email address out of the page’s HTML and client-side code.
> - Show a clear success message after submission and useful error feedback if submission fails. Preserve keyboard accessibility and the site’s existing visual style.
>
> **Formspree field details**
>
> For an HTML form, use a hidden `subject` field with the value `WEB SITE FEEDBACK: {{ topic }}` and name the visible subject field `topic`. Formspree uses the hidden field as the notification subject and substitutes the submitted `topic` value. The optional reply address field should be `type="email" name="email"` without `required`.
>
> Example markup to adapt to the project:
>
> ```html
> <form action="https://formspree.io/f/xrpkpnyp" method="POST">
>   <input type="hidden" name="subject" value="WEB SITE FEEDBACK: {{ topic }}">
>
>   <label for="topic">Subject</label>
>   <input id="topic" name="topic" required>
>
>   <label for="message">Feedback</label>
>   <textarea id="message" name="message" required></textarea>
>
>   <label for="email">Email (optional, if you’d like a reply)</label>
>   <input id="email" type="email" name="email">
>
>   <button type="submit">Send feedback</button>
> </form>
> ```
>
> Adapt labels, IDs, classes, and form handling to the existing project rather than copying the example blindly. If the project uses Formspree’s AJAX or React integration, preserve the same field names and behavior. After implementation, point out that a custom Formspree email template can override the form’s `subject` field; if needed, tell me where to check that setting.
