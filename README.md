# PS5 Payloads Mirror

Fork de [itsPLK/ps5-payloads-mirror](https://github.com/itsPLK/ps5-payloads-mirror) dedicado ao ShadowMountPlus de Fenix46 e ao ViceTuner de KacperFR.

[Catálogo v2](https://raw.githubusercontent.com/MateusPalagio/ps5-payloads-mirror/main/payloads_v2.json) · [Catálogo legado](https://raw.githubusercontent.com/MateusPalagio/ps5-payloads-mirror/main/payloads.json) · [Atualizações](https://github.com/MateusPalagio/ps5-payloads-mirror/actions/workflows/update_mirror.yml)

<!-- PAYLOADS_START -->
| Projeto | Versão | Publicação (UTC) | Arquivo |
| --- | --- | --- | --- |
| [ShadowMountPlus](https://github.com/Fenix46/ShadowMountPlus-14.23/releases) | 1.7beta11-14.23.2 | 2026-12-25 | [Baixar ELF](https://github.com/MateusPalagio/ps5-payloads-mirror/releases/download/payloads-mirror/ShadowMountPlus_1.7beta11-14.23.2.elf) |
| [Kacpers-ViceTuner](https://github.com/KacperFR/Kacpers-ViceTuner/releases) | v2.5.4 | 2026-12-24 | [Baixar ELF](https://github.com/MateusPalagio/ps5-payloads-mirror/releases/download/payloads-mirror/KacpersViceTuner_v2.5.4.elf) |
<!-- PAYLOADS_END -->

O GitHub Actions consulta as releases diariamente às 00h UTC. O espelho aceita apenas os dois arquivos ELF previstos e confere o SHA-256 de cada arquivo antes e depois da publicação. O catálogo v2 mantém os identificadores estáveis e referencia os ícones de [icons.json](icons.json).

## Verificação local

Com Python 3.10 ou superior, execute na raiz do repositório

```sh
python -m unittest discover -s tests
python update_payloads.py
```

O segundo comando baixa e verifica os arquivos em `payloads/` sem executá-los ou alterar o repositório remoto.
