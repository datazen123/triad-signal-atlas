# Backlog: Common Ground Atlas

Future versions, roughly in order. Nothing here is built yet. Data sources listed below are **unverified candidates**: check each one's own site, licence and method before any of it enters `data/curated/`, and follow the usual rule (every entry has a primary source URL; nothing is invented).

## Sourcing balance TODO (from the 2026-12-16 review)

50 of 66 bilateral channels cite only one government. For each, add the other side's official readout, but only a URL that was fetched and states the fact. Access from the review session on 2026-12-16: whitehouse.gov and kremlin.ru (site search) worked; state.gov, defense.gov, pacom.mil, mfa.gr, imf.org returned 403; mid.ru, roscosmos.ru and celestrak.org dropped connections; mac.gov.tw returned 403. Try these from GitHub Actions or a browser.

Other open items from the same review:
- `usru_ukraine`: White House pages dated Oct and Nov 2026 refer to a localized Russia–Ukraine ceasefire, and a White House statement of 19 Nov 2026 records a US–Russia–China leaders' meeting in Shenzhen (Kremlin: "Meeting with President of China and President of the United States", 19 Nov 2026). Neither was reviewed for the channel entries; review before changing status.
- `uscn_cn`: no PRC-side page on the fentanyl commitments was found (MOFCOM or MPS).
- `uscn_mmca`: the INDOPACOM release returned 403.
- Bridge stories marked `check` (13) or `unconfirmed` (1): promote only with a primary or scholarly source. GlobalSecurity.org mirrors remain on `cn-tw-1999-chichi-quake-offer`, `cn-tw-2009-wha-observer` and `cn-tw-2015-ma-xi-meeting` (labelled as non-primary mirrors).
- UN Comtrade: ask UNSD for written permission to publish the annual totals (see `pipeline/API_NOTES.md`).

| Channel | Pair | Label now | Missing side |
|---|---|---|---|
| `uscn_mmca` | US–CN | One side only: CN | US |
| `uscn_cn` | US–CN | One side only: US | CN |
| `usru_bmlna` | US–RU | One side only: US | RU |
| `usru_incsea` | US–RU | One side only: US | RU |
| `usru_iss` | US–RU | One side only: US | RU |
| `usru_embassy` | US–RU | One side only: US | RU |
| `usru_uranium` | US–RU | One side only: US | RU |
| `cnru_airpatrol` | CN–RU | One side only: CN | RU |
| `cnru_naval` | CN–RU | One side only: CN | RU |
| `cnru_bmln` | CN–RU | One side only: RU | CN |
| `cnru_pos` | CN–RU | One side only: RU | CN |
| `cnru_nuclear` | CN–RU | One side only: CN | RU |
| `cnru_ilrs` | CN–RU | One side only: CN | RU |
| `cnru_currency` | CN–RU | One side only: RU | CN |
| `usuk_mda` | US–UK | One side only: UK | US |
| `usuk_tpd` | US–UK | One side only: US | UK |
| `useu_ttc` | US–EU | One side only: EU | US |
| `useu_dpf` | US–EU | One side only: EU | US |
| `usin_defense` | US–IN | One side only: IN | US |
| `usin_trade` | US–IN | One side only: US | IN |
| `usjp_trade` | US–JP | One side only: US | JP |
| `usjp_minerals` | US–JP | One side only: US | JP |
| `ukeu_tca` | UK–EU | One side only: UK | EU |
| `ukru_diplomatic` | UK–RU | One side only: UK | RU |
| `ukru_incsea` | UK–RU | One side only: UK | RU |
| `ukru_sanctions` | UK–RU | One side only: UK | RU |
| `ukin_tsi` | UK–IN | One side only: UK | IN |
| `ukcn_efd` | UK–CN | One side only: UK | CN |
| `ukjp_raa` | UK–JP | One side only: UK | JP |
| `ukjp_gcap` | UK–JP | One side only: UK | JP |
| `euru_relations` | EU–RU | One side only: EU | RU |
| `euru_visa` | EU–RU | One side only: EU | RU |
| `euru_sanctions` | EU–RU | One side only: EU | RU |
| `euin_fta` | EU–IN | One side only: EU | IN |
| `euin_ttc` | EU–IN | One side only: EU | IN |
| `eucn_summit` | EU–CN | One side only: EU | CN |
| `eucn_hsd` | EU–CN | One side only: CN | EU |
| `eujp_sdp` | EU–JP | One side only: EU | JP |
| `ruin_summit` | RU–IN | One side only: RU | IN |
| `ruin_relos` | RU–IN | One side only: RU | IN |
| `rujp_peace` | RU–JP | One side only: JP | RU |
| `rujp_fisheries` | RU–JP | One side only: JP | RU |
| `incn_sr` | IN–CN | One side only: CN | IN |
| `incn_wmcc` | IN–CN | One side only: CN | IN |
| `injp_summit` | IN–JP | One side only: IN | JP |
| `injp_defence` | IN–JP | One side only: IN | JP |
| `cnjp_mamc` | CN–JP | One side only: JP | CN |
| `cnjp_maritime` | CN–JP | One side only: JP | CN |
| `cnjp_leaders` | CN–JP | One side only: CN | JP |
| `cnjp_seafood` | CN–JP | One side only: CN | JP |

## Primary-source acquisition (started 2026-11-19)

The shared registry now lives in `datazen123/gather-primary-sources` (branch `claude/primary-sources-acquisition-deryx9`): 38 ranked sources, 12 insider books, a co-browse recorder and Claude Code prompts. All entries stay **unverified** until its `fetch/verify.py` reaches them, and nothing enters `data/curated/` without the usual source URL.

Planned for this atlas, highest impact first (prompt: `prompts/03-atlas-ingest.md` there):
1. `unga_votes` collector: UN General Assembly recorded votes, giving pairwise agreement per year and the set of resolutions all seven powers backed. This is the most direct "common ground" signal.
2. Shared treaty participation (UN Treaty Collection).
3. Legislature behaviour: Voteview (US), UK Commons/Lords votes, European Parliament open data, Japan's Diet (Kokkai) speeches; India and Russia by co-browse or key.
4. Readout triangulation: the same meeting as told by each side's foreign ministry.
5. Insider lens for closed decision-making (CN, RU): claims from former insiders, logged with page numbers, and corroborated only when a second lens with different biases agrees.

## v3: All peoples, not just states

### Why
The atlas began with three states and now covers seven powers. But most of the world's relationships are not between states. Many people have no state that speaks for them, or live across several. A peace tool that only shows flags repeats the very map that leaves them out. This version gives every people space to be seen, to connect, and to build relationships with everyone else, including with the powers already in the atlas.

### Who it should include
- **Stateless nations**: peoples with a shared identity and homeland but no state of their own.
- **Indigenous peoples**: including those inside the seven powers already in the atlas.
- **Diasporas**: communities living outside a homeland, often bridging two or more places.
- **Refugees and displaced people**: people forced from home, across a border or within their own country.
- **Unrecognised or partially recognised territories**: places with their own institutions whose status is disputed.
- **Minorities within states**: linguistic, religious and ethnic minorities.
- **Stateless individuals**: people no state recognises as nationals.

### UX principles (how to add them without overwhelming)
- **People-first, not flag-first.**
  - The entry point is "who are you looking for?" or "who would you like to meet?", not a map of borders.
  - Peoples appear as constellations of communities, languages and places, not as shaded territory.
- **Self-identification first.**
  - Each people is named the way it names itself, with its endonym first and exonyms second.
  - Sources from the community itself (its own councils, organisations and media) sit alongside outside sources, and are labelled as such.
  - Allow more than one identity per person or community; diasporas and mixed heritage are normal.
- **The tool makes no recognition claim.**
  - Showing a people, territory or government is never a statement about sovereignty or legal status.
  - Disputed status is shown as "recognised by X, not by Y", with sources, never as a verdict.
  - A short standing note says this on every relevant card.
- **Layers you can toggle.**
  - Off by default at first, then a gentle "there is more here" prompt.
  - Separate toggles: states and powers · peoples and nations · diasporas · displaced people · territories.
  - Each layer has a count and a one-line explanation before it is switched on.
- **Progressive disclosure.**
  - Start with a few relationships the viewer already cares about, then widen.
  - Use the dome scheduler (as in Peace Lab v2) so small peoples are not buried under large ones over time.
- **Dignity and safety.**
  - No precise locations for vulnerable communities. Aggregate to region level.
  - No individual names of refugees or minors. Bridge people only with their documented public role and consent where possible.
  - A takedown and correction route for communities who object to how they are shown.
- **Connection, dialogue, relationship-building.**
  - Bridges across divides: documented moments of help, rescue, shared culture and dialogue between a people and others.
  - Dialogue prompts written with, not about, the people concerned.
  - Peace Lab approaches that apply (for example contact, joint problem-solving, shared language learning) linked from each people's card.
- **Language.**
  - Names in their own script, with romanisation.
  - Neutral, descriptive wording; no terms one side uses as slurs.

### Data-source candidates (all unverified)
Check existence, current URL, licence, update cadence and method before use. Prefer the community's own organisations and intergovernmental or academic sources.

| Candidate | Might give | Status |
|---|---|---|
| UNHCR refugee statistics (Refugee Data Finder) | refugees, asylum seekers, stateless people by origin and host | unverified |
| Internal Displacement Monitoring Centre (IDMC) | internally displaced people by country and cause | unverified |
| IOM Displacement Tracking Matrix | displacement at sub-national level | unverified |
| UN DESA International Migrant Stock (already used by the `migrants` collector) | diasporas between countries | in use for the seven powers; extend |
| UN Permanent Forum on Indigenous Issues, UNDRIP | Indigenous peoples' framework and reports | unverified |
| IWGIA, "The Indigenous World" yearbook | country-by-country Indigenous situation | unverified |
| Minority Rights Group, World Directory of Minorities and Indigenous Peoples | minorities and Indigenous peoples by country | unverified |
| Unrepresented Nations and Peoples Organization (UNPO) | self-described members: stateless nations, territories | unverified; membership is self-selected |
| ETH Zurich, Ethnic Power Relations (EPR) dataset | politically relevant ethnic groups and their access to power | unverified |
| Glottolog | languages and their relationships | unverified |
| Native Land Digital | Indigenous territories, languages and treaties as described by communities | unverified; contested boundaries by design |
| ILO Convention 169 ratifications | which states recognise Indigenous rights under this treaty | unverified |

### Open questions
- Who reviews entries for a people? A community advisory group, and how is it chosen?
- How do we show a people that spans several powers without implying it belongs to any of them?
- What is the smallest version worth shipping? Perhaps: displaced people and diasporas for the seven powers already in the atlas, from UN data, with a people-first card.
