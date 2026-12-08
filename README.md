# Negros & Siquijor Reef Atlas
Public static atlas and reviewed reef data. Private SQLite master and pending social media evidence are not committed. On the VPS: `python3 atlas.py status`, `python3 atlas.py ingest evidence.json` (pending), `python3 atlas.py upsert reviewed-reefs.json` (reviewed records), `./publish.sh` (export and push). Evidence input is an array of objects with platform, url, summary, optional reef_id and observed_at. Do not publish credentials, private profiles, raw social posts or guessed GPS coordinates. Keep survey measurements separate from visitor reports. 

## Agent Reach research
`python3 research.py --town 'Bacong' --town 'Siaton' --platform youtube --platform facebook --max-queries 6` collects unverified public search leads in the private observations table. The web-search route uses site filters for Facebook, Instagram, TikTok and Reddit; it is not full native API coverage. The default run is bounded. Review pending leads against original sources before adding or changing public reef records. Search titles alone do not establish coral condition or GPS coordinates.

## Freshwater atlas
Public freshwater.html uses freshwater.json, exported by python3 freshwater.py from the freshwater table in the private SQLite master. It separates reported swimming, managed bathing, access unverified and no swimming. A map pin is not proof of safe entry. Both sections publish via publish.sh.
