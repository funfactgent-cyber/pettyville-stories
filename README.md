# Story Bot

Three times a day it writes an original funny drama or petty-revenge story, voices it, animates it,
and posts it to TikTok, Instagram Reels and YouTube Shorts. It runs on GitHub's computers, so yours can be off.

Cost: $0, using the free plans of GitHub, Google AI Studio and Buffer. No card needed.

## Setup (about 30 minutes, once)

**1. Accounts.** Have a TikTok, an Instagram **professional** account (free switch in Instagram settings)
and a YouTube channel.

**2. Buffer.** Sign up at buffer.com on the Free plan and connect those three channels.
Then create an API key at https://publish.buffer.com/settings/api

**3. Gemini.** Get a free key at https://aistudio.google.com/apikey. Do not turn on billing.
On the free tier, Google may use what the bot sends to improve its products.

**4. GitHub.** Create a new **public** repository (public is what makes the hosting free).
Upload everything in this folder, including the hidden `.github` folder. On a Mac, press
Cmd+Shift+. in Finder to see it. If it won't upload, use Add file > Create new file, name it
`.github/workflows/daily.yml` and paste the contents in.

**YouTube** uses its own free Google Cloud project instead of Buffer, whose free plan cannot auto-publish there.
It needs three more secrets: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

**5. Keys.** Repository Settings > Secrets and variables > Actions > New repository secret:
- `GEMINI_API_KEY`
- `BUFFER_API_KEY`

Never put a key in a file. The repository is public; secrets are not.

**6. Hosting.** Settings > Pages > Source: **GitHub Actions**.

## Test, then turn it on

1. Actions > Make and post a story > Run workflow, with "Also post" **off**.
   Download the video from the bottom of the finished run.
2. Run it again with "Also post" **on**. This one is public. Check it on all three apps.
3. Settings > Secrets and variables > Actions > **Variables** > New: `AUTOPOST` = `on`.
   It now posts three times a day by itself.

**To stop:** set `AUTOPOST` to `off`.

## Changing things

- The 50 characters: `storybot/cast.py`, one line each
- The "Follow for more" ending and handles: the bottom of `settings.toml`
- Hashtags: `storybot/hashtags.py`
- Tone, channel name, length, music: `settings.toml`
- How often videos get a low, middle or high petty score: `[petty]` in `settings.toml`. What each kind means for the story: `storybot/petty.py`
- Posting times: `POSTS` in `storybot/clock.py`. If you move them by more than an hour, move the `cron` hours in `.github/workflows/daily.yml` too
- Your own script: copy `samples/story.json`, edit it, run `python bot.py make --story yourfile.json`

## Built-in checks

- Each story is scored by a second AI edit. If nothing is good enough, that video is skipped.
- Past stories are remembered so premises are not repeated.
- A blocked-word list stops violent or sexual words and "true story" claims. It is basic, not perfect.
- Posts carry each platform's AI label, and captions say the story is fiction.
- If one platform fails, the others still post, and the run shows as failed so GitHub emails you.

## The town and its secret

Every story shares one town (`storybot/town.py`): someone from an earlier story returns, the Petty Meter climbs, Judge Crumb
asks for a verdict, a man in a yellow raincoat hides in one scene, and there is a hint about the secret: subtle (hidden in the background) at 2:15 pm and 7:15 pm, slightly bigger (Dottie) at 9:15 am. On Sunday evenings the
video is a chapter of the secret instead, from `stories/chapter-1.json` to `chapter-10.json`. `state/town.json` keeps the place.
Set `court = false` in `settings.toml` to drop the judge.

## Voices

Every video draws random voices from the 20 in `storybot/voices.py`. To drop one, delete its line.
