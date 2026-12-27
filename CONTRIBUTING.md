# Payload requests

This fork of [itsPLK's mirror](https://github.com/itsPLK/ps5-payloads-mirror) tracks Fenix46's ShadowMountPlus and kstuff-ng-14.xx (ElKerninoStuff), EchoStretch's kstuff-ng (14xx build), KacperFR's ViceTuner, ItsJokerZz's nexHEN, geodox's ps5-discord-ng and eymenhuda's elnino-autoloader.

## Rules

1. Keep the existing IDs, file name prefixes and source repositories stable.
2. Keep both catalogs consistent. The v2 catalog carries IDs and the legacy array omits them.
3. Preserve author credits, licenses and third-party notices. Keep image data in `icons.json`.
4. Edit the table format in `update_payloads.py`. The daily update replaces the rows between the README markers.

## What to include in a request

- The affected project, release link and version.
- The incorrect field and the proposed correction.
- For an icon or attribution change, a link to the original source.

Run `python -m unittest discover -s tests` from the repository root to check the catalogs and the README.
Use `python add_payload.py --help` for local recovery if one catalog is missing a single entry.
The recovery tool uses the other catalog and does not download or publish files.
