# IQ Checker (Django)

A paid, pay-per-test IQ puzzle site. No accounts: a visitor pays, gets a private test link by email,
takes the test, and gets the score and every answer by email.

## How it works
1. **Home** (`/iqcheck/`): the price is shown for the visitor's country, worked out from their IP address.
2. **Pay** (`/iqcheck/pay/`): the visitor enters an email and a phone number, then pays.
   - **India:** 99 rupees through Razorpay (UPI, cards, netbanking).
   - **Everywhere else:** 2.99 US dollars through Razorpay International Payments (set `INTERNATIONAL_PROVIDER=paypal` to use PayPal instead).
   There is no free test, no login and no packs. Every test is paid.
3. **Test link:** once the payment is confirmed the site emails a private link (`/iqcheck/t/<token>/`).
   The visitor can also start straight away. The link works for one test and can be reopened if the browser closes.
4. **Test:** 12 very hard questions in 15 minutes, answers saved as they click, auto-submit when time runs out.
   Questions never repeat for the same email address.
5. **Result:** shown on a private page (`/iqcheck/r/<token>/`) and emailed with every answer reviewed.

The company website (Goodlance Solutions) is at the site root; the IQ Checker lives under `/iqcheck/`.

## Setup (local)

```bash
# 1. Go into the project folder
cd iq_checker

# 2. Create & activate a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# 3. Install packages
pip install -r requirements.txt

# 4. Create the local database (SQLite)
python manage.py migrate

# 5. (Optional) create an admin account for /admin/
python manage.py createsuperuser

# 6. Run the server
python manage.py runserver
```

Open http://127.0.0.1:8000/iqcheck/. Locally, emails are printed in the terminal (console mode). To try a
payment, set the Razorpay test keys, or set `FORCE_COUNTRY=US` plus the PayPal sandbox keys.

## Environment variables
| Variable | What it does |
|---|---|
| `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET` | Razorpay API keys. Without them nobody in India can pay. |
| `RAZORPAY_WEBHOOK_SECRET` | Secret of the Razorpay webhook (see below). |
| `INDIA_PAYMENT` | `button` (default: the hosted Razorpay payment button, test link sent by the webhook) or `checkout` (our own form and Razorpay API checkout). |
| `INTERNATIONAL_PROVIDER` | `razorpay` (default) or `paypal`. Who takes the dollar payment outside India. |
| `PAYPAL_CLIENT_ID`, `PAYPAL_CLIENT_SECRET` | PayPal app credentials. Without them nobody outside India can pay. |
| `PAYPAL_MODE` | `live` (default) or `sandbox` for testing. |
| `PRICE_INR`, `PRICE_USD` | Prices. Defaults `99` and `2.99`. |
| `FORCE_COUNTRY` | Pretend every visitor is in this country, e.g. `IN` or `US`. For testing only. |
| `SITE_URL` | Public address used in emails. Default `https://goodlance.solutions`. |
| `EMAIL_PROVIDER`, `BREVO_API_KEY`, `EMAIL_FROM`, `EMAIL_FROM_NAME` | Email sending (below). |
| `SUPPORT_EMAIL`, `BUSINESS_NAME` | Shown on the contact page and in emails. |
| `ADSENSE_CLIENT`, `ADSENSE_SLOT` | Google ads (below). |
| `EXTRA_ALLOWED_HOSTS` | Your domains, comma-separated, e.g. `goodlance.solutions,www.goodlance.solutions`. |

## Email setup (test link and results)

Choose with the `EMAIL_PROVIDER` environment variable. Default `console` prints emails in the logs, so **nobody receives
their test link or result until you set `brevo`** (or `smtp`).

> Render's **free** plan blocks normal email sending (SMTP ports 25/465/587), so on Render use
> **Brevo**, which sends through a web API instead.

### Brevo (free, 300 emails/day, works on Render free)
1. Sign up at https://www.brevo.com (free plan).
2. **Senders, Domains & Dedicated IPs → Senders → Add a sender**: enter your name and the email you
   want codes to come from (e.g. your Gmail). Click the link Brevo emails you to verify it.
3. **SMTP & API → API Keys → Generate a new API key**. Copy it (starts with `xkeysib-`).
4. In Render → Environment set:
   ```
   EMAIL_PROVIDER=brevo
   BREVO_API_KEY=xkeysib-...
   EMAIL_FROM=the-sender-email-you-verified@gmail.com
   EMAIL_FROM_NAME=IQ Checker
   ```
Tip: codes sent from a Gmail address through Brevo may land in **Spam** at first. Verifying your
own domain in Brevo fixes that.

### SMTP (local or paid hosting only)
```
EMAIL_PROVIDER=smtp
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=you@gmail.com
EMAIL_HOST_PASSWORD=<Gmail App Password>
EMAIL_FROM=you@gmail.com
```


## Payments

**Razorpay (India).** The site creates an order for the fixed price, opens Razorpay Checkout, then checks the payment
signature on the server before releasing the test. The webhook is a safety net for people who close the tab.
1. Sign up at https://razorpay.com and finish KYC to go live. Test mode works straight away.
2. Dashboard -> Account & Settings -> API Keys -> generate a key. Set `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET`.
3. Dashboard -> Account & Settings -> Webhooks -> add `https://<your-site>/iqcheck/payments/webhook/`, choose the
   `payment.captured` and `order.paid` events, make up a secret, and set it as `RAZORPAY_WEBHOOK_SECRET`.
4. Test with the `rzp_test_` keys and Razorpay's test cards before using live keys.

**PayPal (outside India).** The site creates the PayPal order at the fixed price, and after the buyer approves it the
SERVER captures the money and checks the amount. A PayPal button pasted on a page cannot do this check, which is why the
site uses PayPal's API instead.
1. Go to https://developer.paypal.com -> Apps & Credentials, create an app (use **Sandbox** first, then **Live**).
2. Copy its Client ID and Secret into `PAYPAL_CLIENT_ID` and `PAYPAL_CLIENT_SECRET`. Set `PAYPAL_MODE=sandbox` while testing.

**If a customer paid but got no link:** open `/iqcheck/admin/` -> **Test orders**, find them by email, check the payment in
Razorpay or PayPal, then select the order and run **Mark as paid and email the test link**.

**Pages Razorpay and Google want:** Terms, Privacy, Refunds and Contact are at `/iqcheck/terms/`, `/iqcheck/privacy/`,
`/iqcheck/refunds/` and `/iqcheck/contact/`. They are plain starter wording, so have them checked for your business.
The Razorpay-hosted "Payment Button" success page for other Goodlance payments is `/payment-success.html`.

## Google AdSense
1. Apply at https://adsense.google.com with your domain. Approval needs a real domain, some content and the policy pages.
2. Set `ADSENSE_CLIENT` (looks like `ca-pub-1234567890123456`). The site serves `/ads.txt` for you.
3. Optionally create a display ad unit and set `ADSENSE_SLOT` to place banners on the home and result pages.
   Ads never load on the payment pages or the test page.

## Run the tests
```bash
python manage.py test
```

## Deploy on Render

The project is ready for Render: `render.yaml` creates a free web service + free PostgreSQL
database, and `build.sh` installs packages, collects static files and runs migrations.

1. **Push to GitHub** (create an empty repo on github.com first):
   ```bash
   git init
   git add .
   git commit -m "IQ Checker"
   git branch -M main
   git remote add origin https://github.com/<your-username>/iq-checker.git
   git push -u origin main
   ```
2. On https://dashboard.render.com → **New → Blueprint** → connect GitHub → choose the repo → **Apply**.
3. Wait for the build (~3–5 min). Your site will be at `https://iq-checker-xxxx.onrender.com`.
4. *(Optional) admin account:* in the web service → **Environment**, add
   `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD`,
   then **Manual Deploy → Deploy latest commit**. Log in at `/admin/`.

Every `git push` to `main` redeploys automatically.

**Free plan notes**
- The web service sleeps after 15 min without visitors; the next visit takes ~1 min to wake up.
- The free PostgreSQL database **expires 30 days after creation** (14-day grace period to upgrade
  before deletion). Upgrade the database plan if you want to keep users' data long-term.

**Troubleshooting**
- *Bad Request (400)* on a custom domain → add it to `EXTRA_ALLOWED_HOSTS` env var (comma-separated).
- Build fails → open the service's **Logs** tab; the error is near the bottom.


## Project structure
```
iq_checker/
├── manage.py
├── iqproject/            # settings & root URLs
├── company_site/         # the Goodlance company website, served at the site root
├── accounts/             # leftover models from the old login version (kept so old data stays)
├── payments/             # TestOrder, country detection, Razorpay + PayPal, order status, admin
├── iqtest/
│   ├── questions.py      # question bank  <- edit/add questions here
│   ├── scoring.py        # IQ formula     <- tweak scoring here
│   ├── emailer.py        # test-link and result emails (Brevo / SMTP / console)
│   └── views.py          # home, test, result
├── templates/            # HTML pages
└── static/css/style.css  # styling
```

## Customising
- **Add questions:** append `Q("q423", level 1-5, "text", [options], "correct option")` to `iqtest/questions.py`.
- **Change the price:** `PRICE_INR` / `PRICE_USD` (the pay and terms pages follow automatically).
- **Change time limit:** `IQ_TEST_TIME_LIMIT_MINUTES` in `iqproject/settings.py`.
- **Change the company site:** edit the files in `company_site/` and push; Render redeploys.

## Site layout (company site + IQ Checker)
- `https://goodlance.solutions/` is the company website (files in `company_site/`, served by WhiteNoise via `WHITENOISE_ROOT`).
- `https://goodlance.solutions/iqcheck/` is the IQ Checker; admin is at `/iqcheck/admin/`. URLs come from `iqproject/urls.py`.
- `/ads.txt` stays at the root because Google looks for it there.

*Disclaimer: this is for fun/learning. It is not a standardised or clinical IQ assessment.*
