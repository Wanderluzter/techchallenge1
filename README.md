# Tech Challenge - Fase 1: Case NPS Preditivo

## 📌 Contexto do Projeto
Com o crescimento acelerado do e-commerce nacional, as empresas enfrentam o desafio de manter a satisfação do cliente em larga escala. Atualmente, o **Net Promoter Score (NPS)** é coletado apenas após a jornada de compra, o que limita a capacidade de antecipar problemas e agir de forma preventiva.

Este projeto visa transformar dados operacionais (pedidos, logística e atendimento) em insights acionáveis para prever a satisfação do cliente antes mesmo da aplicação da pesquisa.

## 🎯 Objetivos
* **Identificar fatores operacionais**: Determinar quais variáveis (como atraso na entrega ou número de contatos) realmente influenciam o NPS.
* **Análise Exploratória (EDA)**: Compreender o comportamento dos clientes e identificar "pontos de ruptura" na experiência.
* **Modelo Preditivo**: Desenvolver uma estratégia de Ciência de Dados para antecipar o NPS, utilizando modelos de regressão ou classificação.
* **Apoio à Decisão**: Traduzir informações técnicas em recomendações claras para as áreas de logística e atendimento.

## 🛠️ Metodologia Utilizada
1.  **Entendimento do Negócio**: Reflexão sobre o impacto do NPS na recompra, marketing boca-a-boca e market share.
2.  **Definição da Target**: Identificação da variável de satisfação e análise de riscos associados.
3.  **EDA (Análise Exploratória)**: Análise com foco em negócio para identificar os principais geradores de detratores.
4.  **Estratégia Técnica**: Implementação em Python, seleção de variáveis, tratamento de dados e avaliação de resultados.

## 🌐 Página de demonstração
A pasta `site/` tem uma página estática (HTML, CSS e JavaScript, sem build) com o resultado do modelo, a matriz de confusão, os gráficos e a leitura para o negócio. Os números e as imagens são as saídas do notebook. A base do desafio não está no repositório, e a página não precisa dela.

Para publicar na Vercel, importe o repositório sem mudar nada: o `vercel.json` da raiz não instala nem builda nada e serve só a pasta `site/`. Para ver localmente: `python -m http.server -d site 8000`. O notebook e o script de deploy não dependem dessa pasta.

## 👥 Integrantes - Grupo (FIAP)
* **Leonardo Botelho** - RM 370654
* **Rafael Silva** - RM 365112

---
*Este projeto faz parte da Pós-Tech FIAP - IA Scientist.*
