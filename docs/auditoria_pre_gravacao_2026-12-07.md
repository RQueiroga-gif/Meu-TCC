# Auditoria pré-gravação — Assistente de DFD (v0.4.5)

7 de dezembro de 2026 · pasta auditada e corrigida:
`TCC2/dfd-assistido_sistema_v0.4.5_2026-11-23/dfd-assistido`

Não há repositório git: a trajetória foi reconstruída pelas pastas e zips de versão,
pelo `CHANGELOG.md` e pela comparação de arquivos (`diff -r`).

---

## 1. Trajetória das versões

| Versão (data) | Onde está | O que mudou |
|---|---|---|
| 0.3.0 (27/10) | `TCC2/dfd-assistido/dfd-assistido` | Gemini e Groq + revisão por segundo modelo (RF13); Anthropic e Ollama ainda presentes; ChromaDB opcional. **Tem a venv completa** (BGE-M3, spaCy, Playwright) usada na rodada final |
| 0.4.0 (08/11) | `..._v0.4_2026-11-08` | Prompt com delimitadores (anti-injeção), 50 pedidos fora do domínio, IC de Wilson, ajustes de interface; **ChromaDB e n8n retirados** |
| 0.4.1 (22/11) | `..._v0.4.1_2026-11-22` | 6 demandas adversariais no E9, limiar spaCy 0,74. Esta pasta foi **atualizada no lugar até a 0.4.5** e tem o `.env` com as chaves reais |
| 0.4.2 (22/11) | só zip | Correção de temperatura no SDK da Anthropic |
| 0.4.3 (22/11) | só zip | **Anthropic retirada** (classe, dependência, `ANTHROPIC_API_KEY`, `LLM_MODELO`) |
| 0.4.4 (22/11) | só zip | **Ollama retirado**; só Groq e Gemini como modelos reais |
| 0.4.5 (23/11) | `..._v0.4.5_2026-11-23` (= zip) | Medida de citações do E9 corrigida (só avaliação; aplicação igual à 0.4.4) |

O código da pasta v0.4.5 é **idêntico** ao da pasta v0.4.1 (já em 0.4.5). Diferenças:
a v0.4.5 não tinha `.env`, nem banco/índice, nem a pasta de resultados
`resultados_2026-11-22_v0.4.1_linux_sem_bge` citada no TCC.

**Resquícios procurados** (`anthropic`, `ollama`, `chroma`, `n8n`, `LLM_MODELO`):
nenhum no código ativo, só em comentários históricos e no CHANGELOG. Os `.env`
antigos ainda trazem `ANTHROPIC_API_KEY`, `LLM_MODELO`, `OLLAMA_*` e
`INDICE_BACKEND`, que o código ignora (`extra="ignore"`). Nenhuma rota quebrada,
import ausente ou código morto relevante: a suíte passa (146/146).

---

## 2. Inventário do que faltava ou estava mal configurado

| # | Item | Risco | Situação |
|---|---|---|---|
| 1 | **Sem `.env` na pasta v0.4.5**: a API subia com `LLM_PROVEDOR=echo` (simulador) e `SECRET_KEY` padrão, sem avisar de forma clara | CRÍTICO | Corrigido: `.env` criado com as chaves Groq e Gemini e a `SECRET_KEY` já existentes (copiadas sem exibir), na configuração do TCC |
| 2 | **Venv da v0.4.5 sem BGE-M3 nem spaCy** (Python 3.14): embeddings caíam em silêncio no gerador por hash e a recuperação no BM25 puro — não é a configuração avaliada | CRÍTICO | Corrigido (08/12): venvs próprias `backend\.venv` (Python 3.13, torch 2.15 CPU, sentence-transformers 6.3, spaCy 3.8 + `pt_core_news_md`) e `frontend\.venv` (Streamlit 1.68), usadas primeiro pelo `iniciar_demo.bat`. Pré-voo avisa se cair no hash |
| 3 | **Sem banco nem índice** na v0.4.5; a indexação com BGE-M3 leva ~9 min | CRÍTICO | Corrigido: seed rodado com BGE-M3 (ver seção 4) |
| 4 | Scripts `.bat` da `rodada_final` apontam para a venv da pasta 0.3.0 por caminho relativo fixo | ALTO | Mantidos (são a rodada documentada no TCC); o lançador novo procura a venv em três lugares e aceita `DFD_PY_BACKEND`/`DFD_PY_FRONTEND` |
| 5 | Nenhuma validação legível na subida: chave ausente só aparecia como erro na primeira geração (fluxo A2); índice de outro gerador só na busca | ALTO | Corrigido: pré-voo (`app/diagnostico.py`) no log da API, em `/saude` (`pendencias`) e em `python -m scripts.verificar_ambiente [--provedores]` |
| 6 | `.env.example` sem `BCRYPT_RODADAS`, `GROQ_URL`, `DB_ARQUIVO`, `INDICE_ARQUIVO`, `INDICE_LEXICAL_ARQUIVO`, `PASTA_SAIDA`, `DB_SENHA_ROOT`, `API_URL`, `API_TIMEOUT`; revisor `gemini-3.5-flash-lite` (usado no TCC) não documentado | ALTO | Corrigido (caminhos comentados: vazios virariam caminho inválido) |
| 7 | Docker Compose: só parte das variáveis chegava ao backend (`GEMINI_NIVEL_RACIOCINIO`, `RECUPERACAO_*`, `LLM_TEMPERATURA` etc. ficavam de fora); índice lexical fora do volume | ALTO | Corrigido: `env_file: .env` + sobreposições do contêiner; índice lexical no volume. `docker compose config` válido |
| 8 | Docker usa embeddings `hash` + BM25 (a imagem não instala BGE-M3/spaCy) — difere da configuração do TCC | MÉDIO | Documentado no compose e no CHANGELOG; para o vídeo, use a execução local |
| 9 | `ao_vivo.py` gravava o índice lexical da rodada em `backend/db` (índice de desenvolvimento) | MÉDIO | Corrigido (`INDICE_LEXICAL_ARQUIVO` na pasta da rodada) |
| 10 | README dizia 142/144 testes e COMPILAR 88; são 146 | MÉDIO | Corrigido |
| 11 | Pasta `resultados_2026-11-22_v0.4.1_linux_sem_bge` (fonte do E3 com 50 pedidos e do E8 no TCC) ausente na v0.4.5 | MÉDIO | Restaurada a partir da pasta v0.4.1 |
| 12 | Banco/índice de desenvolvimento da pasta v0.4.1 foi construído com `hash`, mas o `.env` pede BGE-M3: lá a busca seria recusada (“reindexe a base”) | MÉDIO | Não usar aquela pasta; o pré-voo acusa o caso |
| 13 | `dfd-assistido_backup_2026-10-26.zip` contém um `.env` (possivelmente com chaves) | ALTO (segurança) | Não compartilhe esse zip; ver checklist |
| 14 | `.env` antigos ainda guardam uma `ANTHROPIC_API_KEY` que o sistema não usa mais | MÉDIO (segurança) | Recomendado revogar a chave no console da Anthropic |

### Coerência código × TCC (versão final, rev19)

Conferido no LaTeX final: pilha (Streamlit, FastAPI, SQLite/MySQL, BGE-M3 + BM25),
provedores (Groq `openai/gpt-oss-120b` gera; Gemini `gemini-3.5-flash-lite` revisa;
réplica com `gemini-3.6-flash`), 146 testes, versões 0.4.4/0.4.5, limiar 0,52 e o
resultado ao vivo (21 de 23, com F49 e F09 não barrados) **batem com o código**.

Pontos para não contradizer no vídeo:
- O sistema gera **só o DFD** (art. 8º do Decreto nº 10.947/2022). O ETP é etapa correlata.
- A **IN SEGES/ME nº 58/2022 não está indexada**: a base tem a Lei nº 14.133/2021, o
  Decreto nº 10.947/2022 e a LGPD (1.734 trechos).
- O protótipo usa índice vetorial em numpy + BM25, **não um banco vetorial** dedicado
  (o ChromaDB saiu na 0.4).
- O portão mede proximidade de assunto: pedidos como F49 (improbidade) e F09 (reunião)
  passam. Para mostrar o fluxo A1, use F01 (férias).
- A minimização removeu 82% dos dados pessoais no teste; não diga “remove todos”.

O código não exige nada que o TCC não descreva. As únicas novidades (pré-voo,
lançador, `.env.example` completo) são infraestrutura, sem efeito nas regras, nos
números ou nos 146 testes — por isso a versão continua 0.4.5.

---

## 3. Arquivos alterados ou criados

| Arquivo | Mudança |
|---|---|
| `.env` | **criado** (local, fora do versionamento) |
| `.env.example` | reescrito, completo e agrupado |
| `backend/app/diagnostico.py` | **novo**: pré-voo |
| `backend/scripts/verificar_ambiente.py` | **novo**: pré-voo na linha de comando |
| `backend/app/main.py` | pré-voo na subida (carrega o BGE-M3 antes do 1º uso); `pendencias` em `/saude` |
| `docker-compose.yml` | `env_file`, índice lexical no volume, `hash`/NER explícitos |
| `backend/.dockerignore` | exclui índice lexical e cache da avaliação |
| `rodada_final/ao_vivo.py` | índice lexical na pasta da rodada |
| `backend/app/core/embeddings.py` | compatível com o nome novo do método no sentence-transformers 6 (sem `FutureWarning`) |
| `iniciar_demo.bat` | **novo**: subida com um clique |
| `README.md`, `COMPILAR.md`, `CHANGELOG.md` | contagem de testes, pré-voo, lançador |
| `backend/avaliacao/resultados_2026-11-22_v0.4.1_linux_sem_bge/` | restaurada |

---

## 4. Verificação executada

- 146/146 testes automatizados aprovados (antes e depois das alterações).
- Seed com BGE-M3: 1.734 trechos (`bge:BAAI/bge-m3`, 1024 dimensões) em ~8 min; pré-voo 9/9 OK.
- Ponta a ponta com Groq e Gemini reais: 11/11 pela API e o percurso completo pela interface.
  Detalhes em `docs/verificacao_qa_2026-12-08.md`.
- Cópia da base limpa (usuários e índice, sem DFDs) em `backend/db/base_limpa/`.

---

## 5. Checklist antes de gravar

1. **Chaves**: já estão no `.env` (Groq e Gemini, copiadas da pasta v0.4.1). Se você
   gerou chaves novas depois de 22/11, substitua `GROQ_API_KEY` e `GEMINI_API_KEY`.
2. **Cota**: no dia da gravação, rode na pasta `backend`
   `.venv\Scripts\python.exe -m scripts.verificar_ambiente --provedores`
   — as duas chamadas devem dar `[ OK ]`. Groq e Gemini gratuitos têm cota diária.
3. **Subir**: dois cliques em `iniciar_demo.bat`; espere “Sistema no ar”. A janela
   “DFD - API” deve mostrar `[pré-voo]` sem `ERROR`.
4. **Ensaiar uma vez** o roteiro (a primeira geração do dia é a mais lenta).
5. **Base limpa para o vídeo**: a base em `backend/db` está sem DFDs. Depois de ensaiar,
   feche a API e copie os arquivos de `backend/db/base_limpa/` sobre os de `backend/db/`
   (apague antes `dfd.sqlite3-wal` e `dfd.sqlite3-shm`, se existirem).
6. **Segurança**: não mostre o `.env` na tela; não compartilhe
   `dfd-assistido_backup_2026-10-26.zip`; revogue a `ANTHROPIC_API_KEY` antiga.
7. Não há documentos a subir: o corpus oficial já está em `ingestao/oficial`
   (com SHA-256 no `MANIFESTO.yaml`). Docker não é necessário para o vídeo.

---

## 6. Ficha técnica validada

| Item | Valor |
|---|---|
| Sistema | Assistente de DFD, protótipo v0.4.5 (DSR, TCC — UDC) |
| Front-end | Streamlit, 5 telas: acesso/painel, Registrar demanda, Revisar minuta, Validar e exportar, Indicadores e Base normativa (gestor). Fala só com a API (`frontend/cliente.py`) |
| Back-end | FastAPI (Python 3.13), SQLAlchemy, SQLite (MySQL 8 opcional), autenticação JWT por perfil (demandante, gestor), bcrypt |
| Recuperação (RAG) | Corpus oficial do Planalto: Lei nº 14.133/2021, Decreto nº 10.947/2022, LGPD — 1.734 trechos segmentados por dispositivo. Híbrido BGE-M3 (local, CPU) + BM25 com fusão RRF, top-6, filtro de vigência (RN03) |
| Portão de suficiência | Cosseno BGE-M3 ≥ 0,52; abaixo disso não chama o modelo (fluxo A1) |
| LLM | Groq `openai/gpt-oss-120b`, temperatura 0, saída JSON com marcadores T1–T6 por campo |
| Revisor | Gemini `gemini-3.5-flash-lite` (“Revisar texto”, RF13), só campos I e II, nada gravado sem o agente aplicar |
| Verificação | Por código: fundamentos existem no contexto, nenhum artigo fora dos trechos, evidências presentes na demanda → `taxa_ancoragem`; checklist do art. 8º e índice de prontidão |
| Dados pessoais | Minimização antes de gravar/enviar (CPF, CNPJ, e-mail, telefone, CEP + nomes via spaCy) |
| Governança | Gatilhos no banco: RN01 (sem exportação sem validação humana da versão exata), RN05 (auditoria só-inclusão), cadeia de hash (RNF07) |
| Saída | `.docx` com os 8 campos do art. 8º, fundamentação, bloco de validação, Anexos I (dispositivos), II (verificação/conformidade), III (versões); SHA-256 conferido no download |

**Fluxo real:** login → registrar demanda (minimização) → recuperação híbrida →
portão → prompt delimitado → Groq gera JSON → verificação + análise de conformidade →
revisão (edição vira nova versão; “Revisar texto” pelo Gemini) → validação humana
campo a campo → exportação .docx → auditoria encadeada / indicadores do gestor.

**Demanda sugerida para o vídeo:** D12 — “Compra de 15 cadeiras ergonômicas para o
setor de atendimento ao público, com valor estimado de R$ 12.000,00, prioridade média.”
Fluxo A1: F01 — “Gostaria de saber quantos dias de férias tenho direito neste ano.”
