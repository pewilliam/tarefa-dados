# Desafio da tarde – Engenharia de Dados

> **Dados 100% fictícios.** Nenhum parceiro ou pedido aqui existe de verdade.

## Contexto

Você recebeu os pedidos de novembro/2026 de uma plataforma de delivery e o cadastro dos
parceiros (lojas e restaurantes). Os arquivos vieram **com problemas**, como na vida real.
Seu trabalho é limpar os dados e responder algumas perguntas do negócio.

Use as ferramentas que quiser. No fim, você vai **me explicar como fez** cada parte, então não
deixe no código nada que você não saiba explicar.

## Arquivos

| Arquivo | O que tem |
|---|---|
| `dados/pedidos.csv` | Pedidos de novembro/2026 (separador `;`) |
| `dados/parceiros.json` | Cadastro de parceiros (a cidade está dentro de `endereco`) |

## Roteiro

| Horário | O que fazer |
|---|---|
| 13:30 – 13:45 | Conversa inicial |
| 13:45 – 14:30 | **1. Olhar os dados** |
| 14:30 – 14:40 | Conversa rápida: o que você encontrou |
| 14:40 – 16:30 | **2. Limpar e calcular** |
| 16:30 – 17:00 | **3. Me explicar como fez** |

### 1. Olhar os dados (45 min)

Abra os arquivos e anote os problemas que encontrar, assim:

```
Arquivo | Coluna | Problema | Exemplo real (copie do arquivo) | Quantas linhas?
```

Antes de calcular, olhe umas 20 linhas e **chute** o valor médio de um pedido. Anote o chute.

### 2. Limpar e calcular (1h50)

Regras:

1. Linhas **exatamente iguais** são duplicatas: fica só uma.
2. Valores, datas, status e categorias ficam em um formato só.
3. Pedido com `valor_itens` menor ou igual a zero é **inválido**: fica fora das contas.
4. Pedido de parceiro que não está no cadastro **não** é descartado: entra como
   cidade e categoria `"Não identificada"`.

Perguntas para responder:

| # | Pergunta | Como calcular |
|---|---|---|
| 1 | Por cidade e no total: quantos pedidos, entregues e cancelados? | contagem de pedidos válidos |
| 2 | Qual a taxa de cancelamento por cidade e no total? | cancelados ÷ pedidos × 100 |
| 3 | Qual o GMV e o ticket médio por cidade e no total? | GMV = soma de `valor_itens` dos entregues; ticket = GMV ÷ entregues |
| 4 | Qual o GMV por categoria? | soma de `valor_itens` dos entregues |
| 5 | Quais os 5 parceiros com maior GMV? | id, nome e GMV |
| 6 | Qual dia do mês teve mais pedidos? | contagem de pedidos válidos por dia |

Pode usar script ou notebook, contanto que rode do começo ao fim sem ajuste manual.

### 3. Me explicar como fez (30 min)

Sem slides. Abra o código e me conte:

- quais problemas você encontrou e o que fez com cada um;
- as respostas das 6 perguntas;
- o seu chute do valor médio comparado com o ticket médio real.

Na dúvida durante a tarde, pergunte. Perguntar sobre regra de negócio faz parte do trabalho.
