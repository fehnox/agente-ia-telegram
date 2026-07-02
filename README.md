# 🤖 Agente de IA — Bot Telegram com Busca Web

Agente de inteligência artificial pessoal, criado do zero e hospedado em um servidor próprio (Oracle Cloud), acessível via Telegram de qualquer lugar — inclusive pelo celular.

## 📋 Sobre o projeto

Este é meu primeiro projeto de agente de IA autônomo. Diferente de um chatbot comum, este agente é capaz de **decidir quando precisa buscar informações atualizadas na internet** antes de responder, usando a técnica de *tool use / function calling*.

## ✨ Funcionalidades

- 💬 Conversação natural em português, com memória de contexto por usuário
- 🔍 Busca na web em tempo real (notícias, cotações, resultados esportivos, etc.)
- ⚙️ Rodando 24/7 como serviço de sistema (systemd), com reinício automático em caso de falha
- 🔐 Gerenciamento seguro de credenciais via variáveis de ambiente

## 🛠️ Tecnologias utilizadas

- **Python 3.12**
- **[Groq API](https://groq.com/)** — inferência do modelo Llama 3.3 70B
- **python-telegram-bot** — integração com a API do Telegram
- **ddgs (DuckDuckGo Search)** — ferramenta de busca web
- **systemd** — gerenciamento do processo como serviço Linux
- **Oracle Cloud Infrastructure (Always Free tier)** — hospedagem

## 🏗️ Arquitetura

Usuário (Telegram)
↓
Bot Python (Telegram Handler)
↓
Groq API (Llama 3.3 70B)
↓
[decide se precisa buscar na web]
↓
DuckDuckGo Search (se necessário)
↓
Resposta final formulada e enviada ao usuário

## 🚀 Como rodar localmente

1. Clone o repositório:
```bash
git clone https://github.com/SEU_USUARIO/agente-ia.git
cd agente-ia
```

2. Crie e ative o ambiente virtual:
```bash
python3 -m venv venv
source venv/bin/activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. Crie um arquivo `.env` na raiz do projeto com:

TELEGRAM_BOT_TOKEN=seu_token_aqui
GROQ_API_KEY=sua_chave_aqui

5. Execute:
```bash
python3 bot.py
```
## 🔮 Próximos passos

- [ ] Memória persistente (banco de dados, ao invés de RAM)
- [ ] Sistema de lembretes/notificações agendadas
- [ ] Comandos `/limpar` e `/resumo`

## 👤 Autor

**Fernando** — https://www.linkedin.com/in/fernandobrigida/

## 📄 Licença

Este projeto está sob a licença MIT.
