from fastapi import FastAPI, Request, HTTPException
from dotenv import load_dotenv
import os
import uvicorn
from bot.midjourney_bot import MidjourneyBot
from bot.utils import send_ultramsg

load_dotenv()

app = FastAPI()

ULTRAMSG_INSTANCE_ID = os.getenv("ULTRAMSG_INSTANCE_ID")
ULTRAMSG_TOKEN = os.getenv("ULTRAMSG_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")
PORT = int(os.getenv("PORT", 8000))

# Initialize the MidjourneyBot
midjourney_bot = MidjourneyBot()

@app.get("/")
async def root():
    return {"message": "WhatsApp Bot is running!"}

@app.post("/webhook")
async def ultramsg_webhook(request: Request):
    try:
        data = await request.json()
        print("Received webhook data:", data)

        # Extract relevant information from the UltraMsg webhook
        # This structure might vary based on UltraMsg's actual payload
        message_text = data.get("data", {}).get("body")
        chat_id = data.get("data", {}).get("from") # Or 'chatId' depending on UltraMsg payload

        if message_text and chat_id:
            # Generate AI response
            ai_response = await midjourney_bot.generate_response(message_text)

            # Send the AI response back to WhatsApp
            await send_ultramsg(chat_id, ai_response)

            return {"status": "success", "message": "Message processed and response sent."}
        else:
            return {"status": "ignored", "message": "No message text or chat ID found."}

    except Exception as e:
        print(f"Error processing webhook: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT)