# A second life for an old Kindle: a Home Assistant dashboard

I had an old Kindle 4 sitting unused and wanted to give it a useful job. Its e-ink screen seemed ideal for a small household dashboard: weather, solar generation, heating temperatures and energy use, all visible at a glance.

Home Assistant brings together measurements from a Solis solar inverter, tado° thermostats and a myenergi eddi with its associated energy monitoring and hot-water temperature probe. External weather and solar forecasting services add the predictions. A small server turns that combined picture into images for the Kindle. A separate Google Sheets summary supplies annual household energy spending.

The result is a four-page display powered by Home Assistant and a small renderer running on my Linux home server. The Kindle’s page buttons switch between the screens, with a separate refresh schedule for each page.

The interesting part is how little the Kindle needs to do. All the data gathering and layout work happens elsewhere. It just downloads and displays pictures.

## Three parts, one dashboard

The setup has three main components:

- **Home Assistant**, running on a Raspberry Pi 4, collects the readings and sends JSON snapshots.
- **A Python renderer**, running in Docker Compose on my Linux home server, turns those snapshots into images.
- **The Kindle**, running KOReader with a custom plugin, downloads and displays the images.

The flow looks like this:

```
Weather forecast, solar inverter and household sensors
                         │
                         ▼
                   Home Assistant
                         │
                   JSON over HTTP
                         │
                         ▼
              Python renderer in Docker
                         │
                Four 600 × 800 PNGs
                         │
                         ▼
                 Kindle / KOReader
```

![Home Assistant sends JSON snapshots to a Python renderer, which serves four dashboard images to the Kindle.](/assets/notes/kindle-4/dashboard-flow.svg)

The renderer also fetches a small annual summary from Google Sheets, independently of Home Assistant.

Keeping those responsibilities separate makes the system easy to change. I can redesign the dashboard on the server without reinstalling anything on the Kindle, and Home Assistant only needs to know how to send the data.

## Home Assistant supplies the facts

Home Assistant already has most of the information I want to see. Rather than giving the Kindle access to Home Assistant itself, I added a YAML package containing scheduled automations and REST commands.

These send two separate snapshots to the renderer.

The **house snapshot** updates every five minutes. It includes hot-water temperature, upstairs and downstairs temperatures and heating targets, current electricity consumption, grid import and export, actual solar generation, the next waste collection, and daily and monthly electricity totals split by tariff.

The **weather snapshot** updates every six hours, at midnight, 6am, noon and 6pm local time. It includes the daily weather forecast and estimated solar production for today and tomorrow.

Both are also sent when Home Assistant starts.

Separating them means the frequently changing household readings can stay reasonably fresh without repeatedly requesting the weather forecast. The Kindle downloads the house page every five minutes, weather every six hours, energy every hour and the annual summary every 24 hours. The energy page uses the same house snapshot, so its slower screen refresh does not slow down Home Assistant’s underlying tracking.

For actual solar production, I use the readings from my Solis inverter. The forecast is a separate estimate, which lets the dashboard show how much electricity we have generated alongside how much was expected.

Missing readings remain missing. An unavailable temperature or power sensor should never quietly become a reassuring-looking zero.

## The server turns data into a display

The renderer is a small Python application using Pillow to draw the dashboard. Docker Compose runs it on the home server, and a persistent volume holds the latest snapshots and monthly energy rate-period archives.

It accepts authenticated JSON posts at two endpoints:

```
POST /ingest/house
POST /ingest/weather
```

It then serves four images:

```
GET /weather.png
GET /house.png
GET /energy.png
GET /annual.png
```

There is also a browser preview showing all four pages. That turned out to be particularly useful while working on the design: I could inspect changes on my laptop before waiting for the Kindle to refresh.

Each image is **600 × 800 pixels**, matching the Kindle’s portrait display. The layout uses strong black text, simple line icons and plenty of white space.

The renderer handles details such as converting larger power readings into kilowatts, matching forecasts to the correct calendar day, and marking delayed data. Timestamps matter on a display like this: an old image can look just as convincing as a fresh one.

## Four pages, controlled by real buttons

I settled on an instrument-panel style, with large numbers and clear divisions between sections. Each page has a specific job.

The first is **Weather + Solar**. It shows today’s conditions, forecast high and low temperatures, rainfall and wind speed in mph, followed by a compact forecast for tomorrow with a small weather icon. The main temperature is explicitly labelled as today’s forecast high so it cannot be mistaken for a live outdoor reading.

Below that is the solar section: actual generation today, the forecast total, a comparison bar, current generating power and tomorrow’s expected production.

The second page is **House**. It shows the hot-water temperature and upstairs and downstairs temperatures. Heating targets appear only when Home Assistant supplies a numeric target; when tado° returns no target, the display simply leaves that line out.

Current household power consumption gets one clear reading, followed by a smaller summary of energy imported and exported today. An earlier layout repeated similar power figures in several places. Condensing them makes the distinction between power being used now, in kW, and energy accumulated through the day, in kWh, much clearer.

At the bottom, **Next waste collection** shows the bin type and date from Home Assistant’s Waste Collection Schedule calendar. Beside it is a fixed weekly reminder: **Kerbie boxes — Boxes out by 7am on Fridays**. That second column is a household reminder, not a live service that knows about holiday changes.

The third page is **Energy**, showing daily and monthly electricity import and estimated costs, split between peak and off-peak usage. The fourth is **Annual energy**, bringing oil, electricity, wood and solar income together from a spreadsheet.

The Kindle’s physical page buttons cycle through all four pages. Images are cached locally, so a page turn does not need a network request.

## Tracking electricity against the tariff

For ongoing electricity tracking, I added daily and monthly Utility Meter helpers in Home Assistant, using the myenergi grid-import energy sensor. Grid import is the relevant measurement for purchased electricity: household consumption also includes electricity supplied by our solar panels.

Each meter has peak and off-peak counters. An automation selects the active tariff at startup and every minute, and template sensors calculate the corresponding costs.

My Share Energy EV tariff has an off-peak window that appears to move with the clocks: 1am–8am in winter and 2am–9am in summer. Expressing that as **01:00–08:00 UTC** throughout the year makes the switching logic straightforward.

I cross-checked the rates against my November 2026 direct-debit bill. The calculation uses the bill’s underlying rates with VAT added, retaining precision internally and rounding only for display. Standing charges are shown separately from energy costs.

The first version multiplied accumulated kWh by a fixed price. That works until the price changes: multiplying the entire month by the new rate would also reprice earlier consumption. I replaced that calculation with an incremental cost ledger in Home Assistant. Each new energy increment is charged at the applicable rate, while costs already recorded remain intact.

A small Home Assistant control card lets me enter the next peak, off-peak and standing rates, plus their effective date and time. Pressing Schedule saves those values; editing the form afterwards does not change the saved transition. It supports one future change at a time, which can be cancelled before it takes effect. At the chosen time, the calculation starts using the new prices without needing another configuration edit or restart. Changing prices does not change the peak/off-peak time windows.

The ledger also records rate periods within each calendar month. The energy page shows the latest two known periods, their prices and effective times, with a bar showing their shares of the recorded kWh. Usage accumulated before this tracking was introduced is labelled as an opening balance with an unknown rate split. I would rather show that gap than invent a precise-looking history. A saved future tariff change appears beneath the breakdown.

Home Assistant retains the current and previous month’s period records. Each house export also merges them into monthly JSON archives on the renderer’s persistent volume, keeping older months after they leave the HA ledger. Those archives hold period summaries, not every individual reading. They need their own backup alongside Home Assistant; another file in the same Docker volume is not an independent backup.

There are still limits. If a reading spans a price change, the calculation estimates the split using elapsed time within the relevant tariff window. Standing charges are booked as full days at the price effective at local midnight. An outage spanning a meter reset can leave unobserved usage missing, and the first tracking periods are partial. A calendar month also differs from a supplier’s billing period. This is useful ongoing feedback, not a replacement for the bill.

An hourly peak/off-peak graph is still a possible next step. The latest totals and rate-period summaries do not provide that detail; a graph would need a separate export of interval readings or Home Assistant statistics.

## A small spreadsheet feed for the annual picture

Some household costs are easier to maintain in a spreadsheet. Oil deliveries, wood purchases and solar income do not arrive through the same live sensors as electricity readings.

I already had an annual energy-cost tracker in Google Sheets. Rather than expose the whole workbook, I created a separate summary spreadsheet containing only the current year’s headline figures. An import formula selects the year automatically, so there are no row references to move each January.

That summary is shared for read-only access by anyone with the link. The renderer fetches its CSV output at startup and every 24 hours, then draws the annual page. It needs no Google credentials, but the summary should be treated as public information; only figures intended for the display belong there.

The page lists **Oil, Electric, Wood and Solar income**, with a net total calculated as spending minus solar income. The renderer checks the supplied total and keeps the last valid snapshot if a refresh fails.

Its footer says **Last fetched**, while the Home Assistant pages say **Last updated**. Fetching a spreadsheet successfully does not mean its figures were edited recently, so that wording matters.

## Giving the Kindle its new job

My device is a non-touch Kindle 4 running firmware 4.1.3. Getting it ready involved jailbreaking it, installing the supporting components for KUAL, and then installing KOReader.

KOReader provides the environment for a small custom dashboard plugin. The plugin downloads the four PNGs from the renderer, saves them locally and displays one full-screen.

The controls are simple:

- The page buttons cycle through all four dashboard pages.
- The centre rocker button refreshes the current page immediately.
- Back, Home or Menu exits the dashboard.

Each dashboard header retains a battery icon drawn from the Kindle’s own battery reading. If a download fails, the plugin keeps the last successful image and retries after about a minute. That makes temporary network problems less disruptive, while the timestamps help show how old the displayed information is.

I also added startup handling so the Kindle launches KOReader and opens the dashboard after a reboot. That boot integration is specific to this Kindle and its older firmware; it is a part I would check carefully before adapting the project to another model.

The device will normally stay connected to a wall charger. The dashboard keeps it awake to refresh regularly, so this setup prioritises convenience over battery life.

## Custom screensavers

I also wanted the Kindle to feel like a household object when nobody was checking the readings. The dashboard now has a configurable idle screensaver using local portrait images.

After ten minutes without a button press, it shows an image and rotates to the next every ten minutes. Both timings are configurable. The first button press returns to the same dashboard page, and background downloads continue while the idle image is showing.

I tried some Three Paw Forge designs, then removed them in favour of a grayscale snowy-house image and a small collection of illustrations and comics. Strong contrast and a 600 × 800 portrait composition work well on this screen. The snowy-house version is an AI-assisted adaptation of my photograph, rather than a strictly faithful crop.

The power button has a separate role. KOReader’s sleep screen is configured to use the same image folder instead of displaying the “Sleeping” message. During actual sleep the image stays static and dashboard updates pause; the rotating idle display keeps the device awake.

## A hidden diagnostic screen

Troubleshooting a screen that only displays pictures can be awkward. I added a hidden diagnostic view: hold Next and press Previous, then release both. It shows the device’s LAN address, battery charge, gallery image count, refresh intervals and recent download status. Page buttons browse the diagnostic screens, Centre reloads them, and Back returns to the dashboard.

It can also show the renderer’s latest data payloads and their timestamps. That access uses a separate debug token, kept on the device and server, so the ordinary image URLs do not expose the raw JSON. These are the latest snapshots at the time of the diagnostic request, which may be newer than the image currently cached on the Kindle.

An early version crashed when the diagnostic text widget handled a key press as a request to dismiss itself. Fixing that meant keeping the embedded text panel under the dashboard’s control. It was a useful example of something that looked straightforward in the code but needed testing with the physical buttons.

## Small details that made a difference

Most of the useful refinements came from living with the display: making wind speeds familiar, labelling the forecast high, removing repeated power readings and hiding empty heating targets.

The waste calendar also exposed a source-data problem. It showed a Tuesday collection when the usual day was Wednesday. The installed integration version had a known date-parsing issue, and I chose to upgrade to a beta containing the fix. It was a useful reminder to investigate the source rather than compensate by shifting dates in the renderer.

The screen itself now has damage in the lower-right corner. Rather than give up on the device, I adjusted the layouts to keep text, bars and footer timestamps out of that area. The renderer reserves a blank corner across all four dashboard pages, and the energy page has more space between its daily, monthly and rate-period sections. The margin is based on the physical screen and can be refined after checking it on the Kindle.

Clear timestamps help for the same reason. E-ink holds an old image perfectly well, so the dashboard needs to make delayed data visible instead of relying on the screen looking “live”. A delay warning is part of the downloaded image, though: it cannot change by itself while the Kindle keeps showing an old cached copy. The timestamp remains the useful reference during an outage.

## Why send JSON instead of sharing files?

My initial idea was to have Home Assistant write data to a Synology network share, then let the home server collect it and render the images.

That would work, but posting directly to the renderer made the setup simpler. There is no shared filesystem to mount and no separate job watching for new files.

Home Assistant sends a snapshot, the server stores it, and the Kindle fetches the resulting images on its own schedule.

The renderer stays on the home network. Incoming data posts require a bearer token, while the image endpoints are available to devices on that network. This is a household display service, so it does not need public internet exposure.

## What I like about the result

The Kindle has become a useful little household display without needing to run a modern browser or understand any of the underlying sensors.

Home Assistant handles the integrations. The server handles presentation. The Kindle handles the screen and buttons.

That division also leaves room to experiment. New layouts and extra pages can be built on the server, while the device continues doing the same straightforward job.

What started as a weather display now covers solar generation, household temperatures, collection reminders and energy costs, with a few personal screensavers in between. It is a small, quiet second life for a piece of hardware that was otherwise sitting in a drawer.
