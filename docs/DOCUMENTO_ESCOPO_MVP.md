# Documento de Escopo — Tradutor de Libras em Tempo Real (MVP)

**Autor:** Davi 
**Versão:** 1.0 — Fase 2 (Pesquisa e Definição de Escopo) 
**Data:** 27/11/2026
**Projeto:** Extensão de navegador com IA para tradução simultânea de sinais em videochamadas

---

## 1. Visão do MVP

Uma extensão Chrome que acessa a câmera do usuário durante uma videochamada (Google Meet, Zoom Web), identifica sinais de Libras realizados com as mãos e exibe a tradução em tempo real como legenda sobreposta na tela — sem servidor externo, rodando inteiramente no navegador.

## 2. Vocabulário-alvo (50 sinais)

| Categoria | Nº | Sinais |
|---|---|---|
| Saudações | 7 | Oi, Bom dia, Boa tarde, Boa noite, Tchau, Prazer, Desculpa |
| Sim/Não | 4 | Sim, Não, Não sei, Concordo |
| Comunicação | 7 | Obrigado, Por favor, Pode repetir, Não entendi, Mais devagar, Um momento, Entendi |
| Pronomes | 5 | Eu, Você, Ele, Nós, Vocês |
| Números | 7 | Zero, Um, Dois, Três, Quatro, Cinco, Dez |
| Dias/Tempo | 6 | Segunda, Terça, Quarta, Quinta, Sexta, Hoje |
| Perguntas | 6 | O quê, Quem, Quando, Onde, Por quê, Como |
| Corporativo | 8 | Reunião, Equipe, Projeto, Prazo, Trabalho, Cliente, E-mail, Contrato |
| **Total** | **50** | |

### Distribuição por tipo de modelo

| Tipo | Nº de sinais | Modelo | Entrada |
|---|---|---|---|
| Estático | 16 | MLP / Random Forest | 1 frame × 63 features (21 landmarks × x,y,z) |
| Dinâmico | 34 | LSTM / GRU | 15–25 frames × 63 features |

### Sinais ambíguos e estratégia

| Sinal | Ambiguidade | Estratégia |
|---|---|---|
| Oi vs Tchau | Mesmo movimento, posição diferente | Diferenciar por ponto de articulação (rosto vs corpo) |
| Ele vs Ela | Idênticos, contexto decide | Classe única "Ele/Ela" |
| Prazer vs Por favor | Mesmo ponto (peito) | Diferenciar por trajetória (deslize vs círculo) |
| Desculpa vs Concordo | Punho no peito | Diferenciar por movimento (círculo vs sobe/desce) |
| Reunião vs Equipe vs Projeto | Mãos juntas | Diferenciar por entrelaçamento, subida vs abertura |
| Segunda a Sexta | Numeração de dedos | Atenção à dedo estendido; gravar bem cada um |

## 3. Pipeline do sistema
[Câmera] → [MediaPipe Holistic] → [Detector Estático/Dinâmico]
↓
[Modelo Estático] [Modelo Dinâmico]
↓
[Suavização temporal]
↓
[Texto traduzido]
↓
[Overlay de legenda]
↓
[Meet / Zoom Web]

### Onde cada etapa roda

| Etapa | Onde | Tecnologia |
|---|---|---|
| Captura de câmera | Navegador | `getUserMedia` API |
| Extração de landmarks | Navegador | MediaPipe JS (Hands/Holistic) |
| Classificação | Navegador | TensorFlow.js (modelo convertido) |
| Suavização temporal | Navegador | JavaScript (janela deslizante) |
| Injeção de legenda | Navegador | Content script (Manifest V3) |

**Decisão arquitetural:** todo o pipeline roda no cliente. Nenhum servidor pago é necessário. Isso é viável porque MediaPipe e TensorFlow.js são leves o suficiente para rodar em notebooks comuns.

## 4. O que o MVP faz

- ✅ Reconhece 50 sinais de Libras isolados (um por vez)
- ✅ Reconhece sinais estáticos (configuração única) com boa precisão
- ✅ Reconhece sinais dinâmicos simples (sequência curta de movimento)
- ✅ Exibe legenda em tempo real sobre a videochamada
- ✅ Roda inteiramente no navegador (sem servidor)
- ✅ Funciona em Google Meet e Zoom Web (Chrome desktop)

## 5. O que fica de fora (trabalhos futuros)

### Limitações de escopo linguístico
- ❌ **Gramática de Libras** — o MVP traduz sinais isolados, não frases com estrutura gramatical própria (a Libras tem sintaxe diferente do português)
- ❌ **Classificadores** — construções que usam o espaço de sinalização para representar objetos e ações
- ❌ **Expressões faciais gramaticais** — no MVP, expressões são capturadas como features, mas não interpretadas como marcadores gramaticais (ex: negação por sobrancelhas)
- ❌ **Sinais compostos** — sinais que combinam dois ou mais sinais em sequência
- ❌ **Variação dialetal** — regionalismos de Libras não cobertos

### Limitações técnicas
- ❌ **Vocabulário estendido** (36 sinais) — fica para Fase 4 pós-MVP
- ❌ **Sinais com duas mãos complexas** — alguns corporativos exigem coordenação bimanual elaborada
- ❌ **Reconhecimento contínuo** — o MVP reconhece sinais isolados com pausa entre eles
- ❌ **Mobile** — extensão focada em Chrome desktop
- ❌ **Outros navegadores** — Firefox/Safari ficam para depois

### Limitações de validação
- ❌ **Testes com comunidade surda em larga escala** — previsto para Fase 6 (Integração e Testes)
- ❌ **Publicação científica** — artigo completo fica para Fase 8 (Documentação e Divulgação)

## 6. Critérios de sucesso do MVP

| Métrica | Meta |
|---|---|
| Acurácia geral (validação) | ≥ 85% |
| Acurácia por sinal (F1-score) | ≥ 0,75 para todos |
| Latência de inferência | ≥ 10 predições/segundo |
| Taxa de falsos positivos | ≤ 10% em frames sem sinal |
| Funciona em Meet | Sim (legenda visível) |
| Funciona em Zoom Web | Sim (legenda visível) |

## 7. Trabalhos relacionados estudados

1. **SignAll** — sistema comercial de tradução de ASL; referência de produto, mas proprietário.
2. **MediaPipe Hands (Google)** — base técnica para extração de landmarks; usado como componente.
3. **Artigos de Sign Language Recognition com MediaPipe** (CVPR/arXiv) — referência metodológica para o pipeline landmarks → classificador.
4. **Datasets públicos de ASL** (ex: WLASL, MS-ASL) — usados para validar o pipeline técnico antes do dataset próprio de Libras.
5. **INES (Instituto Nacional de Educação de Surdos)** — referência de estrutura da Libras e parâmetros dos sinais.

## 8. Próximos passos (Fase 3 — Dados)

1. Definir protocolo de gravação (resolução, enquadramento, iluminação, fundo).
2. Gravar 20–30 repetições por sinal (idealmente 2–3 pessoas).
3. Escrever script de extração de landmarks (vídeo → CSV/NumPy).
4. Normalizar landmarks (centralizar no pulso, escalar pelo tamanho da mão).
5. Data augmentation (rotação, espelhamento, ruído leve).
6. Dividir dataset em treino (70%) / validação (15%) / teste (15%), sem vazamento entre pessoas.
7. Documentar tudo em README do dataset.
