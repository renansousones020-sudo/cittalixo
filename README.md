# ♻️ CittaLixo v3.2.0 — Recife & Olinda

Aplicação web progressiva (PWA) e API REST **100% gratuita** com **Níveis de Acesso (Modo Cidadão / Usuário e Modo Admin / Gestor)** para identificação de **Ecopontos / Ecoestações fixas**, visualização de **rotas reais e horários dos caminhões de coleta domiciliar**, agendamento gratuito de **Cata-Treco (móveis e volumosos)**, mapeamento colaborativo de **pontos críticos de lixo acumulado (com classificação comunitária se ainda está lá ou já foi limpo)**, **Painel Gestor exclusivo para Admin com exportação CSV/JSON** e **educação ambiental** nas cidades de **Olinda e Recife (PE)**.

---

## 📌 Histórico de Evolução e Versões

- **v1.0.0 (Original)**: Protótipo inicial em memória com apenas 1 ponto no Recife e `index.html` estático desconectado da API.
- **v2.0.0**: Integração completa Front-end/Back-end (`fetch('/pontos')`), banco de dados persistente SQLite (`cittalixo.db`), expansão para **Olinda e Recife**, filtros combinados, status em tempo real (*Aberto agora*), geolocalização GPS (*Perto de Mim* via Haversine) e geocodificação gratuita via Nominatim.
- **v3.0.0**:
  - 🛣️ **Rotas Reais nas Ruas (OSRM/OpenStreetMap)**: Traçado viário real sem atravessar casas ou rios, com **setas direcionais (`➤`)** e **animação do caminhão baseada no horário real do usuário** (com alerta transparente de simulação estimada).
  - ✏️ **CRUD Completo na Interface**: Botões de **Editar (`PUT`)** e **Excluir (`DELETE`)** diretamente em cada card.
  - ⚠️ **Aba Exclusiva de Denúncias de Lixo Acumulado**: Pino laranja crítico no mapa, filtro de pendentes/resolvidas e botão **Marcar como Resolvido** (`/denuncias`).
  - 📚 **Aba de Guia Rápido de Descarte + Mini-Quiz Interativo**.
  - 📊 **Dashboard de Estatísticas em Tempo Real** no topo da página.
  - 📱 **PWA (Progressive Web App)** com `manifest.json` e `sw.js` (funcionamento com cache offline e instalável no celular).
  - ⚡ **Script `iniciar_servidor.bat`** para ligar o servidor e abrir o navegador automaticamente com 1 clique.
- **v3.1.0**:
  - 🛋️ **Aba de Agendamento de Cata-Treco (Móveis, Colchões e Eletrodomésticos)**: Geração automática de protocolo (`CT-2026-XXX`), pinos roxos no mapa e controle de status (*Agendado* / *Recolhido*) via endpoints `/catatreco`.
  - 🌙 **Modo Escuro (`Dark Mode`) + Camada de Satélite Esri**: Alternância de tema clara/escura no cabeçalho salva no navegador e botão no mapa para alternar entre **Mapa de Ruas** e **Visão de Satélite Real (Esri World Imagery)** 100% gratuita.
  - 📊 **Aba de Painel Gestor & Dados Abertos**: Gráficos visuais comparativos entre Olinda e Recife, taxa de resolução de denúncias, bairros mais críticos e botões para **baixar planilhas CSV (compatíveis com Excel)** e **JSON** gratuitamente.
  - 🔔 **Filtro Rápido por Dia da Semana (`Passa / Abre Hoje`, `Seg` a `Dom`)**: Barra de pílulas rápidas na aba principal e filtro `dia_semana` na API (`GET /pontos?dia_semana=Seg`).
  - 🗺️ **Isolamento Individual por Aba no Mapa e nos Formulários**: Cada aba exibe exclusivamente seus próprios pinos e seu próprio formulário.
- **v3.2.0 (Versão Atual Completa — Controle de Níveis de Acesso)**:
  - 👤 **Modo Cidadão (Usuário — Padrão ao abrir)**:
    - Pode consultar todos os Ecopontos e Rotas de Caminhão, filtrar por cidade/dia/resíduo e usar o GPS *Perto de Mim*.
    - Pode solicitar agendamento gratuito de **Cata-Treco** (gerando protocolo).
    - Pode registrar **Denúncias de Lixo** e **classificar se o lixo ainda está no local (`👍 Ainda está lá! +1`) ou se já foi limpo (`👎 Já foi limpo / Não está mais`)**.
    - Pode usar a aba **📚 Guia & Quiz** normalmente.
    - **Restrições do Usuário**: Não pode adicionar/editar/excluir pontos de coleta, não vê a aba **Painel Gestor & Dados**, não pode marcar Cata-Treco como recolhido e não pode marcar oficialmente uma denúncia como resolvida.
  - 🛡️ **Modo Admin (Gestor — Alternância rápida no topo)**:
    - Libera o botão **`➕ Cadastrar Ponto/Rota`** e os botões **`✏️ Editar`** e **`🗑️ Excluir`** em todos os registros.
    - Libera a aba exclusiva **`🛡️ Painel Gestor & Dados`** com gráficos analíticos e exportação CSV/JSON.
    - Libera os botões **`✅ Marcar como Resolvido (Admin)`** nas denúncias e **`✅ Marcar como Recolhido`** nos agendamentos de Cata-Treco.

---

## 🚀 Como Executar e Testar

### 1. Com 1 Clique no Windows (`iniciar_servidor.bat`)
Dê **dois cliques** em [`iniciar_servidor.bat`](./iniciar_servidor.bat). Ele inicia o Uvicorn na porta `8000` e abre `http://127.0.0.1:8000` no navegador.

### 2. Pelo Terminal Python
```bash
..\.venv\Scripts\uvicorn.exe main:app --host 127.0.0.1 --port 8000 --reload
```
- **Aplicação Web (Mapa Interativo)**: `http://127.0.0.1:8000`
- **Documentação Swagger UI**: `http://127.0.0.1:8000/docs`
- **Health Check**: `http://127.0.0.1:8000/health`

### Configuração (senhas e banco)
Copie `.env.example` para `.env` (ignorado pelo git) e defina `CITTA_MOD_PASSWORD` e `CITTA_ADMIN_PASSWORD`; o servidor não inicia sem elas.
Por padrão usa SQLite local. Para PostgreSQL, defina `DATABASE_URL=postgresql://usuario:senha@host:5432/banco`.

### 3. Suítes de Testes Automatizados
```bash
# Testes de API e Banco SQLite (Pytest + FastAPI TestClient - 7 suítes cobrindo pontos, denúncias + classificação comunitária e cata-treco)
..\.venv\Scripts\pytest.exe test_api.py -v

# Testes End-to-End de Interface no Navegador (Selenium Headless)
..\.venv\Scripts\python.exe testes_cittalixo.py
```

---

## 📄 Relatório Unificado em PDF no Projeto

- [`Relatorio_Melhorias_e_Testes_CittaLixo.pdf`](./Relatorio_Melhorias_e_Testes_CittaLixo.pdf): Relatório técnico consolidado de evolução (da v1.0.0 até a **v3.2.0**), níveis de acesso, fontes oficiais (Recife e Olinda) e guia completo de testes.
