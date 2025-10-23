# python flask_app.py
# http://localhost:5000/notify?numeroWhatsapp=5511914693221&numeroPedido=99999&Status=Enviado

from flask import Flask, request, jsonify
import requests
import json

app = Flask(__name__)

UAZAPI_URL = "https://edson.uazapi.com/send/text"
UAZAPI_TOKEN = "f9466714-dcb1-4430-8e2c-1d5d6080680c"  # token de teste

def montar_mensagem(numero_pedido: str, status: str) -> str:
    return (
        f"Olá! Seu pedido {numero_pedido} está com o status: {status}.\n"
        f"Qualquer dúvida, estamos à disposição. ✅"
    )

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "message": "Flask WhatsApp Notifier API",
        "endpoints": {
            "/notify": "GET - Enviar notificação WhatsApp",
            "parameters": {
                "numeroWhatsapp": "Número do WhatsApp (ex: 5511999999999)",
                "numeroPedido": "Número do pedido (ex: 12345)",
                "Status": "Status do pedido (ex: Enviado, Em Separação, Entregue)"
            }
        },
        "example": "/notify?numeroWhatsapp=5511914693221&numeroPedido=99999&Status=Enviado"
    })

@app.route('/notify', methods=['GET'])
def notify():
    # Obter parâmetros da query string
    numero_whatsapp = request.args.get('numeroWhatsapp')
    numero_pedido = request.args.get('numeroPedido')
    status = request.args.get('Status')
    
    # Validações
    if not numero_whatsapp:
        return jsonify({"error": "Parâmetro 'numeroWhatsapp' é obrigatório"}), 400
    
    if not numero_pedido:
        return jsonify({"error": "Parâmetro 'numeroPedido' é obrigatório"}), 400
    
    if not status:
        return jsonify({"error": "Parâmetro 'Status' é obrigatório"}), 400
    
    if len(numero_whatsapp) < 10:
        return jsonify({"error": "Número do WhatsApp deve ter pelo menos 10 caracteres"}), 400
    
    # Montar payload
    payload = {
        "number": numero_whatsapp,
        "text": montar_mensagem(numero_pedido, status),
    }
    
    # Headers para UAZAPI
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "token": UAZAPI_TOKEN,
    }
    
    # Fazer requisição para UAZAPI
    try:
        response = requests.post(
            UAZAPI_URL, 
            json=payload, 
            headers=headers, 
            timeout=10
        )
    except requests.RequestError as exc:
        return jsonify({
            "error": "Falha ao conectar na UAZAPI",
            "detail": str(exc)
        }), 502
    
    # Verificar se a resposta foi bem-sucedida
    if response.status_code // 100 != 2:
        try:
            detalhe = response.json()
        except Exception:
            detalhe = response.text
        
        return jsonify({
            "error": "Erro ao enviar mensagem na UAZAPI",
            "status_code": response.status_code,
            "resposta": detalhe
        }), response.status_code
    
    # Processar resposta bem-sucedida
    try:
        data = response.json()
    except Exception:
        data = {"raw": response.text}
    
    return jsonify({
        "ok": True,
        "enviado_para": numero_whatsapp,
        "pedido": numero_pedido,
        "status_pedido": status,
        "uazapi_resposta": data,
    })

if __name__ == '__main__':
    # Para desenvolvimento local
    app.run(debug=True, host='0.0.0.0', port=5000)
else:
    # Para produção (Railway/Heroku)
    app = app
