# ArquiTime

Software profissional de controle de tempo para arquitetura, engenharia e
design de interiores. Registra automaticamente o tempo de trabalho por
projeto, programa e etapa, e gera dashboards de produtividade, custo e
precificação.

> **Status:** todas as 10 etapas do roadmap concluídas. Veja
> `docs/ARCHITECTURE.md` para os detalhes de cada uma e `docs/BUILD.md` para
> gerar o `.exe`.

## Requisitos

- Python 3.13 (Windows como alvo principal; a maior parte roda em qualquer SO)

## Instalação (rodando do código-fonte)

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt -r requirements-dev.txt
```

## Executar

```bash
python main.py             # abre a interface gráfica (padrão)
python main.py --monitor   # modo headless: monitora até Ctrl+C (sem UI)
python main.py --headless  # só executa o bootstrap e encerra
python main.py --debug     # logs em nível DEBUG
```

A interface abre com janela + ícone na bandeja. O monitoramento só inicia após
autorizar o consentimento (LGPD) — a janela pede na primeira vez. Fechar a
janela apenas a recolhe para a bandeja; para sair, use o menu da bandeja.
Só uma instância roda por vez (uma segunda tentativa é recusada com aviso).
Fora do Windows, o motor de monitoramento usa providers simulados.

## Gerar o executável (.exe)

**Sem precisar de Windows:** suba o projeto para um repositório no GitHub e
rode o workflow em `.github/workflows/build-windows.yml` (aba Actions →
Run workflow). Uma máquina Windows gratuita do GitHub gera o `.exe` para
você baixar como artefato.

**Com Windows à disposição:**
```powershell
.\packaging\build.ps1
```

Veja `docs/BUILD.md` para o passo a passo completo, o instalador opcional
(Inno Setup) e os problemas mais comuns de empacotamento.

## Onde ficam os dados

Por padrão, em `%APPDATA%\ArquiTime` (Windows). É possível sobrescrever com a
variável de ambiente `ARQUITIME_HOME` (útil em desenvolvimento):

```
%APPDATA%\ArquiTime\
├── config\settings.json   # configuração do usuário
├── data\arquitime.db      # banco SQLite (Etapa 2)
├── logs\arquitime.log     # logs rotativos
├── backups\               # backups automáticos
└── credentials\           # tokens OAuth do Google (Etapa 5)
```

## Testes

```bash
pytest
```

`tests/test_config.py` é pulado automaticamente se o `pydantic` não estiver
instalado.

## Documentação

Veja `docs/ARCHITECTURE.md` para a arquitetura e as decisões técnicas.
