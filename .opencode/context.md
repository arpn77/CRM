# Context

- User wants a beginner-friendly CRM: Flask, PyMySQL, MySQL, HTML/CSS/JS.
- Working directory D:\crm was empty; no design-references folder. Four reference screenshots were supplied in chat.
- Design direction: light SaaS dashboard, white sidebar, indigo accent (#4f46e5), rounded cards, soft borders, generous spacing, responsive.
- Must use real database operations, env vars, schema.sql with sample data, README for Windows.
- App factory in app/, blueprints dashboard + customers, per-session CSRF, PyMySQL transaction helper.
- Verified against portable MariaDB 11.4.2 on port 3307 (temp folder): 60 backend checks and
  19 live-browser checks passed; responsive 320–1440 px with no page overflow.
- Verification-only .env (port 3307) removed after testing; users create .env from .env.example.
- No git repository. Design screenshots and MariaDB binaries live in the temp opencode folder.
