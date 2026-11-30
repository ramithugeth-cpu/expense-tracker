# 💰 Expense Tracker — Render Live Site

Muse එකේ තිබුණු Expense Tracker එකම, **Render (free)** එකේ live site එකක් විදිහට දුවන version එක.
සිංහල UI, කොළ gradient dashboard, emoji, animations — පරණ laptop එකේ (Windows 8/10/11, Intel HD Graphics) smooth දුවන විදිහට හදලා තියෙන්නේ.

**Features:** ගෙවීම් add / edit / delete / search, මාසෙන් මාසෙට යන්න පුළුවන්, වර්ග අනුව donut chart + bars, quick-add chips (dmedu / AP.LK / Echem), CSV backup download, Gmail එකෙන් Onepay receipts auto-detect (pending list එකේ තහවුරු කරලා විතරයි මුළු එකතුවට එකතු වෙන්නේ).

## අවංකව කියන්න ඕන දේවල් (2ක්)

1. **Render free එක නිදාගන්නවා:** මිනිත්තු 15ක් කවුරුත් site එක open නොකර තිබුණොත් service එක sleep වෙනවා. ඊට පස්සේ පළවෙනි load එකට තත්පර ~50ක් විතර යන්න පුළුවන්. හරියටම instant 24/7 ඕන නම් paid plan එකක් (~$7/month) ඕන.
2. **SQLite data එක නැති වෙන්න පුළුවන්:** Render free එකේ disk එක ephemeral — service එක restart / redeploy වුණොත් `expense.db` file එක නැති වෙන්න පුළුවන්. ඒ නිසා **කාලෙන් කාලෙට `/export.csv` එකෙන් backup එක download කරගන්න**. හරියටම permanent database එකක් ඕන නම් Render PostgreSQL (free tier එකකුත් තියෙනවා) වලට මාරු වෙන්න ඕන — ඒක ඕන නම් පස්සේ කියන්න.
3. **URL එක public:** Render URL එක දන්න කෙනෙක්ට site එක open කරන්න පුළුවන්. ඒ නිසා `APP_PASSWORD` එකක් දාන එක **ගොඩක් recommend කරනවා** (පහළ බලන්න).

## ඕන දේවල්

1. **GitHub account (free)** — files ටික upload කරන්න
2. **Render account (free)** — render.com
3. **Google account** — Gmail auto-detect ඕන නම් විතරයි (Step 3). Gmail ඕන නැත්නම් මේ step එක skip කරන්න පුළුවන් — manual entry විතරක් වැඩ කරනවා.

## Step 1 — GitHub එකට files දාන්න

1. github.com එකේ sign in වෙලා **New repository** ගහන්න — නම `expense-tracker`, Public තියන්න
2. මේ folder එකේ files ඔක්කොම upload කරන්න: `app.py`, `requirements.txt`, `render.yaml`, `Procfile`, `runtime.txt`, `templates/`, `.env.example`, `.gitignore`
3. ⚠️ `.env` file එකක් හදලා තියෙනවා නම් ඒක upload කරන්න **එපා** — ඒකේ ඇත්ත keys තියෙනවා නම්. `.env.example` එකේ keys නැහැ, ඒක upload වුණත් අවුලක් නැහැ.

## Step 2 — Render එකේ deploy කරන්න

1. render.com එකේ sign up වෙලා, **New → Web Service** ගහන්න
2. GitHub connect කරලා, `expense-tracker` repository එක select කරන්න
3. මේ විදිහට තියෙනවාද බලන්න:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
   - Plan: **Free**
4. **Environment Variables** වලට මේවා දාන්න:
   - `SECRET_KEY` — render.yaml එකෙන් auto generate වෙනවා, අතින් දාන්න ඕන නැහැ
   - `APP_PASSWORD` — ඔයාටම මතක password එකක් (උදා: `ramithu123` වගේ — ශක්තිමත් එකක් දාන්න). මේක දැම්මොත් site එක open කරද්දී password එක අහනවා.
   - `GOOGLE_CLIENT_ID` සහ `GOOGLE_CLIENT_SECRET` — Gmail ඕන නම් විතරයි, Step 3 එකෙන් ගන්න ඒවා
5. **Create Web Service** ගහන්න — deploy වෙන්න විනාඩි 2-3ක් යනවා
6. Deploy ඉවර වුණාම URL එකක් ලැබෙනවා, උදා: `https://expense-tracker.onrender.com`
   - ඒ URL එක browser එකේ open කරලා dashboard එක පෙන්නනවා නම් deploy එක හරි. `/health` එකේ `{"ok": true}` කියලා වැටෙනවා නම් server එක හරි.

## Step 3 — Gmail auto-detect setup (Google Cloud, free, එක පාරයි)

මේක ටිකක් දිගයි, ඒත් එක පාරයි කරන්න ඕන. පියවරෙන් පියවර:

1. **Google Cloud Console** — console.cloud.google.com එකේ sign in වෙන්න (ඔයාගේ Gmail account එකෙන්ම)
2. උඩින් **Select a project → New Project** — නම `expense-tracker`, **Create** ගහන්න
3. වම් menu එකෙන් **APIs & Services → Library** — හොයන්න **Gmail API**, open කරලා **Enable** ගහන්න
4. **APIs & Services → OAuth consent screen**
   - User type: **External** → Create
   - App name: `Expense Tracker`, User support email: ඔයාගේ Gmail එක, Developer contact: ඔයාගේ Gmail එක → Save and Continue
   - Scopes: **Add or Remove Scopes** → `.../auth/gmail.readonly` එක tick කරලා Save (මේක read-only — mail කියවනවා විතරයි, send කරන්නේ නැහැ)
   - Test users: **Add Users** → ඔයාගේ Gmail address එක (`ramithugeth@gmail.com` වගේ) add කරන්න → Save
   - ⚠️ App එක **Testing** mode එකේ තියෙද්දී, test users ලාට විතරයි login වෙන්න පුළුවන් — ඒක හොඳයි, ඔයා විතරයි use කරන්නේ.
5. **APIs & Services → Credentials → Create Credentials → OAuth client ID**
   - Application type: **Web application**, නම: `expense-tracker`
   - **Authorized redirect URIs** වලට මේක දාන්න (Render URL එක ඔයාගේ එකෙන් replace කරන්න):
     ```
     https://expense-tracker.onrender.com/auth/callback
     ```
   - **Create** ගහන්න — **Client ID** එකයි **Client Secret** එකයි පෙන්නනවා. ඒ දෙක copy කරගන්න. ⚠️ Secret එක කාටවත් share කරන්න එපා, screenshot වලත් දාන්න එපා.
6. Render එකේ **Environment Variables** වලට දාන්න:
   - `GOOGLE_CLIENT_ID` = Client ID එක
   - `GOOGLE_CLIENT_SECRET` = Client Secret එක
   - Save කරාම Render එක auto redeploy වෙනවා (විනාඩි 1-2ක්)
7. Site එක open කරලා, Onepay කොටසේ **📧 Gmail connect කරන්න** ගහන්න → Google login screen එකේ ඔයාගේ Gmail account එක select කරලා Allow කරන්න
8. ඊට පස්සේ **🔍 දැන් scan කරන්න** ගහන්න — Onepay receipts pending ලැයිස්තුවට එනවා, **✅ හරි** ගැහුවාම විතරයි මුළු එකතුවට එකතු වෙන්නේ

## පහසු alternative එක (Gmail setup එක අමාරු නම්)

Google Cloud setup එක කරගන්න බැරි නම්, Gmail auto-detect එක skip කරලා site එක manual විදිහට use කරන්න පුළුවන්:
- ගෙවීමක් කරාම **➕ ගෙවීමක් දාන්න** එකෙන් අතින් දාන්න
- dmedu / AP.LK / Echem chips tap කරලා ඉක්මනට පුරවගන්න පුළුවන්
- මාසේ අන්තිමට **⬇️ CSV download** කරලා backup එක තියාගන්න

Gmail auto-detect නැතුව අනිත් ඔක්කොම වැඩ කරනවා.

## දවසින් දවස use කරන විදිහ

- ගෙවීමක් දාන්න: **➕ ගෙවීමක් දාන්න** — කාටද, මොකටද, මුදල, දිනය, වර්ගය
- මාසය මාරු කරන්න: dashboard එක උඩ ‹ › බොත්තම්
- හොයන්න: 🔍 search box එකේ `dmedu` කියලා type කරන්න
- Onepay receipt එකක් ආවම: Onepay කොටසේ **🔍 දැන් scan කරන්න** → pending list එකේ **✅ හරි**
- Backup: **⬇️ CSV download**

## Files මොනවද තියෙන්නේ

| File | මොකක්ද |
|---|---|
| `app.py` | මුළු app එකම — Flask, SQLite, Gmail parser + OAuth, routes ඔක්කොම |
| `templates/index.html` | Dashboard UI (සිංහල, green gradient, donut chart, animations) |
| `templates/login.html` | Password login page එක |
| `requirements.txt` | Python libraries |
| `render.yaml` | Render deploy settings (free plan) |
| `Procfile` | `gunicorn app:app` — Render එක start කරන විදිහ |
| `runtime.txt` | Python 3.12 |
| `.env.example` | Env vars වල template එක (ඇත්ත keys නැහැ) |

## ප්‍රශ්න ආවොත්

- **Site එක load වෙන්නේ නැහැ / ~50s යනවා:** Render free එක sleep වෙලා හිටියා — refresh කරලා ටිකක් ඉන්න, ඊළඟ පාර ඉක්මනට load වෙනවා.
- **Gmail connect එකේ error එකක්:** Redirect URI එක Render URL එකට හරියටම match වෙනවාද බලන්න — `https://<ඔයාගේ-url>/auth/callback`, අන්තිමට `/` නැතුව. Google Cloud එකේ test users වල ඔයාගේ Gmail එක තියෙනවාද බලන්න.
- **Data නැති වුණා:** Render free disk එක ephemeral නිසා — CSV backup එකෙන් ආයෙත් දාන්න වෙන්නේ (ඒකයි backup එක වැදගත්).
- **Password අමතක වුණා:** Render dashboard එකේ Environment Variables වල `APP_PASSWORD` වෙනස් කරන්න.
