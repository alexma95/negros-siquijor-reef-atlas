# Negros & Siquijor Reef Atlas
Public static atlas and reviewed reef data. Private SQLite master and pending social media evidence are not committed. On the VPS: `python3 atlas.py status`, `python3 atlas.py ingest evidence.json` (pending), `python3 atlas.py upsert reviewed-reefs.json` (reviewed records), `./publish.sh` (export and push). Evidence input is an array of objects with platform, url, summary, optional reef_id and observed_at. Do not publish credentials, private profiles, raw social posts or guessed GPS coordinates. Keep survey measurements separate from visitor reports. 

## Agent Reach research
`python3 research.py --town 'Bacong' --town 'Siaton' --platform youtube --platform facebook --max-queries 6` collects unverified public search leads in the private observations table. The web-search route uses site filters for Facebook, Instagram, TikTok and Reddit; it is not full native API coverage. The default run is bounded. Review pending leads against original sources before adding or changing public reef records. Search titles alone do not establish coral condition or GPS coordinates.

## Freshwater atlas
Public freshwater.html uses freshwater.json, exported by python3 freshwater.py from the freshwater table in the private SQLite master. It separates reported swimming, managed bathing, access unverified and no swimming. A map pin is not proof of safe entry. Both sections publish via publish.sh.

## Mountains and trip planning
Mountains are stored in the private SQLite mountains table. Travel estimates and editorial scenic/landmark ratings are stored separately in travel. `python3 landscape_export.py` exports both. `travel.py` recalculates estimates using OSRM and public municipality reference points; it does not use live traffic. The public origin is Bacong town centre, not a private address. Site pins, municipality references, ferry ports and routes to nearby roads are labelled separately. Do not route to summits or assume road access to reefs. Preserve reviewed ratings and approach notes when recalculating.

## Visual browsing and map accuracy
The gallery is the default view, with independent media, accuracy, road-distance and scenery filters. Map groups are clearly labelled municipality references, not fabricated site coordinates; published site references and historical points use separate marker styles. Source-preview photos link directly to the original publisher (not rehosted or represented as openly licensed); licensed photos retain their attribution, and video previews link to their original videos. Missing images are explicitly marked, not substituted with unrelated stock imagery. `visual-refresh.js` contains the shared UI helper source mirrored in the three page modules.
