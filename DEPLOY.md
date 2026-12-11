# 🚀 Checklist de Deploy — Streamlit Cloud

Sequência validada nos projetos do portfólio. Seguir na ordem evita os
erros que já custaram tempo (o `environment.yml`, a pasta `.streamlit`, etc.).

---

## 0. Ambiente do projeto (uma vez, ao criar o projeto)

Cada projeto tem o seu próprio `.venv`. O `criar_projeto.ps1` já faz tudo isto;
os comandos abaixo servem para conferir ou refazer à mão.

- [ ] **`.venv` na raiz do projeto**, criado com o Python do Anaconda:
      ```powershell
      & "$HOME\anaconda3\python.exe" -m venv .venv
      .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
      .\.venv\Scripts\python.exe -m pip install -e . --no-deps
      ```
- [ ] **VS Code**: `Python: Select Interpreter` → `.venv` e, em cada notebook,
      `Select Kernel → Python Environments → .venv`.
- [ ] **Confirmar o `src` deste projeto** numa célula:
      ```python
      import src.config

      print(src.config.ROOT)
      # deve apontar para ...\<ESTE_PROJETO>
      ```

> Com um `.venv` por projeto, o problema antigo do `src` "sequestrado" por
> outro projeto não acontece mais: o `pip install -e .` só afeta o ambiente
> deste projeto. O `--force-reinstall` deixou de ser necessário.

---

## 1. Antes do commit

- [ ] **`scikit-learn` fixado** no `requirements.txt` na versão de treino
      → `python -c "import sklearn; print(sklearn.__version__)"`
- [ ] **`requirements.txt` só com o que o app usa.** O Cloud instala apenas
      este arquivo; bibliotecas dos notebooks ficam no `requirements-dev.txt`.
- [ ] **`environment.yml` NÃO rastreado** (o Cloud o prioriza sobre o requirements.txt)
      → `git rm --cached environment.yml 2>$null`
      → confirmar que está no `.gitignore`
- [ ] **Pasta `.streamlit`** com ponto na frente (não `streamlit`)
      → contém `config.toml` com o tema
- [ ] **Artefatos versionados** (o app precisa deles):
      `models/*.joblib`, `models/*.pkl`, `models/*.json`,
      `data/processed/*.parquet` usados pelo app
- [ ] **Dados brutos NÃO versionados** (`data/raw/` fica só com `.gitkeep`)
- [ ] **Nenhum arquivo > 100 MB** (limite do GitHub)
      → `Get-ChildItem models, data\processed -Recurse -File | Select Name, @{N="MB";E={[math]::Round($_.Length/1MB,2)}} | Sort MB -Descending`
- [ ] **Raiz do repositório no caminho de importação** (o Cloud não roda
      `pip install -e .`): o `app/main.py` faz `sys.path.insert(0, str(RAIZ))`
      antes do `st.navigation`, para o app e o pipeline salvo (que referencia
      funções do `src`) acharem o pacote `src`
- [ ] **Paths deploy-safe**: `Path(__file__).resolve().parent.parent`,
      nunca caminhos absolutos nem `os.getcwd()`
- [ ] **Testar o app localmente** com o `.venv` ativo: `streamlit run app/main.py`
      (ou F5 → "Streamlit: app/main.py" no VS Code)

## 2. Commit e push

```powershell
git add -A
git status                    # ← CONFERIR: sem .venv, sem environment.yml, sem dados brutos
git commit -m "feat: <descrição>"
git push -u origin main
```

## 3. Streamlit Cloud

- [ ] [share.streamlit.io](https://share.streamlit.io) → **Create app** → from GitHub
- [ ] **Repository:** `jhastoledo/<projeto>`
- [ ] **Branch:** `main`
- [ ] **Main file path:** `app/main.py`  ← o ponto de entrada
- [ ] **Deploy** e acompanhar os logs

## 4. Erros comuns (e a causa real)

| Erro nos logs | Causa | Correção |
|---|---|---|
| `ModuleNotFoundError: plotly` (ou outra lib) | `environment.yml` sequestrou o build, ou a lib está só no `requirements-dev.txt` | `git rm --cached environment.yml`; mover a lib para o `requirements.txt` |
| `ModuleNotFoundError: utils` / `style` | path dos imports | `sys.path.append(str(Path(__file__).resolve().parent.parent))` |
| `ModuleNotFoundError: src` | o Cloud não instala o pacote `src` (não roda `pip install -e .`) | pôr a raiz do repositório no `sys.path` no `app/main.py`, antes do `st.navigation` (ver o `main.py` deste projeto) |
| Erro ao despicklar o modelo | versão do sklearn diferente do treino | fixar a versão no `requirements.txt` |
| Tema dark não aplica | pasta `streamlit/` sem o ponto | renomear para `.streamlit/` |
| `FileNotFoundError` no artefato | path absoluto ou artefato não versionado | path relativo + conferir `.gitignore` |

## 5. Pós-deploy

- [ ] Testar o app no ar (todas as páginas, upload se houver)
- [ ] Copiar a URL pública
- [ ] Atualizar o `README.md` com o link + badge de demo
      → `git commit -m "docs: adiciona link do app publicado"`
