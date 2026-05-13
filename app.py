from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from groq import Groq
from config import config
from cache import get_cached_response, set_cached_response
import uvicorn

app = FastAPI(title="Groq Chat")

try:
    client = Groq(api_key=config.GROQ_API_KEY)
except Exception:
    client = None

class ChatRequest(BaseModel):
    message: str

@app.get("/", response_class=HTMLResponse)
async def index():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Groq Chat</title>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600&display=swap" rel="stylesheet">
        <style>
            body { font-family: 'Outfit', sans-serif; background: #0f172a; color: white; display: flex; flex-direction: column; height: 100vh; margin: 0; }
            header { padding: 1rem 2rem; border-bottom: 1px solid #1e293b; background: #0f172a; }
            #chat { flex: 1; overflow-y: auto; padding: 2rem; display: flex; flex-direction: column; gap: 1rem; }
            .msg { padding: 0.8rem 1.2rem; border-radius: 12px; max-width: 80%; line-height: 1.4; }
            .user { align-self: flex-end; background: #312e81; border: 1px solid #4338ca; }
            .bot { align-self: flex-start; background: #1e293b; border: 1px solid #334155; }
            #input-area { padding: 1.5rem; background: #0f172a; border-top: 1px solid #1e293b; display: flex; gap: 1rem; }
            input { flex: 1; background: #1e293b; border: 1px solid #334155; padding: 0.8rem; border-radius: 8px; color: white; outline: none; }
            button { background: #4f46e5; border: none; padding: 0 1.5rem; border-radius: 8px; color: white; cursor: pointer; font-weight: 600; }
        </style>
    </head>
    <body>
        <header><h2>⚡ Groq Chat</h2></header>
        <div id="chat"></div>
        <div id="input-area">
            <input type="text" id="in" placeholder="Type a message..." autocomplete="off">
            <button onclick="send()">Send</button>
        </div>
        <script>
            const chat = document.getElementById('chat');
            const input = document.getElementById('in');
            async function send() {
                const text = input.value;
                if(!text) return;
                chat.innerHTML += `<div class="msg user">${text}</div>`;
                input.value = '';
                chat.scrollTop = chat.scrollHeight;
                const res = await fetch('/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({message: text})
                });
                const data = await res.json();
                chat.innerHTML += `<div class="msg bot">${data.response}</div>`;
                chat.scrollTop = chat.scrollHeight;
            }
            input.addEventListener('keypress', (e) => { if(e.key === 'Enter') send(); });
        </script>
    </body>
    </html>
    """

@app.post("/chat")
async def chat(request: ChatRequest):
    if not client: return {"response": "No API Key"}
    model = config.MODEL_NAME
    cached = get_cached_response(request.message, model)
    if cached: return {"response": cached}
    try:
        completion = client.chat.completions.create(messages=[{"role": "user", "content": request.message}], model=model)
        res = completion.choices[0].message.content
        set_cached_response(request.message, model, res)
        return {"response": res}
    except Exception as e: return {"response": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
