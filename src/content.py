"""Content constants for Lot Estimator (traffic build #11)."""
import json, os
DATA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "materials.json")))
CHECKED = DATA["checked"]
CHECKED_TXT = "November 22, 2026"
OPERATOR = "Diamond Ray Inc"
EMAIL = "support@liteflow.app"
MATERIALS = DATA["materials"]
VERIFY = DATA["verify"]
DISCLAIMER = ("Every result is an estimate for planning. Real quantities depend on your ground, compaction, moisture, the product and the supplier. "
              "Confirm quantities with your supplier or contractor before you buy. This is general information, not engineering, construction or professional advice.")
TRADEMARKS = ("Company and product names are trademarks of their owners and are used only to identify them. We're not affiliated with, "
              "endorsed by or sponsored by any supplier or manufacturer named on this site.")
MAPNOTE = ("Map data &copy; OpenStreetMap contributors. Map tiles and address search are provided by OpenStreetMap's servers under their usage policies.")
