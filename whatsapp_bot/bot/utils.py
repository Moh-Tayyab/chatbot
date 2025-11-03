import os
import httpx

async def send_ultramsg(chat_id: str, text: str):
    instance_id = os.getenv("ULTRAMSG_INSTANCE_ID")
    token = os.getenv("ULTRAMSG_TOKEN")

    if not instance_id or not token:
        print("ULTRAMSG_INSTANCE_ID or ULTRAMSG_TOKEN not set.")
        return

    url = f"https://api.ultramsg.com/{instance_id}/messages/chat"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {
        "token": token,
        "to": chat_id,
        "body": text
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, headers=headers, data=data)
            response.raise_for_status()  # Raise an exception for HTTP errors
            print(f"Message sent successfully to {chat_id}: {response.json()}")
        except httpx.HTTPStatusError as e:
            print(f"Error sending message to {chat_id}: {e.response.status_code} - {e.response.text}")
        except httpx.RequestError as e:
            print(f"Request error sending message to {chat_id}: {e}")
