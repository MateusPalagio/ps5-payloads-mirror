# Manutenção do espelho

O escopo deste fork se limita ao ShadowMountPlus de Fenix46 e ao ViceTuner de KacperFR.
Se os autores mudarem os nomes dos arquivos, revise o padrão correspondente em `SOURCES` e os testes em `tests/test_mirror.py`. Mantenha os identificadores e os prefixos dos arquivos estáveis.

Execute `python -m unittest discover -s tests` e `python update_payloads.py` antes de publicar alterações. A atualização diária só substitui os links depois de verificar os dois arquivos. Uma falha na verificação preserva o catálogo publicado.
