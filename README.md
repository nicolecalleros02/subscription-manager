# Subscription Manager

Subscription Manager is a web application for organizing subscriptions, tracking expenses, and viewing upcoming renewal dates.

## Features

- Create an account and log in securely with hashed passwords
- View a dashboard with monthly due totals and active subscription counts
- Add, edit, and delete subscriptions
- Record a subscription's price, billing cycle, category, next billing date, and cancellation URL
- Enable or disable renewal reminders per subscription
- See dashboard reminders for renewals due today through seven days from today when both account-wide and subscription reminders are enabled
- View renewals in a monthly calendar
- Update account details and account-wide notification settings
- Permanently delete an account
- Choose from five color palettes in Settings.

## Technology

- Python and Flask
- SQLite
- HTML, CSS, and JavaScript

## Getting Started

### Prerequisites

- Python 3
- `pip`

### Installation

**Windows (PowerShell)**

```
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**macOS and Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Run the Application

```
python main.py
```

Open `http://127.0.0.1:5000/dashboard` in a browser.

## How to Use

1. Register or log in.
2. Use **Add Subscription** to create a subscription.
3. Review totals and renewal reminders on the dashboard.
4. Use the subscription pages to edit or remove subscriptions.
5. Open the calendar to browse renewal dates by month.
6. Open **Settings** to manage notifications and account information.

## Testing

From the project root, activate the virtual environment and run:

```bash
python -m unittest discover -v
```

## Project Structure

```
app/
  models/       Subscription and user database operations
  routes/       Flask blueprints and application routes
  services/     Subscription service logic
  static/       CSS and JavaScript
  templates/    HTML
  db.py         SQLite connection and schema initialization
  schema.sql    Database schema
tests/          Authentication, security, dashboard, and validation tests
main.py         Application entry point
config.py       Application configuration
```

## Team

- Nicole Calleros
- I.K. (Ikenna) Chukwuma
- Lattamore Buckner Jr
- Vencel Cherian
