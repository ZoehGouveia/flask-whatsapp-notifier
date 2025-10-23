# App Flask - Notificador WhatsApp via UAZAPI

Este é um app Flask que replica as funcionalidades do app FastAPI original, permitindo enviar notificações via WhatsApp através da API UAZAPI.

## Funcionalidades

- Endpoint `/notify` que aceita parâmetros via query string
- Validação de parâmetros obrigatórios
- Integração com UAZAPI para envio de mensagens WhatsApp
- Tratamento de erros robusto
- Resposta em JSON

## Instalação

1. Instale as dependências:
```bash
pip install -r requirements.txt
```

## Como usar

1. Execute o app:
```bash
python flask_app.py
```

2. Acesse o endpoint:
```
http://localhost:5000/notify?numeroWhatsapp=5511914693221&numeroPedido=99999&Status=Enviado
```

## Parâmetros

- `numeroWhatsapp`: Número do WhatsApp (mínimo 10 caracteres)
- `numeroPedido`: Número do pedido
- `Status`: Status do pedido (ex: "Enviado", "Em Separação", "Entregue")

## Exemplo de resposta

```json
{
  "ok": true,
  "enviado_para": "5511914693221",
  "pedido": "99999",
  "status_pedido": "Enviado",
  "uazapi_resposta": {...}
}
```

## Diferenças do FastAPI

- Usa Flask em vez de FastAPI
- Usa `requests` em vez de `httpx`
- Validações manuais em vez de Query parameters automáticos
- Tratamento de erros adaptado para Flask
