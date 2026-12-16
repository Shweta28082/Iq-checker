# IQ Checker (Django)

An age-adjusted IQ test web app with sign-up, login, private results and a personal dashboard for each user.

## Features
- **Passwordless login by WhatsApp OR email** – sign up and log in with a 6-digit code sent to
  your WhatsApp or your email (tabs on the login/sign-up pages). Users can add and verify the other
  one on their Profile page, then log in with either. Codes are hashed, expire after 5 minutes,
  allow 5 wrong tries, and are rate-limited (60 s resend, 5 per hour).
- **One level for everyone** – every test uses the hardest (adult, 20+) question set: 12 questions drawn at random
  from a bank of 334, never repeating a question you have already seen. Old results keep their age-group labels.
- **Age-adjusted IQ** – your score is compared with what's typical for your exact age and converted
  to the standard IQ scale (mean 100, SD 15). See `iqtest/scoring.py`.
- **Results only when logged in** – every test/result/dashboard page requires login, and a user can
  only ever open their own results (other users' result URLs return 404).
- **Individual dashboard** – latest, best and average IQ, number of tests, a chart of IQ over time,
  full history with answer review, and delete option.
- 15-minute timer with auto-submit, answer review after each test, profile editing, admin panel.

## Setup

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

Open http://127.0.0.1:8000/ → Sign up → Take the test → see your result and dashboard.

Locally, WhatsApp sending is in **console mode**: no message is sent; the code appears on the page
(yellow box) and in the terminal, so you can test without any WhatsApp account.

> Admin accounts made with `createsuperuser` log in with a password at `/admin/`. After that
> they're also logged in on the site; they'll be asked for a date of birth on first visit.

## WhatsApp OTP setup

Choose a provider with the `WHATSAPP_PROVIDER` environment variable (on Render: service → **Environment**).

### Option A — Twilio (easiest for testing)
1. Sign up at https://www.twilio.com and open **Messaging → Try it out → Send a WhatsApp message**.
2. Every phone that will log in must first join the sandbox: send the shown `join <word>` message
   on WhatsApp to the sandbox number (+1 415 523 8886).
3. Set these environment variables:
   ```
   WHATSAPP_PROVIDER=twilio
   TWILIO_ACCOUNT_SID=ACxxxxxxxx...
   TWILIO_AUTH_TOKEN=xxxxxxxx...
   TWILIO_WHATSAPP_FROM=+14155238886
   ```
4. For real users (not sandbox), register your own WhatsApp sender in Twilio, create an
   **authentication template** in Content Template Builder with `{{1}}` for the code, and set
   `TWILIO_CONTENT_SID=HX...` and `TWILIO_WHATSAPP_FROM=<your number>`.

### Option B — Meta WhatsApp Cloud API (direct, no middleman)
1. At https://developers.facebook.com create an app → add **WhatsApp**. You get a test number and can
   message up to 5 verified recipient numbers for free.
2. In WhatsApp Manager create a message template, category **Authentication**, with a
   **Copy code** button, and wait for approval.
3. Create a permanent access token (Business Settings → System users). The temporary token on the
   API setup page expires after 24 hours.
4. Set:
   ```
   WHATSAPP_PROVIDER=meta
   META_WHATSAPP_TOKEN=EAAG...
   META_PHONE_NUMBER_ID=1234567890
   META_TEMPLATE_NAME=your_template_name
   META_TEMPLATE_LANGUAGE=en_US
   ```

## Email OTP setup

Choose with the `EMAIL_PROVIDER` environment variable. Default `console` prints the code in the logs.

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

### Demo mode
`OTP_DEMO_MODE=True` shows the code on screen instead of needing WhatsApp. It's on automatically for
local development. **Never enable it for real users** — anyone could log in with anyone's number.
If you deploy with `WHATSAPP_PROVIDER=console` and demo mode off, codes appear only in Render's **Logs** tab.

## Payments (Razorpay test packs) and ads (Google AdSense)

**How it works:** every new account gets `FREE_TESTS` (default 1) free test. After that each test uses one credit,
and users buy packs (default 5 tests for Rs 99, 10 for Rs 179; change with `PACK5_PRICE` / `PACK10_PRICE`
or edit `TEST_PACKS` in `iqproject/settings.py`). Credits are only added after the payment signature is verified on
the server, and only once, even if the browser confirmation and the webhook both arrive. Prices always come from the
server. If no Razorpay keys are set, payments stay off and the site is free with no limit.

**Razorpay Payment Buttons (the current setup).** The pricing page shows one Razorpay Payment Button per pack
(`PACK5_BUTTON_ID` = Rs 99 button, `PACK10_BUTTON_ID` = Rs 179 button; the ids look like `pl_...`). A button cannot tell
the site who paid, so after a customer pays you add their tests by hand: open `/admin/` -> **Test credits** -> find the
user by email -> raise **Balance** by 5 or 10 -> Save. Match the customer to the payment in Razorpay -> Transactions
(the payment shows the customer's email). The button amounts must match `PACK5_PRICE` / `PACK10_PRICE` (default 99 / 179).
To go back to the automatic checkout (tests added by themselves), set a pack's button id variable to an empty value
and add the Razorpay API keys below.

**Razorpay setup (automatic checkout)**
1. Sign up at https://razorpay.com and finish KYC to go live. Test mode works straight away.
2. Dashboard -> Account & Settings -> API Keys -> generate a key. Set `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` in Render -> Environment.
3. Dashboard -> Account & Settings -> Webhooks -> add `https://<your-site>/iqcheck/payments/webhook/`, choose the
   `payment.captured` and `order.paid` events, make up a secret, and set it as `RAZORPAY_WEBHOOK_SECRET`.
4. Razorpay checks that your site shows Terms, Privacy, Refund and Contact pages. They are at `/terms/`, `/privacy/`,
   `/refunds/` and `/contact/`. Set `SUPPORT_EMAIL` so the contact details show, and have the wording checked
   for your business before you go live.
5. Test with the `rzp_test_` keys and Razorpay's test cards/UPI before using live keys.

**AdSense setup**
1. Apply at https://adsense.google.com with your site's address. Approval needs a real domain, some content and the policy pages above.
   A `*.onrender.com` address is usually not accepted, so buy a domain first.
2. Set `ADSENSE_CLIENT` (looks like `ca-pub-1234567890123456`). The site serves `/ads.txt` for you.
3. Optionally create a display ad unit and set `ADSENSE_SLOT` to its id to place fixed banners on the home, dashboard and result pages.
   Ads never load on the test page, and nobody who has bought a pack sees them.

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
├── accounts/             # OTP sign-up/login by WhatsApp or email, profile
│   ├── whatsapp.py       # Twilio / Meta / console senders
│   ├── emailer.py        # Brevo / SMTP / console email senders
│   └── otp.py            # code generation, expiry, attempts, rate limits
├── payments/             # test credits, Razorpay checkout + webhook
├── iqtest/
│   ├── questions.py      # question bank per age group  ← edit/add questions here
│   ├── scoring.py        # age norms & IQ formula        ← tweak scoring here
│   ├── models.py         # TestAttempt (saved results)
│   └── views.py          # dashboard, test, result
├── templates/            # HTML pages
└── static/css/style.css  # styling
```

## Customising
- **Add questions:** append `Q("q423", level 1-5, "text", [options], "correct option")` to `iqtest/questions.py`.
- **Change time limit:** `IQ_TEST_TIME_LIMIT_MINUTES` in `iqproject/settings.py`.
- **Change norms:** `expected_performance()` in `iqtest/scoring.py`.

*Disclaimer: this is for fun/learning. It is not a standardised or clinical IQ assessment.*


## Site layout (company site + IQ Checker)

- `https://goodlance.solutions/` is the company website. Its files live in `company_site/`
  (`index.html`, `style.css`, `script.js`, `assets/`, `services/`) and are served at the site
  root by WhiteNoise (`WHITENOISE_ROOT`). Add or replace files there and push.
- `https://goodlance.solutions/iqcheck/` is the IQ Checker (login, tests, pricing, admin at
  `/iqcheck/admin/`). All its URLs come from `iqproject/urls.py`.
- `/ads.txt` stays at the root because Google looks for it there.
- The Razorpay webhook URL is `https://<your-site>/iqcheck/payments/webhook/`.
