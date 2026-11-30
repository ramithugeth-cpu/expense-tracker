# 💰 Expense Tracker — Vercel Live Site (Free, Card එකක් ඕන නැහැ)

Muse එකේ තිබුණු Expense Tracker එකම, **Vercel (free / Hobby)** එකේ live site එකක් විදිහට දුවන version එක.
සිංහල UI, කොළ gradient dashboard, emoji, animations — පරණ laptop එකේ (Windows 8/10/11, Intel HD Graphics) smooth දුවන විදිහට හදලා තියෙන්නේ.

**Features:** ගෙවීම් add / edit / delete / search, මාසෙන් මාසෙට යන්න පුළුවන්, වර්ග අනුව donut chart + bars, quick-add chips (dmedu / AP.LK / Echem), CSV backup download + restore, Gmail එකෙන් Onepay receipts auto-detect (pending list එකේ තහවුරු කරලා විතරයි මුළු එකතුවට එකතු වෙන්නේ).

## අවංකව කියන්න ඕන දේවල්

1. **Vercel free (Hobby) එකට card එකක් ඕන නැහැ:** deploy කරන්න card details අහන්නේ නැහැ. (Render free එකේ වගේ නෙවෙයි.)
2. **Data permanent නැහැ — මේක තමයි ලොකුම limit එක:** Vercel serverless නිසා SQLite DB එක `/tmp/expense.db` එකේ තියෙන්නේ. Cold start / redeploy වුණාම data **නැති වෙන්න පුළුවන්**. ඒ නිසා:
   - නිතර **⬇️ CSV download** කරලා backup එක තියාගන්න
   - Data නැති වුණොත් **↩️ CSV restore** එකෙන් ආයෙත් දාන්න පුළුවන් (ඒක app එකේම තියෙනවා, list එකේ පහළ)
   - මේකේ free Postgres / permanent database එකක් නැහැ — ඒක දාන්න ඕන නම් පස්සේ කියන්න, ඒකට වෙන setup එකක් ඕන.
   - UI එකේම උඩින් මේ warning එක පෙන්නනවා.
3. **URL එක public:** Vercel URL එක දන්න කෙනෙක්ට site එක open කරන්න පුළුවන්. ඒ නිසා `APP_PASSWORD` එකක් දාන එක **ගොඩක් recommend කරනවා** (පහළ බලන්න).
4. **Gmail token එකත් DB එකේමයි:** Gmail connect කරපු token එක settings table එකේ save වෙන්නේ — DB එක නැති වුණොත් Gmail ආයෙත් connect කරන්න වෙනවා.

## ඕන දේවල්

1. **GitHub account (free)** — දැනටමත් තියෙනවා: `ramithugeth-cpu/expense-tracker`
2. **Vercel account (free)** — vercel.com, GitHub එකෙන්ම sign up / login කරන්න පුළුවන්
3. **Google account** — Gmail auto-detect ඕන නම් විතරයි (Step 3). Gmail ඕන නැත්නම් මේ step එක skip කරන්න පුළුවන් — manual entry විතරක් වැඩ කරනවා.

## Step 1 — GitHub repo එක update කරන්න (ලේසිම විදිහ)

අලුත් repo එකක් හදන්න ඕන නැහැ — දැනටමත් තියෙන `ramithugeth-cpu/expense-tracker` repo එකම update කරනවා:

1. github.com එකේ repo එක open කරන්න: https://github.com/ramithugeth-cpu/expense-tracker
2. මේ folder එකේ files ටික upload / replace කරන්න:
   - **අලුතෙන් දාන්න:** `vercel.json`, `api/index.py`
   - **Replace කරන්න (අලුත් version එකෙන්):** `app.py`, `requirements.txt`, `templates/index.html`, `templates/login.html`, `.env.example`, `.gitignore`, `README.md`
   - **අයින් කරන්න (optional, cleaner වෙන්න):** `render.yaml`, `Procfile`, `runtime.txt` — මේවා Vercel එක ignore කරනවා, තිබුණත් deploy එකට අවුලක් නැහැ, ඒත් Render files නිසා අයින් කරන එක පැහැදිලියි.
3. ⚠️ `.env` file එකක් හදලා තියෙනවා නම් ඒක upload කරන්න **එපා** — ඒකේ ඇත්ත keys තියෙනවා නම්. `.env.example` එකේ keys නැහැ, ඒක upload වුණත් අවුලක් නැහැ.

## Step 2 — Vercel එකේ deploy කරන්න (Card එකක් ඕන නැහැ)

1. **vercel.com** එකේ **Sign Up / Login → Continue with GitHub** ගහන්න (GitHub account එකෙන්ම)
2. Dashboard එකේ **Add New → Project** ගහන්න
3. **Import Git Repository** වලින් `ramithugeth-cpu/expense-tracker` select කරන්න → **Import**
4. Project settings මේ විදිහට තියෙනවාද බලන්න:
   - Framework Preset: **Other** (Flask app එකක් නිසා Next.js වගේ එකක් නෙවෙයි)
   - Root Directory: `./` (default)
   - Build Command / Output Directory: හිස්ව තියන්න — `vercel.json` එකෙන් හැම request එකක්ම `api/index.py` එකට යවනවා
5. **Environment Variables** වලට මේවා දාන්න:
   - `SECRET_KEY` — දිග random අකුරු ටිකක් (උදා: අකුරු+ඉලක්කම් 32ක් විතර). Vercel එකේ generate කරන option එකක් නැත්නම් ඔයාම එකක් type කරන්න.
   - `APP_PASSWORD` — ඔයාටම මතක password එකක් (ශක්තිමත් එකක් දාන්න). මේක දැම්මොත් site එක open කරද්දී password එක අහනවා. **මේක දාන එක recommend කරනවා**, URL එක public නිසා.
   - `GOOGLE_CLIENT_ID` සහ `GOOGLE_CLIENT_SECRET` — Gmail ඕන නම් විතරයි, Step 3 එකෙන් ගන්න ඒවා. මුලින් deploy කරද්දී මේ දෙක නැතුව deploy කරන්න පුළුවන්, පස්සේ දාලා redeploy කරන්න.
6. **Deploy** ගහන්න — deploy වෙන්න විනාඩි 1-3ක් යනවා
7. Deploy ඉවර වුණාම URL එකක් ලැබෙනවා, උදා:
   ```
   https://expense-tracker-ramithugeth-cpu.vercel.app
   ```
   (ඔයාගේ URL එක ඊට ටිකක් වෙනස් වෙන්න පුළුවන් — dashboard එකේ පෙන්නන එකම use කරන්න.)
   - ඒ URL එක browser එකේ open කරලා dashboard එක පෙන්නනවා නම් deploy එක හරි. `/health` එකේ `{"ok": true}` කියලා වැටෙනවා නම් server එක හරි.

## Step 3 — Gmail auto-detect setup (Google Cloud, free, එක පාරයි)

මේක ටිකක් දිගයි, ඒත් එක පාරයි කරන්න ඕන. **පළවෙනි පාරට Vercel URL එක ලැබුණට පස්සේ** තමයි මේක කරන්න පුළුවන් (redirect URI එකට URL එක ඕන නිසා):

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
   - **Authorized redirect URIs** වලට මේක දාන්න (Vercel URL එක ඔයාගේ එකෙන් replace කරන්න — අන්තිමට `/` නැතුව, හරියටම මේ විදිහට):
     ```
     https://<ඔයාගේ-vercel-url>/auth/callback
     ```
     උදා: `https://expense-tracker-ramithugeth-cpu.vercel.app/auth/callback`
   - **Create** ගහන්න — **Client ID** එකයි **Client Secret** එකයි පෙන්නනවා. ඒ දෙක copy කරගන්න. ⚠️ Secret එක කාටවත් share කරන්න එපා, screenshot වලත් දාන්න එපා.
6. Vercel එකේ **Project → Settings → Environment Variables** වලට දාන්න:
   - `GOOGLE_CLIENT_ID` = Client ID එක
   - `GOOGLE_CLIENT_SECRET` = Client Secret එක
   - Save කරාම **Deployments → ⋮ → Redeploy** කරන්න (env vars වෙනස් වුණාම redeploy ඕන)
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
- Backup: **⬇️ CSV download** — නිතර ගන්න, data නැති වුණොත් **↩️ CSV restore** එකෙන් ආයෙත් දාන්න

## Files මොනවද තියෙන්නේ

| File | මොකක්ද |
|---|---|
| `app.py` | මුළු app එකම — Flask, SQLite (/tmp), Gmail parser + OAuth, routes ඔක්කොම, CSV export + import |
| `api/index.py` | Vercel serverless entry point — සියලු requests app.py එකට යවනවා |
| `vercel.json` | Vercel routing — හැම path එකක්ම `/api/index.py` එකට rewrite කරනවා |
| `templates/index.html` | Dashboard UI (සිංහල, green gradient, donut chart, animations) + data-ephemeral warning + CSV restore |
| `templates/login.html` | Password login page එක |
| `requirements.txt` | Python libraries (Flask + Google API, gunicorn නැහැ — Vercel එකට ඕන නැහැ) |
| `.env.example` | Env vars වල template එක (ඇත්ත keys නැහැ) |

## ප්‍රශ්න ආවොත්

- **Deploy එක fail වුණා:** Vercel dashboard එකේ deployment logs වල error එක බලන්න — බොහෝ වෙලාවට `requirements.txt` / `vercel.json` එකේ අවුලක්. `vercel.json` එක valid JSON ද කියලා බලන්න.
- **Site එක open වෙන්නේ නැහැ / 500 error:** Environment Variables වල `SECRET_KEY` දාලා තියෙනවාද බලන්න. Logs වල Python error එකක් තියෙනවාද බලන්න.
- **Gmail connect එකේ error එකක්:** Redirect URI එක Vercel URL එකට හරියටම match වෙනවාද බලන්න — `https://<ඔයාගේ-url>/auth/callback`, අන්තිමට `/` නැතුව. Google Cloud එකේ test users වල ඔයාගේ Gmail එක තියෙනවාද බලන්න. Env vars දැම්මට පස්සේ redeploy කළාද බලන්න.
- **Data නැති වුණා:** Vercel serverless නිසා — CSV backup එකෙන් **↩️ CSV restore** කරන්න. ඒකයි backup එක වැදගත්.
- **Password අමතක වුණා:** Vercel dashboard එකේ Environment Variables වල `APP_PASSWORD` වෙනස් කරලා redeploy කරන්න.
- **Vercel එක card එකක් ඉල්ලුවොත්:** Hobby / free project එකකට card ඕන නැහැ — card ඉල්ලනවා නම් ඒක paid feature එකක් හරි වෙන plan එකක් හරි select වෙලා වෙන්න පුළුවන්. Card details දාන්න කලින් නවත්තලා අහන්න.
