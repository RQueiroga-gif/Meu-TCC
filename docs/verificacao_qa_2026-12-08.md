# Verificação técnica (QA) pré-gravação — Assistente de DFD v0.4.5

8 de dezembro de 2026 · pasta `TCC2/dfd-assistido_sistema_v0.4.5_2026-11-23/dfd-assistido`
· Python 3.13 · Windows 11

> Desde 08/12 a pasta tem venvs próprias (`backend/.venv` e `frontend/.venv`), conferidas com
> pré-voo 0 erros, 146/146 testes e vetores idênticos ao índice (cosseno 1,0). Os testes abaixo
> foram feitos antes com a venv da pasta 0.3.0, com as mesmas bibliotecas.

Legenda: **[EXECUTADO]** = rodado de verdade nesta verificação;
**[ESTÁTICO]** = conferido só no código ou na configuração.
Os testes ponta a ponta usaram uma **cópia** do banco e do índice (porta 8011/8511);
a base do vídeo (`backend/db`) continua com 0 DFDs.

---

## 1. Status por camada

| Camada | Item | Status |
|---|---|---|
| **RAG** | Corpus oficial indexado (Lei 14.133, Decreto 10.947, LGPD) | OK [EXECUTADO] |
| | IN SEGES/ME nº 58/2022 e modelos de DFD/ETP no corpus | ATENÇÃO (não existem, por desenho; ver 3.1) |
| | Chunking por dispositivo e metadados | OK [ESTÁTICO + EXECUTADO] |
| | Relevância da recuperação | OK [EXECUTADO], com ressalva do portão (3.2) |
| | Contexto injetado no prompt e grounding | OK [ESTÁTICO + EXECUTADO] |
| **Embeddings & vetores** | BGE-M3 local, 1024 dimensões, sem chave | OK [EXECUTADO] |
| | Índice persistido e populado (1.734 trechos) | OK [EXECUTADO] |
| | Incompatibilidade de dimensão, coleção vazia, duplicação | OK [EXECUTADO], protegido por código |
| **Sistemas** | Back-end sobe, pré-voo sem erros, rotas e status HTTP | OK [EXECUTADO] |
| | Front-end renderiza, login, geração, revisão e validação pela tela | OK [EXECUTADO] |
| | Portas e serviços (SQLite local) | OK [EXECUTADO] |
| | Docker Compose | ATENÇÃO (válido, mas não subido; configuração diferente da do TCC) |
| **APIs** | Groq `openai/gpt-oss-120b` (geração) | OK [EXECUTADO] |
| | Gemini `gemini-3.5-flash-lite` (revisão) | OK [EXECUTADO] |
| | Chave ou modelo inválido → erro claro e 503 | OK [EXECUTADO] |
| | 429 / `retry-after` / cota diária / timeout | OK [ESTÁTICO + testes unitários] |
| | Troca automática de provedor (fallback) | ATENÇÃO (não existe; contingência manual) |
| | Contratos front ↔ back | OK [ESTÁTICO + EXECUTADO] |
| **Testes** | Suíte automatizada | OK [EXECUTADO] 146/146 |

Nenhum item em FALHA.

---

## 2. Evidências

### RAG
- **Corpus** [EXECUTADO]: `ingestao/oficial/` com `L14133.htm`, `D10947.htm` e `L13709.htm`
  (HTML do Planalto, 26/10/2026, SHA-256 em `MANIFESTO.yaml`). Seed: 1.249 + 75 + 410 =
  **1.734 dispositivos** no banco (`trecho_normativo`) e no índice.
- **Chunking** [ESTÁTICO] (`core/segmentador.py`): sem tamanho fixo nem sobreposição. A
  unidade é o **dispositivo** (caput, parágrafo ou inciso, com as alíneas), e o inciso leva
  como prefixo até 400 caracteres do caput, para não perder o sentido. Texto tachado,
  “(VETADO)”, “(Revogado)” e anotações editoriais são descartados.
- **Metadados** [EXECUTADO]: cada trecho tem `referencia` legível (ex.:
  “Decreto nº 10.947/2022, art. 8º, I”), norma, identificador vetorial e `vigente` (RN03,
  filtro de vigência na busca). A referência aparece no prompt, na tela (Fontes) e no Anexo I do `.docx`.
- **Relevância** [EXECUTADO], modo híbrido BGE-M3 + BM25, top-6:

  | Consulta | Portão | Principais trechos |
  |---|---|---|
  | “Quais informações devem constar no DFD?” | passa (0,668) | Decreto 10.947, art. 9º e art. 8º, I, II e VII |
  | “Inclusão no plano de contratações anual” | passa (0,723) | Decreto 10.947, arts. 5º, 6º § 2º e 15 |
  | “Dispensa de licitação por pequeno valor” | passa (0,590) | Lei 14.133, art. 72, V a VIII |
  | D12, cadeiras ergonômicas | passa (0,546) | Lei 14.133, art. 40, I e V (planejamento de compras), art. 23 § 1º |
  | F01, “dias de férias” | **barra** | — (geração não ocorre, fluxo A1) |
  | F09, “agendar reunião” | passa (0,551) | limitação conhecida, já descrita no TCC |

- **Grounding** [ESTÁTICO] (`llm/prompt.py`, p-1.1): regra 1 “use somente os trechos do
  CONTEXTO”; regra 2 exige os marcadores T1…T6 em cada campo redigido; regra 3 manda
  só extrair (com evidência literal) quantidade, valor, data e prioridade, sem estimar;
  regra 6 trata o conteúdo delimitado como dado (anti-injeção); saída em JSON.
  [EXECUTADO]: na minuta da Groq, todos os fundamentos citados estavam entre os 6 trechos
  recuperados (ancoragem 100%), e os campos III–VI vieram com a evidência literal da demanda.

### Embeddings e vetores
- `EMBEDDING_MODELO=BAAI/bge-m3`, sentence-transformers 6.2, torch 2.14 (CPU), modelo em
  `~/.cache/huggingface` → gerador `bge:BAAI/bge-m3`, **1024 dimensões**, limiar 0,52.
  Roda localmente, sem chave nem endpoint.
- “Vector store”: **índice numpy persistido** em `backend/db/indice.npz` (6,9 MB) + BM25 em
  `indice_lexical.json.gz`. Não é ChromaDB nem Pinecone (o ChromaDB saiu na 0.4). Após
  reinício da API: 1.734 trechos recarregados [EXECUTADO].
- Proteções [ESTÁTICO + EXECUTADO]: o índice grava o gerador que o construiu e recusa
  consulta com outro gerador (`IndiceIncompativel` → HTTP 503 “reindexe”); a dimensão é
  conferida; o seed é idempotente (só reindexa quando o hash da fonte muda) e repõe trechos
  faltantes. O novo pré-voo acusa índice vazio ou de outro gerador já na subida.

### Sistemas
- **Back-end** [EXECUTADO]: uvicorn subiu com pré-voo 9/9 OK (`.env`, `SECRET_KEY`, Groq,
  Gemini, NER, embeddings, modo híbrido, índice, banco). `/saude` com `pendencias: []`.
  Status observados: 200 (sucesso), 422 (portão, A1), 409 (RN01, exportar sem validação),
  401 (token inválido), 503 (provedor indisponível, A2). Nenhum `ERROR` no log da sessão.
- **Front-end** [EXECUTADO no navegador]: login do demandante → painel → “Nova demanda” →
  formulário → “Gerar minuta preliminar” → tela de revisão (selo de verificação, fontes
  T1–T6 com similaridade, Conformidade, Versões) → “Revisar texto” (indicador “Revisando o
  texto…” e depois o painel da sugestão) → tela de validação/exportação com o SHA-256.
  Console: só dois 404 da sondagem interna do Streamlit (`/Revisar_minuta/_stcore/health`),
  sem efeito.
- **Contratos** [ESTÁTICO]: as 21 funções de `frontend/cliente.py` batem com as rotas e os
  esquemas Pydantic (`DemandaEntrada`, `GeracaoEntrada`, validação com `id_minuta`, `decisao`,
  `campos_confirmados`). [EXECUTADO]: todas as rotas do fluxo responderam no formato esperado.
- **Infra**: SQLite local, portas 8001/8501 (lançador) e 8011/8511 (teste) livres.
  `docker compose config` válido [EXECUTADO]; containers não subidos.

### APIs externas
- Variáveis: `GROQ_API_KEY` definida · `GEMINI_API_KEY` definida (valores não exibidos).
- Groq: geração da D12 em **4,6 s** e da demanda de notebooks pela tela em ~10 s; modelo ativo.
- Gemini: revisão em **5,7 s** (API) e 10–20 s (tela).
- Chave inválida (as duas) → `ErroProvedorLLM: chave … inválida, revogada ou sem permissão`;
  modelo inexistente → `modelo inexistente na Groq` [EXECUTADO]. Na rota, isso vira 503 com
  “a demanda foi preservada” e o registro `FALHA_GERACAO` na auditoria [ESTÁTICO].
- 429/503: até `LLM_TENTATIVAS=3` novas tentativas, respeitando `retry-after` (Groq) ou
  `retryDelay` (Gemini); espera acima de 90 s ou cota diária falha na hora, com mensagem
  própria; timeout de 120 s por chamada. Coberto por 13 testes em `tests/test_provedores.py` [EXECUTADO].

---

## 3. Problemas detectados e como resolver

### 3.1 ATENÇÃO — IN SEGES/ME nº 58/2022 e modelos de DFD/ETP não estão no corpus
- **Causa:** decisão de escopo. O sistema gera só o **DFD** (art. 8º do Decreto
  10.947/2022); a IN 58/2022 trata do ETP e o TCC a declara “no referencial, mas não na base
  indexada” (Introdução). Não há templates: a estrutura do DFD está no prompt e no exportador.
- **Correção:** nenhuma no código. **No vídeo, não diga que o sistema gera ETP nem que
  consulta a IN 58.** Diga: “gera o DFD fundamentado na Lei 14.133, no Decreto 10.947 e na LGPD”.

### 3.2 ATENÇÃO — o portão deixa passar alguns pedidos fora do domínio
- **Causa:** o cosseno do BGE-M3 mede assunto, não intenção (F09 = 0,551 > 0,52). Resultado
  já reportado no TCC (E3 e teste ao vivo, 21 de 23).
- **Correção:** nenhuma (mudar o limiar invalidaria o E3). **Para mostrar o fluxo A1, use F01**
  (“Gostaria de saber quantos dias de férias tenho direito neste ano.”).

### 3.3 ATENÇÃO — não há troca automática de provedor
- **Causa:** por desenho (RNF08), o provedor é escolhido por configuração e cada versão
  registra quem a gerou; uma falha cai no fluxo A2, sem trocar de modelo sozinha.
- **Correção (contingência durante a gravação):** se a Groq falhar (cota ou queda), troque
  no `.env` `LLM_PROVEDOR=gemini` (e, se quiser, `LLM_PROVEDOR_CORRECAO=groq`), feche a
  janela “DFD - API” e rode `iniciar_demo.bat` de novo. Antes de gravar, confira as duas chaves com
  `python -m scripts.verificar_ambiente --provedores`.

### 3.4 ATENÇÃO — tempo de espera em caso de 429
- **Causa:** com novas tentativas (até 3 × 90 s), a API pode passar dos 180 s de
  `API_TIMEOUT` do front-end, que então mostra “O serviço demorou a responder”.
- **Correção:** só acontece com o limite estourado. Rode o pré-voo com `--provedores`
  minutos antes e evite gerar várias minutas seguidas antes de gravar.

### 3.5 ATENÇÃO — Docker Compose não reproduz a configuração do TCC
- **Causa:** a imagem não instala BGE-M3 nem spaCy; usa `hash` + BM25.
- **Correção:** grave com a execução local (`iniciar_demo.bat`); o Docker fica como alternativa.

### 3.6 Observações de gravação
- Navegue pela **barra lateral** do Streamlit, não pela barra de endereços: recarregar a
  URL abre uma nova sessão e pede login de novo.
- Em janela de 1024 px, os botões da revisão aparecem abreviados (“Ajustar de…”). **Grave
  em tela cheia (≥ 1280 px).**
- A primeira geração após subir a API já não espera o BGE-M3 (o pré-voo o carrega na subida).

---

## 4. Teste prático de ponta a ponta

### 4.1 Executado pela API (11/11 aprovados)

| Passo | Requisição | Resultado obtido |
|---|---|---|
| Saúde | `GET /saude` | bge-m3, 1.734 trechos, groq/gemini, `pendencias: []` |
| Login | `POST /auth/login` (demandante) | token JWT |
| Fluxo A1 | `POST /demandas` (F01) → `POST /dfd/1/gerar` | **422** “Não foram encontrados fundamentos normativos suficientes…” (modelo não chamado) |
| Registro | `POST /demandas` (D12) | `id_dfd=2` |
| Geração | `POST /dfd/2/gerar` | **200** em 4,6 s · 6 fontes · ancoragem 1,0 · prontidão 0,875 · quantidade “15” com evidência “15 cadeiras ergonômicas” |
| Revisão de texto | `POST /dfd/2/corrigir` | **200** em 5,7 s (Gemini) |
| RN01 | `POST /dfd/2/exportar` antes de validar | **409** |
| Validação | `POST /dfd/2/validar` (8 campos, aprovado) | **200** |
| Exportação | `POST /dfd/2/exportar` + download | **200**, `.docx` de 40.579 bytes, SHA-256 conferido |
| Auditoria | `GET /auditoria/integridade` (gestor) | `{"integra": true, "total": 9}` |

### 4.2 Executado pela interface
Entrada: título “Notebooks para os laboratórios das escolas”; descrição “Aquisição de 40
notebooks para os laboratórios de informática das escolas municipais, prioridade alta,
estimativa de R$ 180.000,00, conclusão em 30/06/2027, conforme o plano de contratações anual.”

Obtido: DFD 0003/2026, versão 1, “gerada pelo modelo”; selo “as citações de 100% dos
campos redigidos conferem com os trechos recuperados”; I fundamentado em T1 (Lei 14.133,
art. 40, I) e T2 (art. 18, § 1º, VI); II em T5 (art. 23, § 1º, V); III a VI extraídos com evidência
literal; VII pendente (“o sistema não estima”); “Revisar texto” com sugestão do Gemini.

### 4.3 Roteiro para refazer na tela (o que o vídeo mostra)
1. `iniciar_demo.bat` → “Sistema no ar”.
2. Entrar como `demandante@orgao.gov.br` / `demandante123` → **Nova demanda**.
3. Descrição D12: “Compra de 15 cadeiras ergonômicas para o setor de atendimento ao público,
   com valor estimado de R$ 12.000,00, prioridade média.” → **Gerar minuta preliminar**.
   **Esperado:** em ~5–10 s, a revisão com selo 100%, fontes da Lei 14.133 (art. 40 e art. 23),
   quantidade 15, valor R$ 12.000,00, prioridade média, data e vinculação pendentes.
4. **Revisar texto** → sugestão do Gemini (aplicar ou não) → **Prosseguir para validação**.
5. Confirmar os 8 campos → aprovar → **Exportar DFD em .docx** → baixar (anexos I a III).
6. (Opcional) Nova demanda F01 → **Esperado:** “Não foram encontrados fundamentos
   normativos suficientes…”, sem chamar o modelo.
7. Sair → entrar como `gestor@orgao.gov.br` / `gestor123` → **Base normativa** (cadeia de
   auditoria íntegra) e **Indicadores**.

Depois de ensaiar, para voltar à base vazia: feche a API e copie os três arquivos de
`backend/db/base_limpa/` sobre os de `backend/db/` (apague antes `dfd.sqlite3-wal` e `-shm`, se houver).
