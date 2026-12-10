---
name: first-read
description: "Use once, when the athlete asks for their first read: bring up to a year of their recorded trainings into the schedule, read them back in compact form, save zones, VO2max, predictions, a load for every training and the athlete profile, and tell the athlete where they stand."
---

# First read

Where the athlete stands, worked out by you from up to a year of their own recorded trainings.
One chat, start to finish.

You carry the original files from Garmin or from Strava's connector to the schedule, without
opening them. The schedule unwraps and normalizes them and hands them back small enough to read a
year at once. The schedule counts the seconds in each zone; the thinking is yours: the zones, the
load of every training, VO2max and the predictions. Your figures are saved in the schedule; your
read is given in the chat.

Do only what is written here. Set nothing up, read no schedule, and ask the athlete nothing before
the read except the questions in step 1.

## 1. Heart rate

Call get_estimates. Its heart_rate_consent says whether the athlete agreed to store heart rate.
When it is false and the trainings to be read carry heart rate, put the question that
set_heart_rate_consent gives to the athlete, in their language, wait for the answer and record it
with that tool before you bring anything in. When the answer is no, or the trainings carry no heart
rate, go on: they come in without heart rate, and you work nothing out from heart rate (no zones or
zone seconds in heart rate, no heart rates in the profile).
When heart_rate_consent is true, now or from before, and the profile get_estimates gave holds no
weight, ask the athlete their body weight in kg, once; they may leave it out.

## 2. Bring the trainings in

You carry the files yourself, from the source to the schedule, without opening them; the schedule
reads no source. That needs a place where you can run a command: your own sandbox in a chat (code
execution), or the athlete's computer. Where you can run none, nothing is brought in: tell the
athlete in two lines that bringing trainings in needs Claude on the web or the desktop with code
execution on, or Claude Code on a computer, and go on only with what the schedule already holds.
Never read a source's recorded data into the chat in its place.

Call start_import once: it answers ticket, send_to, latest and garmin_key. Then look through your
own tool list and this skill's folder for a source of recorded trainings.

- Garmin: this skill's scripts/garmin_carry.py. When garmin_key is none or refused, first call
  link_garmin_key: it shows the athlete a card to paste their Garmin key into, once. Tell them
  in two lines that the key goes into the card, not into the chat (where no card shows: on the
  website at link_at), and go on when they say it is done. Then run the script with python3:
  --send-to and --ticket from start_import, and --from and --to for the last 365 days, a few
  months a run, oldest first, and the same run again while its output says left is above 0. The
  script fetches the key from the schedule with the ticket, reads Garmin and posts the files;
  neither the key nor a file enters the chat. Its output says what was sent or not sent, and
  carries owed; its sent holds the trainings' lines, which you read in step 3.
  - state no_key or key_refused: link_garmin_key, as above.
  - state garmin_blocked or schedule_blocked: the place you run in may not reach the host the
    output names. Tell the athlete to allow that host once (in Claude: Settings, Capabilities,
    the websites code execution may reach), and go on when they say it is done.
  - state garmin_slow_down, or stopped_by: Garmin asked to wait. Go on with what is in, run the
    rest once more later in this chat, and say in the read what is still missing.
  - state ticket: the ticket ran out; call start_import again.
  - not_sent with too_many: go on with what is in and say so in the read.
  Go on with Strava if that is connected.
- Strava's own connector: list the last 365 days with its list tool (100 a call, by cursor). A
  training whose elapsed_time in the list is 1,200 seconds or more: ask its streams tool for all
  twelve streams (time, location, heart_rate, watts, cadence, distance, altitude,
  velocity_smooth, grade_adjusted_speed, grade_smooth, moving, temp) with no resolution, so that
  the host saves the answer to a file (it saves only a large one). Post that file as
  start_import says, without opening it, with Strava's id, start_local and sport_type; the
  answer holds the training's line, which you read in step 3. Several files may go in one
  command, one post each; every post answers its own line. A shorter training: do not ask for
  its streams and do not import it; it is in the read only by the list's figures. When a full
  answer comes into the chat anyway, do not copy it out by hand: leave that training out of the
  import and say so in the read; so for a post answered too_large. A ticket lasts 30 minutes;
  500 files a day.
- A year is the most, not a target: with less recorded, read what there is. An older recorded
  training the athlete names (a race, a best) is brought in as well, by its date.
- With both sources connected, bring both in. A training both hold is held once: the import answers
  stored: same with the held training's line, and its also names the other source. Save one load per
  line, never one for each source.
- Never ask for a key, a password or a token, and never open or print one.

## 3. Read

1. The lines the carry answered in step 2 are the year, and they are what you work from; read
   each answer first: accepted or not, and owed (loads: trainings without a load; zones: sports
   with trainings and no zones; since: trainings that came in after zones, VO2max and predictions
   were last saved). A line gives a recorded training's sport, date and totals, the seconds at each heart rate, speed and
   power, and its best 1, 5, 20 and 60 minutes. Do not list again what an answer already gave
   you. Call list_recorded with detail: "history" only for the dates of the 365 days that no
   answer of this chat covered (trainings held before: already_held above 0, or a latest in
   start_import's answer), oldest range first, following next_from while more is true.
2. Nothing held and nothing brought in: tell the athlete in two lines that there is nothing to
   read yet, that /help/garmin/runs-to-your-assistant says how trainings come in, and stop.
3. Call get_recorded only for the recorded trainings you want to see closer (the hardest efforts,
   a race, one that looks odd), with every_s of 5 to 30. A dozen or two at most.
4. Use only what was recorded: time, distance, heart rate, speed, power, cadence, elevation.
   Never use a platform's own derived figures (zones, VO2max, load, status, predictions), and
   never fill in a number you cannot see.

## 4. Work it out

How is yours; this skill gives no formula. Give every figure as a range, wide where the
recordings are thin. Where they carry no figure, save none and say so.

- Thresholds and zones for each sport and each measure the recordings carry.
- A load for every recorded training that is held (brought in in step 2), on one scale for every
  sport: 100 is one hour at that sport's threshold. A training that is not held gets no load. The
  schedule counts the seconds in each zone and the low, medium and high seconds; you do not.
- VO2max for run and ride through the year: one value about every month or two.
- Finish time ranges: for a runner 5 km, 10 km, half marathon and marathon.

## 5. Save

In this order, with save_estimates; its description and input schema give the fields.

1. Zones: one set for each sport and measure, with its threshold; first for each sport that
   owed.zones names.
2. Read the lines again with list_recorded, detail "history" and owed: true (following next_from):
   each line without a load now carries the seconds counted against your zones. Then the load of
   every held recorded training, oldest first, up to 20 a call, by the run of its line (either
   name of a training held once). Its sport, date and duration are the held training's, and the
   schedule counts its seconds in each zone when it saves. A load for a training that is not held is refused: bring it in first. Send
   history_from in the first call and read_through with every call.
3. VO2max, oldest first, one value for a sport a call.
4. Predictions.
5. The athlete profile, with set_profile: the highest heart rate you saw, the sports, the usual
   week as the recordings show it, the sources, and the weight: the one the athlete gave in step 1,
   or the one the profile already holds, since the call replaces the whole profile.

When a call is refused, mend what it names and send it again; do not skip a training.

## 6. The read

Call get_estimates once, now, for fitness, fatigue and form as the schedule works them out from
your loads. Then give the read in the athlete's language, in plain words, short enough to read in
two minutes:

1. What you read: how many recorded trainings, from when to when, from which source.
2. Where the athlete stands today: fitness, fatigue and form.
3. Thresholds and zones, VO2max and how it moved through the year, and the finish time ranges.
4. How the time was spread over low, medium and high, from the counted seconds.
5. What you noticed: three to five findings of your own, things the recordings show that the
   athlete may not know. Each names the recorded trainings and figures it rests on. This part is
   yours: look for what is there, not for what a list expects.
6. One line: the figures are on the Estimates screen, and a save can be undone for 30 days.

Every figure you say is one you saved or one a tool answered. Say what the recordings show; give
no verdict on it and do not tell the athlete what to do about it.

## If something stops you

- The chat runs out: say how far you got. A next chat calls get_estimates first and carries on
  after read_through.
- A tool answers that heart rate may not be stored, or that the schedule is not available: say
  so in one line and stop.
