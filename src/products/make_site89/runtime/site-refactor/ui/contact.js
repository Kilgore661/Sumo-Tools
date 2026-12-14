// Only the local Apache trial accepts messages. Other builds retain the preview.
export function wireContact(form, origin) {
  if (origin) {
    form.querySelector("[data-contact-origin]").hidden = false;
    for (const [key, value] of Object.entries(origin)) {
      const input = document.createElement("input");
      input.type = "hidden";
      input.name = `origin_${key}`;
      input.value = value;
      form.append(input);
    }
  }
  if (location.hostname !== "192.168.0.146") return;
  const notice = form.querySelector(".contact-preview");
  notice.textContent = "Local trial. Messages are saved on the local server over an unencrypted connection. Please use test data only.";
  const status = document.createElement("p");
  status.setAttribute("role", "status");
  form.append(status);
  const button = form.querySelector("button");
  const message = form.elements.namedItem("message");
  button.disabled = false;
  let previous, reference;
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (button.disabled) return;
    if (!message.value.trim()) {
      status.textContent = "Please enter a message.";
      message.focus();
      return;
    }
    const fields = Object.fromEntries(new FormData(form));
    const snapshot = JSON.stringify(fields);
    if (previous !== snapshot) {
      reference = Array.from(crypto.getRandomValues(new Uint8Array(16)),
        byte => byte.toString(16).padStart(2, "0")).join("");
      previous = snapshot;
    }
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 10000);
    button.disabled = true;
    status.textContent = "Sending…";
    try {
      const response = await fetch("/cgi-bin/sumo89-contact.py", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...fields, reference }), signal: controller.signal,
        redirect: "error",
      });
      if (response.status === 413) {
        status.textContent = "Sorry, this message is too long. Please shorten it and try again.";
        return;
      }
      if (!response.ok || (await response.json()).reference !== reference) throw new Error();
      if (JSON.stringify(Object.fromEntries(new FormData(form))) === snapshot) form.reset();
      previous = null;
      status.textContent = "Thank you. Your message was saved on the local server.";
    } catch {
      status.textContent = "Sorry, we couldn't confirm receipt. Your text is still here. Please try again.";
    } finally {
      clearTimeout(timeout);
      button.disabled = false;
    }
  });
}
