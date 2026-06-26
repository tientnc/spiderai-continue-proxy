from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import StreamingResponse
import uvicorn
import httpx
import json
import time

app = FastAPI()

SPIDER_API_URL = "https://spideraiapi.richmond.edu/v1/responses"

def format_sse_chunk(content: str, model: str, finish_reason: str = None) -> str:
    """Formats text into an OpenAI-compatible Server-Sent Event (SSE) chunk."""
    chunk = {
        "id": "chatcmpl-stream",
        "object": "chat.completion.chunk",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "delta": {"content": content} if content else {},
                "finish_reason": finish_reason
            }
        ]
    }
    return f"data: {json.dumps(chunk)}\n\n"

@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")
    
    messages = body.get("messages", [])
    model = body.get("model", "gpt-4.1")
    temperature = body.get("temperature", 1.0)
    stream_requested = body.get("stream", False)
    
    # 1. Translate standard "messages" list into a single "input" string
    prompt = ""
    for msg in messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        prompt += f"{role.capitalize()}: {content}\n"
    
    print("\n--- SENDING TO SPIDERAI ---")
    print(f"Prompt sent:\n{prompt.strip()}")
    print(f"Streaming requested by IDE: {stream_requested}")
    
    # 2. Prepare payload for SpiderAI (we call SpiderAI non-streaming to keep it simple)
    spider_payload = {
        "model": model,
        "input": prompt,
        "temperature": temperature,
        "stream": False 
    }
    
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(status_code=401, detail="Missing Authorization Header")
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": auth_header
    }
    
    # 3. Call SpiderAI
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(SPIDER_API_URL, json=spider_payload, headers=headers, timeout=60.0)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to reach SpiderAI: {str(e)}")
            
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
        spider_data = response.json()
    
    # 4. Extract text from SpiderAI's response
    try:
        assistant_text = spider_data["output"][0]["content"][0]["text"]
    except (KeyError, IndexError):
        assistant_text = "Error: Could not parse response from SpiderAI."
        
    print("\n--- RECEIVED FROM SPIDERAI ---")
    print(f"Response: {assistant_text}")
    print("-----------------------------\n")
    
    # 5. Handle streaming vs non-streaming response back to Continue
    if stream_requested:
        async def event_generator():
            # Send the main text content chunk
            yield format_sse_chunk(assistant_text, model)
            # Send the empty finish chunk to signal stop
            yield format_sse_chunk("", model, "stop")
            # Send the final OpenAI done signal
            yield "data: [DONE]\n\n"
            
        return StreamingResponse(event_generator(), media_type="text/event-stream")
    else:
        openai_response = {
            "id": spider_data.get("id", "chatcmpl-default"),
            "object": "chat.completion",
            "created": int(spider_data.get("created_at", 0)),
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": assistant_text
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": spider_data.get("usage", {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0
            })
        }
        return openai_response

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)