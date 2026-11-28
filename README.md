# tracksat
track the satellites and provide the metadata of all the satellites going across globe owned by different countries.

A live 3D globe of active satellites, built with Claude. Hosted free on GitHub Pages
at https://tracksat.live, with orbit data refreshed from CelesTrak every 6 hours.

## Hosting setup

1. In the repository: **Settings > Pages > Source: GitHub Actions**.
2. On the same page, set **Custom domain** to `tracksat.live` and save.
3. At the domain registrar, add these **DNS records** (remove any default parking records):

   | Type  | Name | Value |
   |-------|------|-------|
   | A     | @    | 185.199.108.153 |
   | A     | @    | 185.199.109.153 |
   | A     | @    | 185.199.110.153 |
   | A     | @    | 185.199.111.153 |
   | CNAME | www  | yogeeinstruz-dotcom.github.io |

4. When GitHub shows the domain check has passed, tick **Enforce HTTPS**.
5. **Actions > Deploy TrackSat > Run workflow.** Do this after step 4, so the LinkedIn
   preview image gets the right address.
6. Open https://tracksat.live and check that the "Orbit data" date is today.

## Keeping it running

- If a data download fails, the run fails and the last good site stays online.
  Check the Actions tab: CelesTrak may limit or block some requests. Do not run the
  workflow repeatedly; see https://celestrak.org/usage-policy.php
- GitHub pauses scheduled workflows in a public repository after 60 days without
  repository activity. Re-enable it in the Actions tab if that happens.
- GitHub Pages has a soft limit of 100 GB of traffic a month.

## Credits

Orbit data: CelesTrak. Map: Natural Earth. Orbit maths: satellite.js (MIT).
Fonts: Chakra Petch and Barlow (SIL Open Font License).
