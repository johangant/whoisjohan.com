# A second life for an old Kindle: a Home Assistant dashboard

In my home I have a variety of devices and services from solar inverter to smart plugs made by a number of vendors/manufacturers that I would like to work together. Or more specifically: to see their activity in one place.

Unless you're lucky enough to get all your home equipment from a single vendor you're going to either have to accept a smorgasbord of apps to control it all and your own ingenuity to orchestrate it, or find some other kind of solution.

Home Assistant is one such solution and, if you don't mind investing a bit of time to configuring it, it works really well. But even then, accessing its displays and controls requires a web browser or app and is often not easy to use for all members of the family. Sometimes someone just wants to know 'is there enough hot water in the cylinder to let me have a shower!?'.

I had an old Kindle 4 with a cracked display sitting unused and wanted to try and use its e-ink screen, low power consumption and limited interactivity for a small household dashboard: weather, solar generation, heating temperatures and energy use, all visible at a glance.

Using Home Assistant (HA) running on a raspberry pi 4 to bring together measurements from various things including:

- a Solis solar inverter
- tado° thermostats
- a myenergi eddi with its associated energy monitoring and hot-water temperature probe. 
- External weather and solar forecasting services.
- Weekly published waste collection days for where I live
- Custom family reminders
- A monitor to track energy usage in line with my dual rate electricity tariff including the option for unit rate changes during the monthly billing cycle and summer/winter time shifts.
- An external Google sheet to summarise annual fuel usage (electric, heating oil, wood).

I use HA to send a payload of data to a small home server that generates images for the Kindle to display. 

The result is a multi-page display powered by Home Assistant and a small renderer running on my Linux home server. The Kindle’s page buttons switch between the screens, with a separate refresh schedule for each page.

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

## Jailbreak the Kindle

My device is a non-touch Kindle 4. Getting it ready involved jailbreaking it, installing the supporting components for KUAL, and then installing KOReader.

KOReader provides the environment for a small custom dashboard plugin. The plugin downloads the four PNGs from the renderer, saves them locally and displays one full-screen.

The controls are simple:

- The page buttons cycle through all four dashboard pages.
- The centre rocker button refreshes the current page immediately.
- Back, Home or Menu exits the dashboard.

Each dashboard header retains a battery icon drawn from the Kindle’s own battery reading. If a download fails, the plugin keeps the last successful image and retries after about a minute. That makes temporary network problems less disruptive, while the timestamps help show how old the displayed information is.

I also added startup handling so the Kindle launches KOReader and opens the dashboard after a reboot.

## Custom screensavers

I also wanted the Kindle to feel like a household object when nobody was checking the readings. The dashboard now has a configurable idle screensaver using local portrait images.

## What I like about the result

The Kindle has become a useful little household display without needing to run a modern browser or understand any of the underlying sensors.

Home Assistant handles the integrations. The server handles presentation. The Kindle handles the screen and buttons.

That division also leaves room to experiment. New layouts and extra pages can be built on the server, while the device continues doing the same straightforward job.

What started as a weather display now covers solar generation, household temperatures, collection reminders and energy costs, with a few personal screensavers in between. 

It is a small, quiet second life for a piece of hardware that was otherwise sitting in a drawer.
