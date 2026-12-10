# Astrologer API

> The hosted v3 API now uses independent LibEphemeris exclusively, with NASA-grade data directly from NASA/JPL. See the [v3 FAQ](https://kerykeion.net/astrologer-api/docs/v3/faq) for licensing details.


Astrologer API is a RESTful API that provides access to astrology calculations.
The API is still in beta, so exhaustive documentation is still to be written.

**_Remeber_**:
Always include the API key in the request headers.

Example:

```json
 headers: {
    'X-RapidAPI-Host': 'astrologer.p.rapidapi.com',
    'X-RapidAPI-Key': 'YOUR_API_KEY'
  }
```

# Endpoints:

## Get Now:

URL: `https://astrologer.p.rapidapi.com/api/v2/now`

Method: `GET`

Parameters: None

Returns the current astrological data in the following format:

```json
{
  "name": "Now",
  "year": 2022,
  "month": 5,
  "day": 11,
  "hour": 0,
  "minute": 19,
  "city": "GMT",
  "nation": "UK",
  "lng": -0.001545,
  "lat": 51.477928,
  "tz_str": "GMT",
  "zodiac_type": "Tropic",
  "local_time": 0.31666666666666665,
  "utc_time": 0.31666666666666665,
  "julian_day": 2459710.5131944446,
  "sun": {
    "name": "Sun",
    "quality": "Fixed",
    "element": "Earth",
    "sign": "Tau",
    "sign_num": 1,
    "position": 20.31678553278155,
    "abs_pos": 50.31678553278155,
    "emoji": "♉️",
    "point_type": "Planet",
    "house": "Third House",
    "retrograde": false
  },
  ...
```

## Get Birthchart:

URL: https://astrologer.p.rapidapi.com/api/v2/birth-chart

Method: `POST`

Parameters to be insterted in the body:

-   `name` - The name of the person to get the birthchart for.
-   `year` - The year of birth.
-   `month` - The month of birth.
-   `day` - The day of birth.
-   `hour` - The hour of birth.
-   `minute` - The minute of birth.
-   `latitude` - The latitude of the birth location.
-   `longitude` - The longitude of the birth location.
-   `city` - The name of city of birth.
-   `timezone` - The timezone of the birth location.
-   `language` - The language of the birth chart, currently just English, Italian and Portuguese are available.

Returns the birthchart of a subject in SVG format. Also includes the birthchart data and aspects in the following JSON format:

```json
{
  chart:
  "<?xml version="1.0" encoding="UTF-8"?> ...",
  aspects: [
    {
      "p1_name":"Sun"
      "p1_abs_pos":196.80745447441493
      "p2_name":"Mercury"
      "p2_abs_pos":188.14294949505657
      "aspect":"conjunction"
      "orbit":8.664504979358355
      "aspect_degrees":0
      "color":"#5757e2"
      "aid":0
      "diff":8.664504979358355
      "p1":0
      "p2":2
    },
    ...
],
  data: {
    "name": "Peter",
    "year": 2022,
    "month": 5,
    "day": 11,
    "hour": 0,
    "minute": 19,
    "city": "GMT",
    "nation": "UK",
    "lng": -0.001545,
    "lat": 51.477928,
    "tz_str": "GMT",
    "zodiac_type": "Tropic",
    "local_time": 0.31666666666666665,
    "utc_time": 0.31666666666666665,
    "julian_day": 2459710.5131944446,
    "sun": {
      "name": "Sun",
      "quality": "Fixed",
      "element": "Earth",
      "sign": "Tau",
      "sign_num": 1,
      "position": 20.31678553278155,
      "abs_pos": 50.31678553278155,
      "emoji": "♉️",
      "point_type": "Planet",
      "house": "Third House",
      "retrograde": false
    },
  ...
```

# Timezones:

Here a list of all the timezones:
https://gist.github.com/astrologiadavvero/0fd43d6970a9b63af41659ea78b885e9

# Copyright

Astrologer API is a project by Giacomo Battaglia, it's based on Kerykeion, which is from the same author and is a Python library for astrology calculations. All the tools underneath are built upon the Swiss Ephemeris and must preserve the copyright of the Swiss Ephemeris and the AGPL license.


## Version 3 update

The v3 API retains the original endpoints and chart formats, using LibEphemeris as its calculation engine and Kerykeion 3.5.0 installed from PyPI. The examples above are retained from the original documentation; the astrology endpoints for this version use `/api/v3/` rather than `/api/v2/`, and city lookup uses `/api/v1/city-data`. Swiss Ephemeris is no longer a runtime dependency. The original copyright and license attribution above is preserved.


## Frequently asked questions

**No Swiss Ephemeris license needed.** Hosted API access is governed by the applicable service terms.

**What does “NASA-grade precision” mean for Astrologer API?** LibEphemeris calculates planetary and lunar positions directly from [NASA/JPL DE440/DE441 ephemerides](https://ssd.jpl.nasa.gov/doc/de440_de441.html), including locally derived coefficients. Accuracy and coverage depend on the body and date.

**Is Astrologer API v3 independent of Swiss Ephemeris?** Yes. Hosted v3 uses LibEphemeris exclusively. See the [engine's sources and independent implementation policy](https://github.com/g-battaglia/libephemeris/blob/python-v4.1.0/docs/sources.md).

**Do I need a Swiss Ephemeris license?** No. You can use Astrologer API v3 with your RapidAPI subscription, without a separate Swiss Ephemeris license.

**Can I use the hosted API in a commercial or closed-source app?** Yes. You can call the hosted API from a closed-source app under the service terms. Self-hosted software has its own license terms.

**Do I need to upgrade to v6 or v6.1 to use LibEphemeris?** No. Hosted v3, v4, v5, v6 and v6.1 all use LibEphemeris. Keep your existing API version and request format.

[Full v3 FAQ](https://kerykeion.net/astrologer-api/docs/v3/faq) · [Licensing and data sources](https://kerykeion.net/astrologer-api/licensing)
