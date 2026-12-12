# TODO

## M1: Build CRM web app (Flask + MySQL) and verify end-to-end | status: completed

### T1.1: Project structure, config, schema and sample data | status: completed
- [x] S1.1.1: Create folders, config, PyMySQL helper, schema.sql and sample data

### T1.2: Flask backend | status: completed
- [x] S1.2.1: Dashboard queries, customer CRUD, search, validation, follow-ups, CSRF
- [x] S1.2.2: Error handling and template helpers

### T1.3: Templates and design | status: completed
- [x] S1.3.1: Base layout, sidebar, topbar, dashboard, customers, details, forms, follow-ups
- [x] S1.3.2: Responsive CSS and JS interactions

### T1.4: Documentation and config files | status: completed
- [x] S1.4.1: README (Windows setup), requirements.txt, .env.example, .gitignore

### T1.5: End-to-end verification with real MySQL-compatible database | status: completed
- [x] S1.5.1: Initialize local MariaDB/MySQL, import schema
- [x] S1.5.2: Test dashboard, CRUD, search, validation, follow-ups over HTTP
- [x] S1.5.3: Confirm no errors and document evidence

### Evidence
- Portable MariaDB 11.4.2 on 127.0.0.1:3307; schema.sql imported: 12 customers, 7 follow-ups.
- Backend suite (Flask test client, real DB): 60/60 checks passed — dashboard aggregates, list,
  search by name/email/phone, status filter, pagination, XSS escaping, detail 404, follow-up queue
  and scopes, static assets, add/edit validation, duplicate email, persistence, follow-up logging,
  CSRF rejection, cascade delete, sample data intact.
- Browser suite (Playwright + Edge, live server): 19/19 checks passed — mobile sidebar open/overlay/
  close, client-side validation, create through the form, success toast, timeline note, next date,
  search, confirmation dialog, delete, delete toast.
- Responsive check: 320–1440 px across all five pages, HTTP 200, no horizontal page overflow;
  wide tables scroll inside their cards.
- Visual review: desktop and mobile screenshots inspected (dashboard, customers, profile, form,
  follow-ups).
