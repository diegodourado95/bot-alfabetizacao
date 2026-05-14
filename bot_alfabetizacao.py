from flask import Flask, request, jsonify
import requests
import threading
import time

app = Flask(__name__)

# ── CONFIG Z-API ──────────────────────────────────────────────────────────────
INSTANCE_ID  = "3F0F6581B6415168D1C6261BBD342883"
TOKEN        = "F8EEBAB3ECDAABD6B1D83FA4"
CLIENT_TOKEN = "F4b2486bf327b4b5e8307e82b483052b6S"
BASE_URL     = f"https://api.z-api.io/instances/{INSTANCE_ID}/token/{TOKEN}"
HEADERS      = {"Client-Token": CLIENT_TOKEN, "Content-Type": "application/json"}

# ── CONFIGURAÇÕES ─────────────────────────────────────────────────────────────
DELAY_SEGUNDOS = 90

RESPOSTA = """Oi! 👋 Já que você veio até mim, vou liberar o Pacote Completo por R$12,90, desconto especial só pra você.

São +200 dinâmicas de alfabetização + 3 bônus, tudo pronto pra imprimir e aplicar.

Garante aqui: https://pay.wiapy.com/8izCCV4HH 😊"""

# Gatilho EXCLUSIVO de alfabetização
PALAVRAS_CHAVE_ALFABETIZACAO = [
    "dinâmicas de alfabetização",
    "dinamicas de alfabetizacao",
    "interessada nas dinâmicas de alfabetização",
    "interessada nas dinamicas de alfabetizacao",
]

# Palavras que BLOQUEIAM a resposta
PALAVRAS_BLOQUEIO = [
    "reembolso",
    "cancelar",
    "cancelamento",
    "devolver",
    "devolução",
    "estorno",
    "arte infantil",
    "dinâmicas de arte",
    "dinamicas de arte",
]

# Mensagens muito curtas (menos de 15 caracteres) são ignoradas
TAMANHO_MINIMO = 15

ja_respondidos = set()

def deve_responder(mensagem):
    msg_lower = mensagem.lower()

    # Ignora mensagens curtas
    if len(mensagem.strip()) < TAMANHO_MINIMO:
        return False

    # Ignora mensagens com palavras de bloqueio
    if any(p in msg_lower for p in PALAVRAS_BLOQUEIO):
        return False

    # Só responde se tiver gatilho de alfabetização
    return any(p in msg_lower for p in PALAVRAS_CHAVE_ALFABETIZACAO)

def enviar_mensagem(telefone, mensagem):
    url = f"{BASE_URL}/send-text"
    payload = {"phone": telefone, "message": mensagem}
    try:
        resp = requests.post(url, json=payload, headers=HEADERS, timeout=15)
        return resp.status_code
    except Exception as e:
        print(f"Erro ao enviar: {e}")
        return 0

def responder_com_delay(telefone):
    time.sleep(DELAY_SEGUNDOS)
    status = enviar_mensagem(telefone, RESPOSTA)
    if status == 200:
        print(f"✅ [ALFABETIZAÇÃO] Respondido: {telefone}")
    else:
        print(f"❌ [ALFABETIZAÇÃO] Erro ao responder {telefone}: {status}")

@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        data = request.json
        print(f"Webhook recebido: {data}")

        # Ignora mensagens enviadas por mim
        if data.get("fromMe"):
            return jsonify({"status": "ignored"}), 200

        telefone = data.get("phone", "")
        texto = data.get("text", {}).get("message", "") if isinstance(data.get("text"), dict) else ""

        if not telefone or not texto:
            return jsonify({"status": "no_data"}), 200

        # Já respondeu esse número
        if telefone in ja_respondidos:
            return jsonify({"status": "already_replied"}), 200

        if deve_responder(texto):
            ja_respondidos.add(telefone)
            t = threading.Thread(target=responder_com_delay, args=(telefone,))
            t.daemon = True
            t.start()
            print(f"⏳ [ALFABETIZAÇÃO] Resposta agendada para {telefone} em {DELAY_SEGUNDOS}s")

        return jsonify({"status": "ok"}), 200

    except Exception as e:
        print(f"Erro no webhook: {e}")
        return jsonify({"status": "error"}), 500

@app.route("/", methods=["GET"])
def home():
    return "Bot Alfabetização ativo 📚", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
