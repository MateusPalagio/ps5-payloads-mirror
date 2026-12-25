# Payload requests

This fork of [itsPLK's mirror](https://github.com/itsPLK/ps5-payloads-mirror) tracks only Fenix46's ShadowMountPlus and KacperFR's ViceTuner.

## Project directory

1. Open [Automated Payloads Mirror](https://github.com/MateusPalagio/ps5-payloads-mirror/actions/workflows/update_mirror.yml) with write access and select **Run workflow**.
2. Keep the branch on **main** and choose **Cadastrar no README**.
3. Enter a name, version, short description and author credits. Use plain text without links. All four fields are public.
4. Select **Run workflow** and check the [project directory](README.md#project-directory) once the run succeeds.

Reuse the same name to edit a row. Capitalization does not matter. The form only changes the README.
The separate **Atualizar espelho** option runs the existing mirror update and ignores the form fields.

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
