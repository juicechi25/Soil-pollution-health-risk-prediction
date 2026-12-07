"""Refresh the everyday portal's NSW EPA notified-site snapshot."""

import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

SOURCE = (
    "https://mapprod2.environment.nsw.gov.au/arcgis/rest/services/"
    "EPA/Contaminated_land_notified_sites/FeatureServer/0"
)
FIELDS = ("Suburb", "SiteName", "SiteStreet", "ManagementClass")


def query(**params):
    with urlopen(f"{SOURCE}/query?{urlencode(params)}", timeout=30) as response:
        result = json.load(response)
    if "error" in result:
        raise RuntimeError(result["error"])
    return result


def main():
    where = "Suburb IS NOT NULL"
    expected = query(where=where, returnCountOnly="true", f="json")["count"]
    rows = []
    limit = 500
    for offset in range(0, expected, limit):
        page = query(
            where=where, outFields=",".join(FIELDS), returnGeometry="false",
            orderByFields="OBJECTID ASC", resultOffset=offset, resultRecordCount=limit,
            f="json",
        )
        rows.extend(feature["attributes"] for feature in page["features"])
    if not rows or len(rows) != expected:
        raise RuntimeError(f"Expected {expected} EPA records, received {len(rows)}.")

    snapshot = {
        "source": SOURCE,
        "retrieved_at": datetime.now(timezone.utc).date().isoformat(),
        "sites": sorted(
            ({key: (row[key] or "").strip() for key in FIELDS} for row in rows),
            key=lambda row: (row["Suburb"].casefold(), row["SiteName"].casefold()),
        ),
    }
    path = Path(__file__).resolve().parent / "data/nsw_notified_sites.json"
    path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(rows)} records to {path}")


if __name__ == "__main__":
    main()
