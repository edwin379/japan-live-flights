# Japan Live Flights (JAL & ANA)

Live map of JAL and ANA domestic flights using ODPT realtime departure/arrival data.
A GitHub Action fetches fresh data every ~5 minutes and redeploys GitHub Pages; the page
animates estimated plane positions between updates.

Data: Public Transportation Open Data Center (ODPT) — https://ckan.odpt.org/dataset/?tags=航空-airline
Plane positions are estimated from departure/arrival times (straight line), not GPS.

## Setup
1. Settings → Secrets and variables → Actions → New repository secret: `ODPT_TOKEN` = your ODPT access token
2. Settings → Pages → Source: **GitHub Actions**
3. Actions → "Update live flight data" → Run workflow
4. Site: https://<username>.github.io/<repo>/
