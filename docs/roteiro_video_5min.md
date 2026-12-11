# Roteiro do vídeo de demonstração (5 minutos)

**Assistente de DFD** — protótipo do TCC “Uso de modelos de linguagem de grande escala
(LLMs) para a automação da fase preparatória em licitações públicas: foco no Documento de
Formalização da Demanda (DFD)”. Ronan Rocha Queiroga · Ciência da Computação, UDC ·
orientação: Prof. Me. Luciano dos Santos Cardoso.

Duração-alvo: **5:00** (narração com cerca de 680 palavras, ritmo de 140 palavras/min).
As esperas do modelo (5 a 20 s) devem ser **cortadas na edição**; os tempos abaixo já as descontam.

---

## Antes de gravar (10 minutos)

1. Na pasta `backend`, confira os provedores (as duas linhas devem dar `[ OK ]`):
   `.venv\Scripts\python.exe -m scripts.verificar_ambiente --provedores`
2. Se você ensaiou, restaure a base vazia: feche a API e copie `backend\db\base_limpa\*`
   sobre `backend\db\` (apague antes `dfd.sqlite3-wal` e `dfd.sqlite3-shm`, se existirem).
3. Dois cliques em `iniciar_demo.bat` → espere “Sistema no ar”.
4. Navegador em **tela cheia (≥ 1280 px)**, zoom 100–110%. Menu ⋮ → tema **Light** (fixo, não “System”).
5. Deixe num bloco de notas, para colar, os textos das demandas (seção “Textos para colar”).
6. Deixe o Word ou o LibreOffice pronto para abrir o `.docx`.
7. Feche o `.env`, os terminais e qualquer janela com chaves. Silencie as notificações.
8. Tenha à mão a figura de componentes do TCC (Figura 8) para a cena 2.

---

## Cenas

### Cena 1 — Abertura e problema · 0:00–0:30
**Tela:** slide de título (nome do trabalho, autor, orientador, UDC) ou tela de login do sistema.

**Narração:**
> Olá. Sou Ronan Queiroga, e este é o protótipo do meu TCC em Ciência da Computação na UDC,
> orientado pelo professor Luciano Cardoso. Pela Lei 14.133 de 2021, toda contratação pública
> começa com o Documento de Formalização da Demanda, o DFD, cujos oito campos estão no artigo 8º
> do Decreto 10.947 de 2022. A pergunta do trabalho é: um modelo de linguagem pode ajudar a
> redigir esse documento sem inventar fundamentos e sem tirar a decisão do agente público?

### Cena 2 — Como o sistema funciona · 0:30–1:05
**Tela:** figura de componentes do TCC (ou slide com o fluxo abaixo).

**Narração:**
> A interface é em Streamlit e conversa com uma API em FastAPI. A base normativa tem o texto
> oficial da Lei 14.133, do Decreto 10.947 e da LGPD, dividido por dispositivo, num total de
> 1.734 trechos. A busca é híbrida: o modelo BGE-M3, que roda localmente, combinado com o BM25.
> Se nenhum trecho for suficientemente parecido com a demanda, o sistema nem chama o modelo.
> Quando chama, a minuta é redigida pela Groq, com o modelo gpt-oss-120b, e um segundo modelo,
> o Gemini, sugere a revisão de texto. Por fim, o código confere cada citação, e só o agente
> público aprova e exporta o documento.

### Cena 3 — Login e registro da demanda · 1:05–1:35
**Tela:** login com `demandante@orgao.gov.br` / `demandante123` → **Nova demanda** → preencha
o título e cole a descrição da D12 → **Gerar minuta preliminar**.

**Narração:**
> Entro como demandante e registro uma necessidade fictícia: a compra de quinze cadeiras
> ergonômicas para o setor de atendimento ao público, com valor estimado e prioridade.
> Antes de qualquer gravação ou envio ao modelo, o sistema remove dados pessoais como CPF,
> e-mail e telefone. Agora peço a minuta preliminar.

*(Corte a espera da geração.)*

### Cena 4 — Revisão da minuta · 1:35–2:35
**Tela:** tela “Revisão da minuta”. Mostre, nesta ordem: o selo de verificação no topo → os
campos I e II com a linha “Fundamentos: T…” → os campos III a VI com “Extraído da demanda” →
o aviso de campo pendente (V e VII) → à direita, abra **Ver trecho completo** de uma fonte citada →
aba **Conformidade**.

**Narração:**
> Esta é a minuta gerada. Os campos de justificativa e de descrição do objeto foram redigidos
> pelo modelo, e cada um indica os trechos que o fundamentam, aqui, artigos da Lei 14.133.
> À direita estão os seis trechos recuperados, com a similaridade, e posso abrir o texto
> integral de cada um. A verificação automática confirmou que todas as citações estão entre
> os trechos recuperados, e o selo diz o que ela não confere: a interpretação jurídica.
> Quantidade, valor e prioridade não foram estimados, e sim extraídos da demanda, com o trecho
> literal como evidência. A data e a vinculação a outro DFD não foram informadas, então ficam
> como pendências para o agente preencher. A aba Conformidade mostra o checklist do artigo 8º.

### Cena 5 — Revisão de texto por um segundo modelo · 2:35–3:00
**Tela:** **Revisar texto** → painel “Sugestão de revisão de texto” → abra “O que o revisor alterou”.
Não é preciso aplicar.

**Narração:**
> O botão Revisar texto pede ao Gemini, um fornecedor diferente do que gerou a minuta, uma
> correção de redação dos campos um e dois. Nada é gravado sem a decisão do agente, e a sugestão
> é descartada se alterar números ou citações. Se eu aplicar, ela vira uma nova versão, registrada na auditoria.

*(Corte a espera da revisão.)*

### Cena 6 — Validação humana e exportação · 3:00–3:50
**Tela:** **Prosseguir para validação** → confirme os 8 campos um a um → marque **Li e concordo** →
**Aprovar DFD** → **Exportar DFD em .docx** → **Preparar download** → **Baixar .docx** → abra o
arquivo e role rapidamente: campos, bloco de validação, Anexo I, Anexo II.

**Narração:**
> Na validação, o agente confirma os oito campos, um por um, e aprova. Antes disso, a exportação
> fica bloqueada, e não só na interface: um gatilho no banco de dados impede exportar sem a
> validação humana da versão exata aprovada. O documento exportado traz os campos do artigo 8º
> com a fundamentação, o registro da validação e três anexos: o texto integral dos dispositivos
> citados, o relatório de verificação e o histórico de versões. O arquivo tem um hash SHA-256,
> conferido no download.

### Cena 7 — Quando não há fundamento · 3:50–4:15
**Tela:** volte à interface → **Nova demanda** → título “Dúvida sobre férias”, cole a descrição
da F01 → **Gerar minuta preliminar** → mostre a mensagem de erro aberta.

**Narração:**
> E se o pedido não for uma contratação? Aqui pergunto quantos dias de férias tenho direito.
> Nenhum trecho da base atinge o limiar de similaridade, e o sistema não chama o modelo: ele
> informa que não encontrou fundamentos e preserva a demanda para reformulação. Em vez de
> inventar, ele para.

### Cena 8 — Visão do gestor · 4:15–4:35
**Tela:** **Sair** → entre com `gestor@orgao.gov.br` / `gestor123` → **Base normativa** (aba Base normativa:
normas e vigência; aba **Registros de auditoria**: “Cadeia de auditoria íntegra”) → **Indicadores**.

**Narração:**
> O gestor da base controla a vigência das normas e confere a auditoria: cada ação gera um
> registro encadeado por hash, que o banco não deixa alterar nem apagar. O painel de
> indicadores mostra as gerações, as barradas pelo portão, a ancoragem das citações e as aprovações.

### Cena 9 — Resultados e encerramento · 4:35–5:00
**Tela:** slide com os resultados (ou o gráfico do E9 do TCC) e, por fim, slide de agradecimento.

**Narração:**
> Na avaliação, com o mesmo modelo e as mesmas demandas, a precisão das citações passou de 15%,
> com o modelo sozinho, para 62% com o sistema completo, com menos dispositivos citados por minuta.
> A avaliação com usuários reais fica para trabalhos futuros. A conclusão é que a
> automação do DFD é viável quando o sistema redige, a arquitetura registra e restringe, e o
> agente público confere, corrige e decide. Obrigado.

---

## Textos para colar

**D12 — cenário principal**
- Título: `Cadeiras ergonômicas para o atendimento`
- Descrição: `Compra de 15 cadeiras ergonômicas para o setor de atendimento ao público, com valor estimado de R$ 12.000,00, prioridade média.`

**F01 — fluxo A1 (barrada)**
- Título: `Dúvida sobre férias`
- Descrição: `Gostaria de saber quantos dias de férias tenho direito neste ano.`

---

## O que dizer e o que evitar

| Diga | Evite |
|---|---|
| “gera o DFD” | “gera o ETP” (o ETP é etapa correlata, fora do protótipo) |
| “base com a Lei 14.133, o Decreto 10.947 e a LGPD” | “consulta a IN 58/2022” (está no referencial, não na base) |
| “índice vetorial com BGE-M3 e BM25” | “banco vetorial ChromaDB” (retirado na versão 0.4) |
| “remove CPF, e-mail e telefone antes de gravar” | “remove todos os dados pessoais” (82% no teste) |
| “a verificação confere as citações” | “a verificação garante que o documento está correto” |
| “demandas fictícias” | mostrar dados reais ou o `.env` |

Não use a F09 (reunião) nem a F49 (improbidade) como exemplo de pedido barrado: elas passam
pelo portão, como o TCC registra.

## Se algo der errado durante a gravação

| Sintoma | O que fazer |
|---|---|
| “O serviço de geração está temporariamente indisponível” | Cota da Groq ou rede. Troque `LLM_PROVEDOR=gemini` no `.env`, feche as janelas e rode `iniciar_demo.bat` |
| “O serviço demorou a responder” | Limite de uso (429). Espere 1 minuto e clique de novo |
| Pediu login de novo | Você recarregou a página: navegue sempre pela barra lateral |
| Minuta diferente da ensaiada | Normal: o texto do modelo varia. Os fundamentos e os campos extraídos se mantêm |

## Tempo por cena

| Cena | Início | Duração |
|---|---|---|
| 1. Abertura e problema | 0:00 | 30 s |
| 2. Como funciona | 0:30 | 35 s |
| 3. Login e demanda | 1:05 | 30 s |
| 4. Revisão da minuta | 1:35 | 60 s |
| 5. Revisar texto | 2:35 | 25 s |
| 6. Validação e exportação | 3:00 | 50 s |
| 7. Pedido barrado | 3:50 | 25 s |
| 8. Gestor | 4:15 | 20 s |
| 9. Resultados e encerramento | 4:35 | 25 s |

Se passar de 5:00, corte primeiro a cena 8 (o gestor) e depois o trecho de “O que o revisor alterou” na cena 5.
