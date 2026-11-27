# GOLD FINANCE

An offline-first record keeping app for small-scale gold buyers in Kenya.
English only, amounts in KES, weights in grams. Everything works without
internet, and the server is used only for backup and restore.

## What it does

- Daily purchase log with live cash left, undo, and entries locked once a batch is sold
- Batches: several open at once, sell a batch, what-if calculator, reopen a sold batch
- Expenses, loans to sellers, cash borrowed from other buyers, daily cash check
- Reports per day, batch, month and year
- Hide amounts, light and dark mode, CSV export, PIN and fingerprint lock
- Encrypted local database (SQLCipher) in development and release builds

## Stack

- Mobile: React Native with TypeScript (Expo), expo-sqlite
- Backend: Django REST Framework, SimpleJWT, PostgreSQL
- Sync: local-first outbox, server sequence cursor, last write wins

## Project layout

- `backend/` Django project with `accounts` (login) and `sync` (backup and restore)
- `mobile/` Expo app. Screens are in `src/app`, everything else in `src/`

## Run the backend

1. Install Python 3 and PostgreSQL. Create a database:
   `CREATE DATABASE gold_finance;`
2. In `backend/`, create a virtual environment and install packages:
   ```
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in the blank values. Generate the
   secret key with:
   `python -c "from django.core.management.utils import get_random_secret_key as key; print(key())"`
4. Create the tables and start the server:
   ```
   python manage.py migrate
   python manage.py runserver 0.0.0.0:8000
   ```

For a real phone on your wifi, put your computer's address in `EXTRA_HOSTS`
and allow port 8000 through the firewall.

## Run the mobile app

1. Install Node.js (LTS). In `mobile/`:
   ```
   npm install
   ```
2. Copy `.env.example` to `.env`. Use `http://10.0.2.2:8000` for the Android
   emulator, or `http://YOUR-LAN-IP:8000` for a phone.
3. Quick start in Expo Go (database encryption is off in Expo Go):
   ```
   npx expo start --go
   ```
4. Full build with encryption, using a free Expo account:
   ```
   npx eas-cli login
   npx eas-cli init
   npx eas-cli build --profile development --platform android
   npx expo start --dev-client
   ```
   Install the built APK on your phone, then open it and connect to the dev server.

Before building, set your own `ios.bundleIdentifier` and `android.package` in
`mobile/app.json`.

## License

MIT, see `LICENSE`.