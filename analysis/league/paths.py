"""Where the scripts read from. Set RIO_EXPORT to your league export folder if it isn't in the default spot.
Default layout: MyRioProjects/assb_export (CSV export) next to MyRioProjects/assb-site (this repo)."""
import os
_here = os.path.dirname(os.path.abspath(__file__))
EXPORT = os.environ.get("RIO_EXPORT", os.path.join(_here, "..", "..", "..", "assb_export")) + os.sep
SITE = os.path.join(_here, "..", "..") + os.sep   # repo root
for _d in ("out", "scout"): os.makedirs(os.path.join(_here, _d), exist_ok=True)   # build output folders (git-ignored)
