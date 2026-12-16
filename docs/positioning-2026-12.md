# Common Ground Atlas: due diligence (2026-12-16)

Scope: UN Comtrade terms, comparable projects, positioning, name risk, mission options. Every claim carries a URL. [UNVERIFIED] marks claims I could not confirm from a primary page. Facts about the Atlas itself (counts, 50/66 one-sided channels) come from the brief and the repo, not from outside sources.

Repo state (read only, not edited): the latest commit in `/home/user/triad-signal-atlas` (c824466) already pauses the Comtrade collector "pending permission". `pipeline/API_NOTES.md` says the page showed "32 figures" of annual TOTAL rows (one row per reporter, partner, flow and year).

---

## 1. UN Comtrade: current terms

### 1.1 Where the terms live now
- `comtradeplus.un.org` now 301-redirects to `comtrade.un.org` (observed 2026-12-16 when fetching https://comtradeplus.un.org/ and https://comtradeplus.un.org/TermsOfUse). The old `/TermsOfUse` and `/licenseagreement.html` paths return 404.
- The current binding text is the **Usage Agreement** at https://comtrade.un.org/en/license-agreement (no date shown).
- The UNSD policy text is in the UN Comtrade Help Center: https://uncomtrade.org/docs/policy-on-comtrade-data-use/ and https://uncomtrade.org/docs/re-dissemination-of-data/ (only a "© 2026" footer, no policy date). There is an older mirror at https://comtradewiki.azurewebsites.net/?p=459 and ?p=893.
- unstats.un.org: I found no current standalone terms page there. Older UNSD documents point to a "Policy on use and re-dissemination of UN COMTRADE data" PDF dated 11 August 2010 (cited via https://datacatalog.worldbank.org/search/dataset/0039673/World-Integrated-Trade-Solution-UN-COMTRADE). Treat the 2010 PDF as superseded by the Help Center [UNVERIFIED that it is formally superseded].

### 1.2 What the Usage Agreement says (https://comtrade.un.org/en/license-agreement)
- "Except as may otherwise be expressly permitted by applicable law, any copying, automated browsing or downloading, redistribution, publication, or commercial exploitation of any material contained on or otherwise made available to you … is strictly prohibited without the prior written permission of the United Nations."
- "you may not alter or remove any copyright symbol or other identification or any information concerning authorship…"
- "The United Nations shall have the sole and exclusive right at any time to alter or amend this Usage Agreement…"
- "Any requests for permission to reproduce or otherwise use any material … should be directed to The Director of the United Nations Statistics Division:" followed by an email rendered as "comtradeun.org", which is evidently an obfuscated **comtrade@un.org**.
- The agreement has **no** non-commercial, academic or derived-data carve-out. Note also that the Atlas's daily automated pull is "automated … downloading" under this text.

### 1.3 What UNSD policy says (https://uncomtrade.org/docs/policy-on-comtrade-data-use/)
- "The United Nations copyright UN Comtrade data."
- "UN Comtrade data are provided for internal use only and may not be re-disseminated in any form without UNSD's permission."
- "Internal use is defined as only for use by staff members of the institutional unit" … "internal use explicitly excludes data dissemination to any entity outside the institutional unit."
- Outside a joint project, "permission from UNSD for sharing UN Comtrade data is necessary, and a license to distribute with a fee may apply."
- Citation: "refer to the data source as 'UN Comtrade.'" Contact: comtrade@un.org.

### 1.4 Re-dissemination rules and exemptions (https://uncomtrade.org/docs/re-dissemination-of-data/)
- Definition: "Re-dissemination means reusing UN Comtrade data as-is, without any transformation, in other data platforms (printed or online) and not for internal use."
- The page lists a "Free-of-charge data visualization and/or data analytics application" as a case that needs no licence. A sample case adds: "It is for public use free of charge."
- Small-data thresholds: "fewer than 100,000 original UN Comtrade records".
- Transformed data: "Data that has been meaningfully enhanced, modified, or combined with other information may be considered transformed … A distribution license fee does not apply to genuinely substantially different analytical outputs." Format conversion, renaming, sorting, filtering and rounding do **not** count as transformation (https://comtradewiki.azurewebsites.net/?p=893).
- Attribution: "Use 'Source: UN Comtrade.' Attribution does not replace any required distribution arrangement."
- Fee tiers: "No re-dissemination fee. Active subscription is encouraged." / "1 x Premium Pro…" / "1 x Premium Pro plus an ad-hoc fee…"
- Contacts: "Please contact subscriptions@un.org with details of your use case for pricing and licensing information." and "please contact comtrade@un.org with a description of your intended redistribution."
- The UN Shop page says the same: "Exception: No re-dissemination fee for … A small number of records (up to 100,000) … In Public/free-of-charge data visualization/analytics." It lists Premium Pro 1 for "(not-for-profit and academic institutions)" and gives subscriptions@un.org for licensing (https://shop.un.org/de/node/55).
- The World Bank's WITS terms: data "are made available for internal use only" and "may not be re-disseminated in any form without written permission" from UNSD. "Questions on re-dissemination should be addressed to comtrade@un.org" (https://wits.worldbank.org/WITS/wits/registration/PrintTermsAndCondition.htm).

### 1.5 Reading for the Atlas (32 annual totals, free, non-commercial)
- **Fee:** very likely none. The Atlas is free and public, and far below 100,000 records, which matches both exemptions above.
- **Permission:** still needed. The Usage Agreement requires "prior written permission" for publication, and the policy says "permission from UNSD". The exemptions remove the *fee*, but no text says they remove the *permission* requirement. Pausing was the right call.
- **Correct contact:** **comtrade@un.org**, addressed to the Director, UNSD. It is named in the Usage Agreement, the policy page, the re-dissemination page and WITS. Copy **subscriptions@un.org** only if pricing comes up. No separate "data licensing" form was found [UNVERIFIED that none exists].
- **Suggested request content:** a free non-commercial site; 32 annual TOTAL figures (mirror flows for US/China/Russia); daily automated pull of fewer than 100 records through the public preview API; display with "Source: UN Comtrade" and a link; whether the totals may also be stored in a public CC BY repo. Ask that the repo file be excluded from CC BY and listed as "© United Nations".
- **Mirror trade** (comparing what each side reports) may count as a "new indicator" (the gap) and so as transformed. The raw totals themselves are not transformed.

### 1.6 What comparable sites do
- **OEC:** uses CEPII BACI, which "relies on data from the United Nations Statistical Division (Comtrade dataset)" and is reprocessed (https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html). BACI's licence is Etalab 2.0, "any use is authorized, provided the source is mentioned" (https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/FAQ_BACI.html). OEC says its visualizations are CC0 (https://oec.world/en/support/faq; 403 here, so this comes from search snippets [UNVERIFIED]). Its terms restrict commercial exploitation (https://oec.world/en/resources/terms [UNVERIFIED, 403]). Lesson: **BACI is the cleanest legal route** to Comtrade-derived bilateral totals. Caveat: it lags by 1 to 2 years.
- **Harvard Atlas of Economic Complexity:** "a freely available public resource", reuse allowed "provided that users cite the Atlas and underlying data sources". UN Comtrade is named as the source for goods trade. No Comtrade permission statement is shown (https://atlas.hks.harvard.edu/data-downloads/).
- **WITS (World Bank):** passes the UN terms through to users, with internal use only and comtrade@un.org for re-dissemination (link above).
- **Our World in Data:** most third-party data "is subject to their license terms" (https://ourworldindata.org/faq).

---

## 2. Comparable projects

| Project | Covers | Audience | Funding | Licence / access | Cadence |
|---|---|---|---|---|---|
| Lowy Global Diplomacy Index | Embassy and consulate networks of 66 countries (https://lowyinstitute.org/global-diplomacy-index) | Policy, media | Lowy family gift plus diversified donors (https://lowyinstitute.org/about/funding-support) | Free web [licence UNVERIFIED] | Periodic; 2024 was the 5th edition, no 2026 edition found (https://www.lowyinstitute.org/publications/global-diplomacy-index-2024-key-findings) |
| CSIS ChinaPower | China's power across domains, explainers and data | Policy, students | Carnegie Corporation of NY (https://chinapower.csis.org/about-us/) | Free web [licence UNVERIFIED] | Rolling articles |
| CFR Global Conflict Tracker | About 30 conflicts, scored by impact on US interests (https://cfr.org/global-conflict-tracker) | Policy, educators | CFR (think tank) | Free web | Monthly reassessment (https://www.cfr.org/global-conflict-tracker/methodology) |
| Carnegie Global Protest Tracker | Major antigovernment protests since 2017 (https://carnegieendowment.org/features/global-protest-tracker) | Policy, media | Carnegie Endowment | Free web | Irregular [UNVERIFIED] |
| Brookings | Analysis, not a dataset | Policy | More than 80% from gifts and grants; donors disclosed (https://www.brookings.edu/about-us/finances) | Reports | Continuous |
| Pew Global Attitudes | Cross-national opinion, incl. views of US/China | Researchers, media | Subsidiary of the Pew Charitable Trusts; microdata needs an account (https://www.pewresearch.org/global/datasets) | Site terms require attribution (https://pewresearch.org/about/terms-and-conditions/) | Annual spring survey |
| AidData (GCDF 3.0) | Chinese development finance projects (https://aiddata.org/china) | Researchers, governments | W&M plus USAID, Hewlett, MacArthur, Ford, etc. (https://www.wm.edu/offices/revescenter/news/2021/aiddatas-new-dataset-of-chinese-development-projects-worth-843b-reveals-major-increase-in-hidden-debt.php) | Free download [licence UNVERIFIED] | Multi-year versions |
| GDELT | Machine-coded global news events | Data scientists | Founder-run [UNVERIFIED] | "unlimited and unrestricted use … including commercial", citation required (https://www.gdeltproject.org/about.html) | Every 15 min (https://gdeltproject.org/data.html) |
| Our World in Data | Broad development data | Public, educators | Mostly reader donations (https://ourworldindata.org/donate) | CC BY, third-party data excluded (https://ourworldindata.org/faq) | Continuous |
| ACLED | Political violence and protest events | Analysts, governments | Licences plus donors [UNVERIFIED] | EULA: free non-commercial; corporate and public-sector licences; AI limits (https://acleddata.com/eula) | Weekly [UNVERIFIED] |
| SIPRI databases | Arms transfers, military spending | Researchers, media | Swedish govt plus grants [UNVERIFIED] | Free use with attribution; licence needed to reproduce more than 10% or for commercial use (https://www.sipri.org/about/terms-and-conditions) | Annual (arms data updated 9 Mar 2026, https://www.sipri.org/databases/armstransfers) |
| Correlates of War | Wars, alliances, state capabilities | Academics | Historically NSF/USIP (https://www.icpsr.umich.edu/web/ICPSR/studies/9905/staff) | No commercial use; ask before redistributing (https://correlatesofwar.org/data-sets/) | Irregular |
| UNGA voting (Voeten) | Roll calls 1946–2022, ideal points | Academics | Academic | Harvard Dataverse [licence UNVERIFIED] (https://cran.r-project.org/web/packages/unvotes/readme/README.html) | About yearly |
| IEP Global/Positive Peace Index | Peace and "Positive Peace" scores | Policy, NGOs | Founding philanthropy plus data sales (https://www.economicsandpeace.org/consulting/data-licensing/) | CC BY-NC-SA 4.0; commercial use $2,000–4,000 | Annual |
| WEF/McKinsey Global Cooperation Barometer (newcomer, 3rd ed. Jan 2026) | 41 cooperation indicators, 5 pillars incl. peace and security (https://www.weforum.org/publications/the-global-cooperation-barometer-2026/in-full/) | Business, policy | WEF/McKinsey | Report | Annual |
| Search for Common Ground (name overlap) | Peacebuilding NGO, €38M across 34 countries in 2025 (https://www.sfcg.org/wp-content/uploads/2026/06/2025-Global-Impact-Report-AISBL.pdf) | Communities, donors | Grants (Carnegie, MacArthur, Packard…) (https://carnegie.org/grantee/search-for-common-ground/) | n/a | n/a |
| Common Ground Committee (name overlap) | US depolarization forums and the "Common Ground Scorecard" (https://www.guidestar.org/profile/27-3307423) | US public | Donations | n/a | n/a |

**Closest conceptual rival:** the WEF/McKinsey Cooperation Barometer. It also measures *cooperation*, not just conflict, but at the level of aggregate indices and with a corporate audience. **Closest data-craft rivals:** OWID (open, CC BY, explanatory) and Lowy GDI (diplomatic channels). No search found a free, open, daily site focused on the seven powers that pairs cooperation channels with sourcing-balance labels [UNVERIFIED: absence is hard to prove]. A search for "Common Ground Atlas" found no other active project under that name (web search, 2026-12-16).

### Where the Atlas is differentiated
It is primary-source first, and each channel carries a **sourcing-balance label**. None of the trackers above label one-sided sourcing per item. It covers **cooperation as evidence** (ISS, ITER, smallpox eradication, bridge-builders), where CFR, ACLED, SIPRI and COW record conflict and capability. It has a **daily, no-AI, self-healing pipeline** from official APIs, while Lowy, IEP, Pew and Barometer update annually or less. That pipeline also sidesteps the AI restrictions in licences like ACLED's (https://acleddata.com/eula). It is **CC BY curated data plus MIT code**, more open than IEP (NC-SA), COW (no commercial, ask to redistribute) and SIPRI (10% cap). The **Peace Lab** catalogues approaches, not scores.

### Where it is weak or overlapping
- A solo, unaffiliated, unfunded founder competes with institutions whose credibility comes from staff, peer review and disclosed funding (Brookings: https://www.brookings.edu/about-us/finances).
- 50 of 66 labelled channels are one-sided (per brief). That is honest, but it shows the evidence base is thin.
- Seven powers is a narrow and arguably Global-North-weighted set.
- Live indicators depend on licensed third-party data (Comtrade paused; IMF and CelesTrak terms not fully read, per repo notes).
- The editorial items (bridges, Peace Lab) overlap with NGO storytelling and IEP's Positive Peace.
- There is no methods paper, DOI or external review yet.

### Name-risk note
"Search for Common Ground" is a registered US word mark (Reg. 1908906, filed 1994, renewed), and the organization holds about 13 US filings (https://trademark.justia.com/745/30/search-for-common-74530674.html; https://trademarks.justia.com/owners/search-for-common-ground-6336528 — aggregator data, confirm in USPTO TSDR). Common Ground Committee, Inc. also holds marks (https://trademark.justia.com/owners/common-ground-committee-inc-3919008). Plain "COMMON GROUND" is registered by several unrelated owners (e.g. https://trademark.justia.com/745/49/common-74549878.html), which suggests the phrase on its own is crowded and fairly weak. The real risk is **brand confusion** rather than infringement: SFCG is the largest peacebuilding NGO and works in the same "peace" field, with a big donor base. Confusion with funders is likely even if no legal claim is made. This is not legal advice [UNVERIFIED legal conclusion]. Options:
1. Keep the name with a clear "not affiliated with Search for Common Ground or Common Ground Committee" line in the footer.
2. Use a distinct name such as "Seven Powers Common Ground Atlas", or revert to "Triad Signal Atlas".
3. Do a USPTO knockout search for class 41/42 before any funding pitch.

---

## 3. Mission statement options (≤35 words)

A. **Evidence-first (UN statisticians, researchers):** "Common Ground Atlas is a free, open evidence board on how seven powers cooperate and compete, built from primary sources, labelled for sourcing balance, refreshed daily without AI, and released under CC BY." (33 words)

B. **Cooperation-forward (journalists, general public):** "We document where the US, China, Russia, the EU, India, Japan and the UK still work together—shared science, joint projects, open channels—so coverage of rivalry is checked against the record of cooperation." (34 words)

C. **Peace-practice (funders, peacebuilders, educators):** "An open, sourced map of the channels, projects and people that keep great powers talking, paired with a Peace Lab of documented approaches, to help anyone find what has actually worked." (32 words)

A is the most defensible to data providers such as UNSD, and fits a permission request. B is the most quotable. C needs the strongest credibility, because funders will compare it with SFCG and IEP.
