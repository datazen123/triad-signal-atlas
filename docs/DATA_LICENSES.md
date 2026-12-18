# Third-party data: terms and self-assessments

Each live dataset on the page is fetched from its official source. This file records the terms we checked and how our use fits. Record counts come from `data/live/*.json`.

| Dataset | Terms checked | Our use | Fit |
|---|---|---|---|
| UN Comtrade (`comtrade.json`) | [Re-dissemination of data](https://uncomtrade.org/docs/re-dissemination-of-data/), UN Comtrade Help Center | One table of ~32 annual totals (US, China, Russia; reporter and mirror). Free site, no ads, no accounts, no download, no API or feed. One automated request a month. | **Free, no permission or fee.** The policy allows "limited publication in a few tables, graphs, or visualisations" and free visualisation apps, with the 100,000-record threshold measured on records stored. Credit shown as "Source: UN Comtrade". UN Comtrade Support (18 Dec 2026) asked us to self-assess and to contact subscriptions@un.org only if a fee applies; it does not. |
| OpenAlex | CC0 | Yearly co-authorship counts | Free |
| Nobel Prize API | Nobel Prize Outreach, open API | Laureate birth and affiliation countries | Free with credit |
| Federal Register API | US government work, public domain | Yearly document counts | Free |
| IMF PortWatch | IMF open data terms | Weekly chokepoint transit counts | Free with credit |
| CelesTrak SATCAT | CelesTrak, free for non-commercial use with credit | Active payload counts by owner | Free with credit |
| UN DESA Migrant Stock | UN open data | Bilateral stock totals between seven powers | Free with credit |

## The UN Comtrade file in this repository
`data/live/comtrade.json` holds the ~32 original figures, unchanged. It is © United Nations and is **excluded from this repository's own licence**. It stays well under the 100,000-record threshold. Do not add bulk Comtrade extracts here; keep new Comtrade uses to small, displayed tables.

## Correspondence
- 2026-12-17: permission request sent to comtrade@un.org.
- 2026-12-18: reply: self-assess under the re-dissemination policy; fees only via subscriptions@un.org if applicable.
- 2026-12-19: self-assessment above recorded; credit line added to the page.
