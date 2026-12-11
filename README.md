# Game of War – Daily Jewel Auto-Claim

Claims your free 75 daily jewels from the Game of War web store automatically, every day. Free, runs on GitHub, no PC needed.

## Setup (5 mins, works on phone)

1. Make a free GitHub account if you don't have one.
2. Tap **Use this template → Create a new repository**.
   - Name it anything.
   - Set it to **Private** (important!).
3. In your new repo go to **Settings → Secrets and variables → Actions → New repository secret** and add:
   - `GOW_USER` – your Game of War web store email
   - `GOW_PASS` – your Game of War web store password
   - `GOW_CHARACTERS` – *(optional)* your character name(s), comma-separated, exactly as shown on the site. e.g. `MyChief,MyFarm`. Leave it out if you only have one.
4. Go to **Actions** → enable workflows if asked → **GoW daily jewel → Run workflow** to test.

Green tick = done. It then runs by itself every day after the midnight reset.

## Notes
- Your password is stored as an encrypted GitHub secret – nobody else (including whoever made this template) can see it.
- Only works with email + password logins on gameofwar-fireage.com, not Facebook/Google sign-in.
- GitHub sometimes runs scheduled jobs a few hours late – that's normal, it still claims that day.
- If GitHub emails you about disabling the workflow after 60 days, just push any small change to keep it alive.
- Use at your own risk – this automates a web page, and Machine Zone could change it or object.
