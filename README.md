# PS5 Payloads Mirror

This fork of [itsPLK/ps5-payloads-mirror](https://github.com/itsPLK/ps5-payloads-mirror) automatically mirrors two PlayStation 5 payloads.

## Available Payloads

<!-- PAYLOADS_START -->
| Payload | Version | Description | Last Updated | Source | Download |
| --- | --- | --- | --- | --- | --- |
| **ShadowMountPlus** | `1.7beta11-14.23.2` | Automatically mounts games from internal and external storage. | `2026-12-25` | [Source](https://github.com/Fenix46/ShadowMountPlus-14.23/releases) | [Download](https://github.com/MateusPalagio/ps5-payloads-mirror/releases/download/payloads-mirror/ShadowMountPlus_1.7beta11-14.23.2.elf) |
| **Kacpers-ViceTuner** | `v2.5.4` | Adjusts graphics and performance settings for GTA VI. | `2026-12-24` | [Source](https://github.com/KacperFR/Kacpers-ViceTuner/releases) | [Download](https://github.com/MateusPalagio/ps5-payloads-mirror/releases/download/payloads-mirror/KacpersViceTuner_v2.5.4.elf) |
<!-- PAYLOADS_END -->

### Project directory

[Register or update a project](https://github.com/MateusPalagio/ps5-payloads-mirror/actions/workflows/update_mirror.yml) · [Instructions](CONTRIBUTING.md#project-directory)

Entries here are public documentation only. They do not appear in either download catalog.

<!-- PROJECTS_START -->
| Project | Version | Description | Credits |
| --- | --- | --- | --- |
<!-- PROJECTS_END -->

## Support & Suggestions

For catalog corrections, see [CONTRIBUTING.md](CONTRIBUTING.md). For issues with a payload, use its source project.

The ShadowMountPlus fork by Fenix46 builds on Drakmor's work and VoidWhisper's ShadowMount
([credits](https://github.com/Fenix46/ShadowMountPlus-14.23#credits), [license](https://github.com/Fenix46/ShadowMountPlus-14.23/blob/main/LICENSE), [third-party notices](https://github.com/Fenix46/ShadowMountPlus-14.23/blob/main/licenses/SMB-NOTICES.txt)).
KacperFR maintains Kacpers-ViceTuner, based on HSgod's ViceTuner
([credits](https://github.com/KacperFR/Kacpers-ViceTuner#credits), [license](https://github.com/KacperFR/Kacpers-ViceTuner/blob/main/LICENSE)).

## Catalog schema & icons

[`payloads.json`](https://raw.githubusercontent.com/MateusPalagio/ps5-payloads-mirror/main/payloads.json) provides the legacy array for older clients.
[`payloads_v2.json`](https://raw.githubusercontent.com/MateusPalagio/ps5-payloads-mirror/main/payloads_v2.json) contains the repository name, the relative `icons_url` and a stable `id` for each payload.
Each `icon_key` refers to a base64 PNG, JPEG or SVG data URI in [`icons.json`](icons.json).
Content hashes allow identical images to share a single entry. Release updates preserve these references.
