# Pacado skills

Skills for an AI assistant that works with [Pacado](https://pacado.run), the training schedule a
runner keeps with their assistant. A skill is a short text that tells the assistant how to do one
job carefully. Pacado holds the schedule and runs no model; your assistant does the thinking.

This repository holds one skill.

| Skill | What it does | Get it |
|---|---|---|
| [First read](skills/first-read/SKILL.md) | Your assistant reads up to a year of your recorded trainings from Garmin or Strava, works out your zones and thresholds, your VO2max, finish time ranges and a load for every training, saves them, and tells you where you stand. | [ZIP](https://pacado.run/en/help/skills/first-read/first-read.zip) · [page](https://pacado.run/en/help/skills/first-read) |

## What is a first read?

A first read is where you stand, worked out by your assistant from at most the last year of your
own recorded trainings. The assistant finds the source you connected, brings the recorded
trainings into Pacado, reads them back in a compact form, and saves what it works out: your zones
and thresholds, your VO2max, for a runner a finish time range for 5 km, 10 km, half marathon and
marathon, a load for every recorded training, and a short athlete profile. Then it tells you what
it read and what it noticed, in plain words.

The skill is strict about evidence:

- Your assistant uses only what was recorded: time, distance, heart rate, speed, power, cadence
  and elevation.
- It never uses or copies Garmin's or Strava's own derived figures: their zones, VO2max, load,
  status or predictions.
- It never fills in a number it cannot see, and it gives every figure as a range.
- It does not tell you what to do about a number, and it gives no verdict on one.

More on [the skill's page](https://pacado.run/en/help/skills/first-read).

## What you need

- Pacado added to your assistant: [Connect Claude](https://pacado.run/en/help/start/connect-claude) or
  [Connect ChatGPT](https://pacado.run/en/help/start/connect-chatgpt).
- A source of recorded trainings your assistant can reach:
  [Garmin](https://pacado.run/en/help/garmin/runs-to-your-assistant) or
  [Strava](https://pacado.run/en/help/garmin/strava-to-your-assistant).
- The tick at **Store the heart rate my assistant records with a workout** on your account page.
  Saving estimates needs it.

## Install

You do not need a GitHub account for any of these.

### Claude, by a download

1. Download [first-read.zip](https://pacado.run/en/help/skills/first-read/first-read.zip).
2. In Claude, open **Customize**, then **Skills**.
3. Choose **+**, then **Upload a skill**, and upload the ZIP.
4. Switch **Code execution and file creation** on under **Settings**, then **Capabilities**.
   Skills need it.

Then say: "Give me my first read."

Use the link above, not the green **Code** button's "Download ZIP" on this page. That one packs
the whole repository, and Claude takes one skill per ZIP.

### Claude, as a plugin

Where your Claude shows plugins, add this repository as a marketplace by its address,
`pacadoruns/skills`, and install the plugin `pacado`. It brings the Pacado connector and the
skill together. In Claude Code:

```
/plugin marketplace add pacadoruns/skills
/plugin install pacado@pacado-skills
```

### ChatGPT, or any other assistant

A skill is plain text. Open [SKILL.md](https://pacado.run/en/help/skills/first-read/SKILL.md) and paste it into a Project's
instructions, or wherever the assistant keeps lasting instructions, or at the start of a chat.

### Without installing anything

Where your assistant can open links, paste this into a chat:

> Read https://pacado.run/en/help/skills/first-read/SKILL.md and follow it.

### From a command line

```
npx skills add pacadoruns/skills
```

## Questions

### How do I get Claude to read my Garmin runs?

Link your own Garmin key once at Pacado. With this skill, Claude fetches your recorded trainings
from Garmin itself, hands each file to Pacado unopened, and reads them back lap by lap. Pacado
never reads from Garmin. It works in Claude on the web and the desktop app with code execution
on, after you allow two websites once, and in Claude Code. The steps are on
[Link your Garmin data to Claude](https://pacado.run/en/help/garmin/runs-to-your-assistant).

### Can an assistant work out my heart rate zones and VO2max from my own trainings?

Yes. That is what the first read does. The skill gives the assistant no formula: how it works out
thresholds, zones, loads, VO2max and predictions is its own working, from what was recorded.
Pacado stores the figures as given, with a note on how each was worked out.

### Does it work with Strava?

In Claude, through Strava's own connector, whose trainings your assistant carries to Pacado
where it can run a command. See
[Link your Strava data to your assistant](https://pacado.run/en/help/garmin/strava-to-your-assistant).

### Is Pacado a coach?

No. Pacado holds the schedule, shows it and sends workouts to Garmin. It runs no model and gives
no training advice. You and your assistant decide what goes in the schedule.

### Where is everything else?

On [pacado.run](https://pacado.run): [the help pages](https://pacado.run/en/help), and
[how to install a skill](https://pacado.run/en/help/skills/install-a-skill).

## About this repository

The files here are written from Pacado's own source each time a skill changes, so a change made
here by hand is overwritten. If something in a skill is wrong or unclear, open an issue.

If a skill here was useful to you, a star helps other runners find it.

## Licence

[MIT](LICENSE). What Pacado stores and why is in its [privacy notice](https://pacado.run/en/privacy). Claude, ChatGPT, Garmin and Strava are trademarks of their owners; Pacado is not
affiliated with them.
