import os
import json
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from groq import Groq
from ddgs import DDGS

load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

groq_client = Groq(api_key=GROQ_API_KEY)
historico_conversas = {}

SYSTEM_PROMPT = (
    "Você é um assistente pessoal de IA, útil, direto e simpático. "
    "Responda em português do Brasil, de forma clara e objetiva. "
    "Quando precisar de informação atual (notícias, resultados, preços, eventos recentes), "
    "use a ferramenta de busca na web antes de responder."
)

# Descrição da ferramenta que o modelo pode chamar
FERRAMENTAS = [
    {
        "type": "function",
        "function": {
            "name": "buscar_na_web",
            "description": "Busca informações atuais na internet. Use para notícias, resultados de jogos, preços, eventos recentes ou qualquer coisa que exija dados atualizados.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "O termo de busca, em português ou inglês, o mais específico possível."
                    }
                },
                "required": ["query"]
            }
        }
    }
]

def buscar_na_web(query: str) -> str:
    try:
        resultados = DDGS().text(query, max_results=5)
        if not resultados:
            return "Nenhum resultado encontrado."
        texto = ""
        for r in resultados:
            texto += f"- {r['title']}: {r['body']}\n"
        logger.info(f"RESULTADO DA BUSCA:\n{texto}")  # <-- linha nova
        return texto
    except Exception as e:
        logger.error(f"Erro na busca web: {e}")
        return "Erro ao realizar a busca."
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Olá! Eu sou seu agente de IA pessoal 🤖\n"
        "Posso responder perguntas e pesquisar coisas atuais na web pra você!"
    )

async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    mensagem_usuario = update.message.text

    if user_id not in historico_conversas:
        historico_conversas[user_id] = [{"role": "system", "content": SYSTEM_PROMPT}]

    historico_conversas[user_id].append({"role": "user", "content": mensagem_usuario})
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    try:
        mensagens = historico_conversas[user_id]

        # Primeira chamada: o modelo decide se quer usar a ferramenta
        resposta = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=mensagens,
            tools=FERRAMENTAS,
            tool_choice="auto",
            max_tokens=1024,
        )

        mensagem_resposta = resposta.choices[0].message

        # Se o modelo pediu pra usar a ferramenta de busca
        if mensagem_resposta.tool_calls:
            mensagens.append(mensagem_resposta)

            for tool_call in mensagem_resposta.tool_calls:
                if tool_call.function.name == "buscar_na_web":
                    args = json.loads(tool_call.function.arguments)
                    resultado_busca = buscar_na_web(args["query"])

                    mensagens.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": resultado_busca,
                    })

            # Segunda chamada: agora o modelo formula a resposta final com base na busca
            resposta_final = groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=mensagens,
                max_tokens=1024,
            )
            texto_resposta = resposta_final.choices[0].message.content
        else:
            texto_resposta = mensagem_resposta.content

        historico_conversas[user_id].append({"role": "assistant", "content": texto_resposta})

        if len(historico_conversas[user_id]) > 21:
            historico_conversas[user_id] = [historico_conversas[user_id][0]] + historico_conversas[user_id][-20:]

        await update.message.reply_text(texto_resposta)

    except Exception as e:
        logger.error(f"Erro ao processar mensagem: {e}")
        await update.message.reply_text(
            "Ops, tive um problema pra processar isso. Tenta de novo em instantes."
        )

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))
    logger.info("Bot iniciado, aguardando mensagens...")
    app.run_polling()

if __name__ == "__main__":
    main()
