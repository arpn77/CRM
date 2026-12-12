# NexaCRM

A beginner-friendly Customer Relationship Management (CRM) web application built with **Python Flask**, **MySQL**, **PyMySQL**, and plain **HTML / CSS / JavaScript**.

NexaCRM gives a small team one calm place to see customer health, manage records, find anyone quickly, and never lose track of a follow-up. All data is stored in MySQL — there are no hard-coded customer arrays or fake browser-side records.

---

## Features

- **Dashboard** with live totals for all customers, active customers, pending follow-ups (due today or overdue) and new customers this month.
- **Customer management** — create, view, edit and delete customer records.
- **Search** by name, email, phone or company, plus filtering by status (Active, Pending, Lead, Inactive) and paginated results.
- **Follow-up tracking** — every customer has a next follow-up date and a history of conversation notes. Logging a follow-up saves the note and updates the next date in one transaction.
- **Follow-up queue** — a dedicated page for overdue, due-today, next-7-days and all scheduled follow-ups, with live summary counts.
- **Customer profile** with contact details, notes, next follow-up card, and a visual timeline of logged conversations.
- **Form validation** on the client for fast feedback and on the server as the source of truth, with field-level messages and a helpful summary.
- **Responsive interface** with a collapsible sidebar, mobile-friendly tables, accessible labels, keyboard shortcuts and reduced-motion support.
- **Safe defaults** — parameterised SQL queries, CSRF protection on every form, Jinja auto-escaping, unique customer emails and environment-based credentials.

### Design

The interface is an original, cohesive light dashboard inspired by modern SaaS CRM references: a white sidebar, soft indigo accent (`#4f46e5`), rounded cards, generous spacing, status pills, a growth bar chart, a CSS-only status donut, and a follow-up timeline. It does not use a CSS framework, so every style is readable in one place.

---

## Technology

| Layer | Technology |
| --- | --- |
| Backend | Python 3.10+, Flask 3.1 |
| Database | MySQL 8.x (or MariaDB 10.4+) |
| DB connector | PyMySQL |
| Frontend | Jinja templates, HTML5, CSS3, vanilla JavaScript |
| Config | python-dotenv + `.env` |

---

## Project structure

```text
D:\crm
├── app/
│   ├── __init__.py           # App factory, CSRF protection, error handlers
│   ├── config.py             # Reads environment variables / .env
│   ├── db.py                 # PyMySQL connection + transaction context manager
│   ├── utils.py              # Date, initials, status and template helpers
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── dashboard.py      # "/" dashboard queries and chart data
│   │   └── customers.py      # CRUD, search, follow-up queue, notes
│   ├── templates/
│   │   ├── base.html         # Shared shell: sidebar, topbar, toasts, modal
│   │   ├── dashboard.html
│   │   ├── error.html
│   │   ├── _icons.html       # SVG icon macro
│   │   ├── _sprite.html      # Inline SVG symbol sprite
│   │   └── customers/
│   │       ├── index.html    # Customer list + search
│   │       ├── form.html     # Shared add/edit form
│   │       ├── detail.html   # Profile, notes, timeline, log form
│   │       └── follow_ups.html
│   └── static/
│       ├── css/style.css     # All design tokens and layout
│       └── js/app.js         # Sidebar, toasts, dialog, validation, counters
├── schema.sql                # Database + tables + 12 sample customers
├── run.py                    # Development entry point
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Prerequisites

- **Windows 10 or 11** (commands below use PowerShell / Command Prompt).
- **Python 3.10 or newer** — check with `python --version`.
- **MySQL Server 8.x** (or MariaDB 10.4+). MySQL 8.0 Community Server is free.
- The MySQL command-line client (installed with MySQL Server) **or** MySQL Workbench.

---

## Windows setup — step by step

### 1. Install Python

1. Download Python from <https://www.python.org/downloads/windows/>.
2. Run the installer and tick **“Add python.exe to PATH”**.
3. Verify in a new terminal:

   ```powershell
   python --version
   pip --version
   ```

### 2. Install and start MySQL

1. Download **MySQL Installer (Community)** from <https://dev.mysql.com/downloads/installer/>.
2. Choose **MySQL Server** and optionally **MySQL Workbench**, then follow the wizard.
3. Keep the default port **3306**, choose a **root password** you will remember, and leave the Windows service enabled.
4. Confirm the service is running:

   ```powershell
   Get-Service *mysql*
   ```

   `Status` should be `Running`. If not:

   ```powershell
   Start-Service MySQL80
   ```

   (The service name may be `MySQL80`, `MySQL84`, or similar.)

5. Test the login (use the root password from the installer):

   ```powershell
   mysql -u root -p
   ```

   Type `exit` to leave the MySQL shell. If `mysql` is not recognised, use the full path, typically:

   ```powershell
   & "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p
   ```

### 3. Open the project folder

```powershell
cd D:\crm
```

### 4. Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the activation script, allow local scripts for your user once:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Or use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

Your prompt should now start with `(.venv)`.

### 5. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

This installs Flask, PyMySQL, python-dotenv and cryptography (needed by PyMySQL for MySQL 8 authentication).

### 6. Create your `.env` file

```powershell
Copy-Item .env.example .env
notepad .env
```

Edit these values:

```dotenv
SECRET_KEY=replace-this-with-a-long-random-string
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your-real-mysql-password
DB_NAME=crm_db
FLASK_DEBUG=1
```

Generate a strong secret key (copy the output into `.env`):

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

> `.env` is ignored by Git. Never commit real credentials.

### 7. Create the database and sample data

The schema script creates the `crm_db` database, both tables, and 12 sample customers with follow-up history.

**Option A — Command Prompt (recommended):**

```bat
cd /d D:\crm
mysql -u root -p < schema.sql
```

**Option B — PowerShell:**

```powershell
Get-Content .\schema.sql | mysql -u root -p
```

If `mysql` is not on your PATH, call it with its full path:

```powershell
Get-Content .\schema.sql | & "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p
```

**Option C — MySQL Workbench:**

1. Open MySQL Workbench and connect to your local server.
2. Choose **File → Open SQL Script…** and select `schema.sql`.
3. Click the lightning-bolt **Execute** button.

Verify the import:

```powershell
mysql -u root -p -e "USE crm_db; SELECT COUNT(*) AS customers FROM customers;"
```

You should see `12`.

> The script **drops and recreates** `customers` and `follow_ups`. Running it again resets the database to the sample data.

### 8. Run the application

```powershell
python run.py
```

Open <http://127.0.0.1:5000> in your browser.

Stop the server with `Ctrl + C`.

---

## How to use NexaCRM

| Task | Where |
| --- | --- |
| See totals and upcoming work | **Dashboard** |
| Browse, search, filter | **Customers** |
| Add a record | **Add customer** or the button on the dashboard |
| See full profile and notes | Click a customer name |
| Edit or delete | Profile page, or the row action buttons |
| Log a conversation | Customer profile → **Log a follow-up** |
| Review overdue / due follow-ups | **Follow-ups** |

### Dashboard

- **Total customers** — every record.
- **Active customers** — records with status `Active`.
- **Pending follow-ups** — customers (excluding inactive ones) whose next follow-up date is **today or earlier**.
- **New this month** — customers created in the current calendar month.
- The bar chart shows new customers for the last six months; the donut shows the status breakdown. Both are calculated from MySQL each time the page loads.

### Adding and editing

A customer needs a **name** and a **unique email**. Phone, company, address, notes and follow-up date are optional. Phone numbers accept spaces and common separators but must contain 7–15 digits.

Validation runs in the browser for instant feedback and again in Flask before anything is written to MySQL. Error messages appear beside the field and in a summary at the top of the form.

### Follow-ups

On a customer profile:

1. Write a **conversation note** (required).
2. Choose the **next follow-up date** (optional).
3. Click **Save follow-up**.

The note is stored in `follow_ups` and the customer's `next_follow_up_date` is updated in the same database transaction. If the date is left empty, the customer is removed from the follow-up queue until a new date is set.

### Search

Search matches name, email, phone and company using SQL `LIKE`. Combine it with the status filter; pagination links keep both filters. The top-bar search and the **`/`** keyboard shortcut jump straight to the customer list.

---

## Database schema

### `customers`

| Column | Type | Notes |
| --- | --- | --- |
| `id` | INT UNSIGNED | Primary key |
| `full_name` | VARCHAR(100) | Required |
| `email` | VARCHAR(150) | Required, unique |
| `phone` | VARCHAR(30) | Optional |
| `company` | VARCHAR(120) | Optional |
| `status` | ENUM | Active / Pending / Lead / Inactive |
| `next_follow_up_date` | DATE | Optional; drives the dashboard |
| `address` | VARCHAR(255) | Optional |
| `notes` | TEXT | General customer context |
| `created_at` | TIMESTAMP | Defaults to now |
| `updated_at` | TIMESTAMP | Updates automatically |

### `follow_ups`

| Column | Type | Notes |
| --- | --- | --- |
| `id` | INT UNSIGNED | Primary key |
| `customer_id` | INT UNSIGNED | Foreign key → `customers.id`, `ON DELETE CASCADE` |
| `note` | TEXT | Required conversation note |
| `next_follow_up_date` | DATE | The date that was set at the time |
| `created_at` | TIMESTAMP | When the note was logged |

Deleting a customer removes their follow-up history automatically. The sample data uses dates relative to `CURDATE()`, so the dashboard always has realistic overdue, due-today and upcoming items when you first import it.

---

## Environment variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | dev fallback | Signs Flask sessions and CSRF tokens. Set a random value. |
| `DB_HOST` | `127.0.0.1` | MySQL host |
| `DB_PORT` | `3306` | MySQL port |
| `DB_USER` | `root` | MySQL user |
| `DB_PASSWORD` | empty | MySQL password |
| `DB_NAME` | `crm_db` | Database name |
| `FLASK_DEBUG` | `0` | `1` enables auto-reload and debug errors |

If you change `DB_NAME`, also change the `USE` statement and `CREATE DATABASE` name in `schema.sql`.

---

## Useful commands

```powershell
# Activate the environment again in a new terminal
.\.venv\Scripts\Activate.ps1

# Start the app
python run.py

# Reset the database to sample data (destructive)
mysql -u root -p < schema.sql

# Quickly inspect the newest records
mysql -u root -p -e "USE crm_db; SELECT id, full_name, status, next_follow_up_date FROM customers ORDER BY id DESC LIMIT 5;"
```

---

## Troubleshooting

| Problem | What to do |
| --- | --- |
| `'mysql' is not recognized` | Add MySQL's `bin` folder to PATH, or use the full path shown above. |
| `Access denied for user 'root'@'localhost' (1045)` | The `DB_PASSWORD` in `.env` is wrong. Test the password with `mysql -u root -p`. Check for accidental quotes or spaces in `.env`. |
| `Can't connect to MySQL server on '127.0.0.1' (2003)` | Start the service (`Get-Service *mysql*`, then `Start-Service MySQL80`) or check `DB_PORT`. |
| `Unknown database 'crm_db'` | Import `schema.sql` (step 7) or set `DB_NAME` to a database you created. |
| `Authentication plugin 'caching_sha2_password' ...` | Ensure `cryptography` is installed (`pip install -r requirements.txt`) and that you are using the project's virtual environment. |
| PowerShell blocks `Activate.ps1` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or activate with `cmd` and `.venv\Scripts\activate.bat`. |
| Port 5000 already in use | Stop the other process, or change the port in `run.py` (for example `port=5001`), then open the new URL. |
| Dates look off by a day | `CURDATE()` and `CURRENT_TIMESTAMP` use the MySQL server's timezone. Confirm the timezone of your local MySQL instance. |
| Dashboard says “Database unavailable” | Flask cannot reach MySQL. Verify the service, `.env`, and the database import. Details are printed in the terminal. |
| Changes are not saved | Look for the red toast and inline field errors. Server-side validation is final; check the terminal for SQL errors. |

---

## Design and accessibility notes

- Fully responsive: sidebar becomes a drawer under **1024px**; the customer table becomes labelled cards under **760px**; charts, forms and detail layouts stack gracefully.
- Consistent design tokens for colour, spacing, radius and shadows in `app/static/css/style.css`.
- Semantic landmarks, visible focus styles, `aria-current` navigation, labelled form fields, `aria-invalid` on errors, live regions for toasts, and a `<dialog>` confirmation for deletes.
- Respects `prefers-reduced-motion`.
- Google Fonts (Inter) is loaded as progressive enhancement; the layout falls back to the system font stack without a network connection.

---

## Security notes

This is a teaching-focused local application, not a multi-user SaaS product.

- All SQL uses parameterised queries.
- Every POST form includes a per-session CSRF token checked in `app/__init__.py`.
- Jinja auto-escapes customer-supplied content.
- Credentials and the session secret live in `.env`.
- Emails are unique at the database level; duplicate submissions show a friendly error.
- There is **no login/authentication** — do not expose this instance to the public internet. For production, put it behind Waitress/Gunicorn and a reverse proxy, enable HTTPS, add authentication, set `FLASK_DEBUG=0`, and use a dedicated MySQL user with limited privileges.

---

## License

Created as a learning project. Use and adapt it freely.
