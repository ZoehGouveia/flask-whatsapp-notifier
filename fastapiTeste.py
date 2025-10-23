#uvicorn fastapiTeste:app --reload  
# http://localhost:8000/notify?numeroWhatsapp=5511914693221&numeroPedido=99999&Status=Enviado 

from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import JSONResponse
import httpx

app = FastAPI(title="Notificador WhatsApp via UAZAPI")

UAZAPI_URL = "https://edson.uazapi.com/send/text"
UAZAPI_TOKEN = "f9466714-dcb1-4430-8e2c-1d5d6080680c"  # token de teste

def montar_mensagem(numero_pedido: str, status: str) -> str:
    return (
        f"Olá! Seu pedido {numero_pedido} está com o status: {status}.\n"
        f"Qualquer dúvida, estamos à disposição. ✅"
    )

@app.get("/notify")
async def notify(
    numeroWhatsapp: str = Query(..., min_length=10, description="Ex.: 5511999999999"),
    numeroPedido: str = Query(..., description="Ex.: 12345"),
    Status: str = Query(..., description="Ex.: Enviado, Em Separação, Entregue, etc."),
):
    payload = {
        "number": numeroWhatsapp,
        "text": montar_mensagem(numeroPedido, Status),
    }

    # A UAZAPI pede header `token`. (Opcionalmente, se quiser, pode manter Authorization também.)
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "token": UAZAPI_TOKEN,
        # "Authorization": f"Bearer {UAZAPI_TOKEN}",  # deixe comentado; use só se sua instância aceitar
    }

    timeout = httpx.Timeout(10.0, connect=10.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            resp = await client.post(UAZAPI_URL, json=payload, headers=headers)
        except httpx.RequestError as exc:
            raise HTTPException(status_code=502, detail=f"Falha ao conectar na UAZAPI: {exc}") from exc

    if resp.status_code // 100 != 2:
        try:
            detalhe = resp.json()
        except Exception:
            detalhe = resp.text
        raise HTTPException(
            status_code=resp.status_code,
            detail={"mensagem": "Erro ao enviar mensagem na UAZAPI", "resposta": detalhe},
        )

    try:
        data = resp.json()
    except Exception:
        data = {"raw": resp.text}

    return JSONResponse(
        content={
            "ok": True,
            "enviado_para": numeroWhatsapp,
            "pedido": numeroPedido,
            "status_pedido": Status,
            "uazapi_resposta": data,
        }
    )
# uvicorn main:app --reload --host 0.0.0.0 --port 8000
