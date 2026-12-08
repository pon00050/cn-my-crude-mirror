# Data

- `headline.csv`: every headline number and how it is computed.
- `comtrade_queries.csv`: every UN Comtrade query used, with its exact address and the SHA-256 fingerprint of the
  response as retrieved on 27 August 2026.
- `jodi_source.csv`: the JODI-Oil file used, with its address and fingerprint.

The source responses themselves are not redistributed here; permission was requested on 8 December 2026. Download
them and recompute every headline number with `python3 code/verify_public.py --fetch` from the repository root.

Source credit: UN Comtrade Database, United Nations Statistics Division; JODI-Oil World Database.
