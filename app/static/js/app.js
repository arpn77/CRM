/* ==========================================================================
   NexaCRM front-end interactions
   Kept dependency-free so the project stays easy to read and run.
   ========================================================================== */

(function () {
  "use strict";

  /* ----------------------------------------------------------------------
     Mobile sidebar
     ---------------------------------------------------------------------- */
  const sidebar = document.getElementById("sidebar");
  const overlay = document.getElementById("sidebar-overlay");
  const menuToggle = document.getElementById("menu-toggle");
  const sidebarClose = document.getElementById("sidebar-close");

  function openSidebar() {
    if (!sidebar || !overlay) return;
    sidebar.classList.add("is-open");
    overlay.hidden = false;
    document.body.classList.add("nav-open");
    menuToggle?.setAttribute("aria-expanded", "true");
    sidebarClose?.focus();
  }

  function closeSidebar(restoreFocus) {
    if (!sidebar || !overlay) return;
    sidebar.classList.remove("is-open");
    overlay.hidden = true;
    document.body.classList.remove("nav-open");
    menuToggle?.setAttribute("aria-expanded", "false");
    if (restoreFocus) menuToggle?.focus();
  }

  menuToggle?.addEventListener("click", openSidebar);
  sidebarClose?.addEventListener("click", () => closeSidebar(true));
  overlay?.addEventListener("click", () => closeSidebar(true));

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && sidebar?.classList.contains("is-open")) {
      closeSidebar(true);
    }
  });

  window.addEventListener("resize", () => {
    if (window.innerWidth > 1024 && sidebar?.classList.contains("is-open")) {
      closeSidebar(false);
    }
  });

  /* ----------------------------------------------------------------------
     Toast notifications
     ---------------------------------------------------------------------- */
  const toasts = document.querySelectorAll("[data-toast]");

  function dismissToast(toast) {
    if (!toast || toast.classList.contains("is-leaving")) return;
    toast.classList.add("is-leaving");
    window.setTimeout(() => toast.remove(), 220);
  }

  toasts.forEach((toast) => {
    toast.querySelector("[data-toast-close]")?.addEventListener("click", () => dismissToast(toast));
    window.setTimeout(() => dismissToast(toast), 6000);
  });

  /* ----------------------------------------------------------------------
     Confirmation dialog for destructive forms
     ---------------------------------------------------------------------- */
  const confirmDialog = document.getElementById("confirm-dialog");
  const confirmTitle = document.getElementById("confirm-title");
  const confirmMessage = document.getElementById("confirm-message");
  const confirmAccept = confirmDialog?.querySelector("[data-confirm-accept]");
  const confirmCancel = confirmDialog?.querySelector("[data-confirm-cancel]");
  let pendingForm = null;

  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!confirmDialog || typeof confirmDialog.showModal !== "function") {
        const fallback = form.dataset.confirmMessage || "Are you sure?";
        if (!window.confirm(fallback)) event.preventDefault();
        return;
      }

      event.preventDefault();
      pendingForm = form;

      if (confirmTitle) {
        confirmTitle.textContent = form.dataset.confirmTitle || "Are you sure?";
      }
      if (confirmMessage) {
        confirmMessage.textContent = form.dataset.confirmMessage || "This action cannot be undone.";
      }
      if (confirmAccept) {
        confirmAccept.textContent = form.dataset.confirmLabel || "Yes, continue";
      }
      confirmDialog.showModal();
    });
  });

  confirmAccept?.addEventListener("click", () => {
    const form = pendingForm;
    pendingForm = null;
    confirmDialog.close();
    if (form) form.submit();
  });

  confirmCancel?.addEventListener("click", () => {
    pendingForm = null;
    confirmDialog?.close();
  });

  confirmDialog?.addEventListener("click", (event) => {
    // Clicking the dimmed backdrop (the dialog element itself) closes it.
    if (event.target === confirmDialog) {
      pendingForm = null;
      confirmDialog.close();
    }
  });

  confirmDialog?.addEventListener("close", () => {
    pendingForm = null;
  });

  /* ----------------------------------------------------------------------
     Filter selects submit on change
     ---------------------------------------------------------------------- */
  document.querySelectorAll("[data-auto-submit]").forEach((select) => {
    select.addEventListener("change", () => {
      if (select.form) select.form.requestSubmit();
    });
  });

  /* ----------------------------------------------------------------------
     Character counters for note fields
     ---------------------------------------------------------------------- */
  document.querySelectorAll("[data-char-count]").forEach((field) => {
    const output = document.querySelector(`[data-char-output="${field.dataset.charCount}"]`);
    if (!output) return;

    const max = Number(field.getAttribute("maxlength")) || 2000;
    const update = () => {
      output.textContent = `${field.value.length.toLocaleString()} / ${max.toLocaleString()}`;
      output.classList.toggle("is-limit", field.value.length >= max);
    };

    field.addEventListener("input", update);
    update();
  });

  /* ----------------------------------------------------------------------
     Lightweight client-side validation
     The server repeats every check, so the app still works without JS.
     ---------------------------------------------------------------------- */
  const emailPattern = /^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$/;

  function setFieldError(input, message) {
    const field = input.closest(".field");
    if (!field) return;
    const error = field.querySelector(".field-error");
    field.classList.add("has-error");
    input.setAttribute("aria-invalid", "true");
    if (error) error.textContent = message;
  }

  function clearFieldError(input) {
    const field = input.closest(".field");
    if (!field) return;
    const error = field.querySelector(".field-error");
    field.classList.remove("has-error");
    input.removeAttribute("aria-invalid");
    if (error) error.textContent = "";
  }

  document.querySelectorAll("form[data-validate]").forEach((form) => {
    const controls = Array.from(
      form.querySelectorAll("input:not([type=hidden]), select, textarea")
    );

    // Clear a field's error as soon as the visitor starts correcting it.
    controls.forEach((input) => {
      input.addEventListener("input", () => clearFieldError(input));
      input.addEventListener("change", () => clearFieldError(input));
    });

    form.addEventListener("submit", (event) => {
      let firstInvalid = null;

      controls.forEach((input) => {
        clearFieldError(input);
        const value = input.value.trim();
        let message = "";

        if (input.required && !value) {
          message = input.dataset.requiredMessage || "This field is required.";
        } else if (value && input.type === "email" && !emailPattern.test(value)) {
          message = input.dataset.emailMessage || "Enter a valid email address.";
        } else if (value && input.type === "tel") {
          const digits = value.replace(/\D/g, "");
          if (!/^[0-9+()\-.\s]+$/.test(value) || digits.length < 7 || digits.length > 15) {
            message = input.dataset.phoneMessage || "Enter a valid phone number.";
          }
        } else if (
          value &&
          input.minLength > 0 &&
          value.length < input.minLength
        ) {
          message = `Please use at least ${input.minLength} characters.`;
        }

        if (message) {
          setFieldError(input, message);
          if (!firstInvalid) firstInvalid = input;
        }
      });

      if (firstInvalid) {
        event.preventDefault();
        const target = firstInvalid.closest(".field") || firstInvalid;
        target.scrollIntoView({ behavior: "smooth", block: "center" });
        window.setTimeout(() => firstInvalid.focus({ preventScroll: true }), 180);
      }
    });
  });

  /* ----------------------------------------------------------------------
     Keyboard shortcut: "/" focuses the global search
     ---------------------------------------------------------------------- */
  const globalSearch = document.getElementById("global-search");

  document.addEventListener("keydown", (event) => {
    const tag = document.activeElement?.tagName?.toLowerCase();
    const typing =
      tag === "input" ||
      tag === "textarea" ||
      tag === "select" ||
      document.activeElement?.isContentEditable;

    if (event.key === "/" && !typing && globalSearch) {
      event.preventDefault();
      globalSearch.focus();
      globalSearch.select();
    }

    if (event.key === "Escape" && document.activeElement === globalSearch) {
      globalSearch.blur();
    }
  });
})();
