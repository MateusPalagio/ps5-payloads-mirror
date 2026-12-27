# Xanax 14.xx Payloads Mirror

The new essential Xanax payloads for FW 14.xx, automatically mirrored from their source projects.
This fork of [itsPLK/ps5-payloads-mirror](https://github.com/itsPLK/ps5-payloads-mirror) mirrors seven PlayStation 5 payloads.

## Available Payloads

<!-- PAYLOADS_START -->
| Payload | Version | Description | Last Updated | Source | Download |
| --- | --- | --- | --- | --- | --- |
| **ElKerninoStuff** | `v0.1.6` | PS5 14.00-14.42 no-TF continuation of kstuff-ng (FPKG, FSELF, integrated rest-mode handling). | `2026-12-27` | [Source](https://github.com/Fenix46/kstuff-ng-14.xx/releases) | [Download](https://github.com/MateusPalagio/ps5-payloads-mirror/releases/download/payloads-mirror/kstuff-ng-14.xx_v0.1.6.elf) |
| **ElNino-Autoloader** | `elnino-v1.0.7` | Offline ElNino WebKit autoloader for PS5 14.00-14.42 that installs a homescreen jailbreak app and hands off to the autoloader/Payload Manager. | `2026-12-27` | [Source](https://github.com/eymenhuda/elnino-autoloader/releases) | [Download](https://github.com/MateusPalagio/ps5-payloads-mirror/releases/download/payloads-mirror/ElNinoAutoloader_elnino-v1.0.7.elf) |
| **Kacpers-ViceTuner** | `v2.7.3` | Adjusts graphics and performance settings for GTA VI. | `2026-12-26` | [Source](https://github.com/KacperFR/Kacpers-ViceTuner/releases) | [Download](https://github.com/MateusPalagio/ps5-payloads-mirror/releases/download/payloads-mirror/KacpersViceTuner_v2.7.3.elf) |
| **kstuff-ng** | `v1.06` | EchoStretch's kstuff-ng build for PS5 14.00-14.42 with FPKG support, FSELF loading, and rest-mode handling. | `2026-12-26` | [Source](https://github.com/EchoStretch/kstuff-ng/releases) | [Download](https://github.com/MateusPalagio/ps5-payloads-mirror/releases/download/payloads-mirror/kstuff-ng_v1.06.elf) |
| **ShadowMountPlus** | `1.7beta11-14.23.2` | Automatically mounts games from internal and external storage. | `2026-12-25` | [Source](https://github.com/Fenix46/ShadowMountPlus-14.23/releases) | [Download](https://github.com/MateusPalagio/ps5-payloads-mirror/releases/download/payloads-mirror/ShadowMountPlus_1.7beta11-14.23.2.elf) |
| **nexHEN** | `v1.50` | Homebrew enabler for PS4 and PS5 with a native toolbox, plugins, cheats, game patches and a package installer. | `2026-12-25` | [Source](https://github.com/ItsJokerZz/nexHEN/releases) | [Download](https://github.com/MateusPalagio/ps5-payloads-mirror/releases/download/payloads-mirror/nexHEN_v1.50.elf) |
| **ps5-discord-ng** | `1.0.7` | Discord Game Base voice chat without PSN, native Voice Overlay, and Go Live streaming (up to 4K60) with DAVE E2EE. | `2026-12-25` | [Source](https://github.com/geodox/ps5-discord-ng/releases) | [Download](https://github.com/MateusPalagio/ps5-payloads-mirror/releases/download/payloads-mirror/ps5-discord-ng_1.0.7.elf) |
<!-- PAYLOADS_END -->

## Support & Suggestions

For catalog corrections, see [CONTRIBUTING.md](CONTRIBUTING.md). For issues with a payload, use its source project.

The ShadowMountPlus fork by Fenix46 builds on Drakmor's work and VoidWhisper's ShadowMount
([credits](https://github.com/Fenix46/ShadowMountPlus-14.23#credits), [license](https://github.com/Fenix46/ShadowMountPlus-14.23/blob/main/LICENSE), [third-party notices](https://github.com/Fenix46/ShadowMountPlus-14.23/blob/main/licenses/SMB-NOTICES.txt)).
KacperFR maintains Kacpers-ViceTuner, based on HSgod's ViceTuner
([credits](https://github.com/KacperFR/Kacpers-ViceTuner#credits), [license](https://github.com/KacperFR/Kacpers-ViceTuner/blob/main/LICENSE)).
ElKerninoStuff (`kstuff-ng-14.xx`) by Fenix46 is a community continuation and rebrand of kstuff-ng,
built on sleirsgoevy's original kstuff
([credits](https://github.com/Fenix46/kstuff-ng-14.xx#credits), [license](https://github.com/Fenix46/kstuff-ng-14.xx/blob/main/LICENSE)).
kstuff-ng by EchoStretch is built on sleirsgoevy's original kstuff, with contributions from
AsakuraFuuko, drakmor and others, under the GPL-3.0 license
([credits](https://github.com/EchoStretch/kstuff-ng#credits), [license](https://github.com/EchoStretch/kstuff-ng/blob/main/LICENSE)).
nexHEN is maintained by ItsJokerZz
([credits](https://github.com/ItsJokerZz/nexHEN#credits), [license](https://github.com/ItsJokerZz/nexHEN/blob/main/LICENSE)).
ps5-discord-ng is maintained by geodox under the MIT license
([source](https://github.com/geodox/ps5-discord-ng), [license](https://github.com/geodox/ps5-discord-ng/blob/main/LICENSE)).
ElNino Autoloader is maintained by eymenhuda, built on BreadJS, Ascend and GK1899's ElNino
and itsPLK's ps5-webkit-autoloader under the GPL-3.0 license
([credits](https://github.com/eymenhuda/elnino-autoloader#credits), [license](https://github.com/eymenhuda/elnino-autoloader/blob/main/LICENSE)).

## Catalog schema & icons

[`payloads.json`](https://raw.githubusercontent.com/MateusPalagio/ps5-payloads-mirror/main/payloads.json) provides the legacy array for older clients.
[`payloads_v2.json`](https://raw.githubusercontent.com/MateusPalagio/ps5-payloads-mirror/main/payloads_v2.json) contains the repository name, the relative `icons_url` and a stable `id` for each payload.
Each `icon_key` refers to a base64 PNG, JPEG or SVG data URI in [`icons.json`](icons.json).
Content hashes allow identical images to share a single entry. Release updates preserve these references.
