"""Registry of collectors. To add one: write a module with NAME, TITLE, EVERY_DAYS,
SOURCE_URL, collect(prev) -> dict and validate(payload, prev) -> list[str], then list it here."""
from . import (celestrak_satcat, comtrade_mirror, federal_register, link_health,
               nobel_bridges, openalex_coauthor, portwatch, undesa_migrants)

# Collectors paused for licensing reasons: not run, not published, never alerted on.
# UN Comtrade's terms require written permission to redistribute its data; we asked the
# UN Statistics Division (2026-12) and stopped publishing until they answer. To resume,
# remove the entry here and add comtrade_mirror back to ALL.
PAUSED = {
    "comtrade": "Paused while we ask the UN Statistics Division for permission to republish UN Comtrade figures.",
}

ALL = [openalex_coauthor, nobel_bridges, federal_register,
       portwatch, celestrak_satcat, undesa_migrants, link_health]
