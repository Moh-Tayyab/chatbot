# WhatsApp AI Bot

This project is a sophisticated WhatsApp bot powered by AI. It leverages FastAPI for the web framework, UltraMsg for seamless integration with WhatsApp, and the `openai-agents` SDK to create specialized AI agents for various tasks.

## Description

The WhatsApp AI Bot is designed to be a versatile and intelligent assistant that can handle a variety of user queries directly within WhatsApp. It uses a modular agent-based architecture, allowing for easy extension and customization of its capabilities. Each agent is tailored for a specific purpose, such as tracking orders, scheduling appointments, or answering frequently asked questions.

## Features

- **Multi-Agent System**: Utilizes different AI agents for specialized tasks (e.g., order tracking, appointment scheduling, FAQ).
- **AI-Powered Responses**: Leverages `gpt-4o-mini` to generate intelligent and context-aware responses.
- **WhatsApp Integration**: Seamlessly sends and receives messages through the UltraMsg API.
- **Asynchronous Processing**: Built with FastAPI and `httpx` for high-performance, non-blocking I/O.
- **Easy Configuration**: Uses a `.env` file to manage all necessary API keys and credentials.
- **Extensible**: The agent-based architecture makes it easy to add new capabilities and agents.

## Technologies Used

- **Python 3.13+**
- **FastAPI**: For building the web server and API endpoints.
- **Uvicorn**: As the ASGI server for FastAPI.
- **`openai-agents`**: To create and manage the AI agents.
- **`python-dotenv`**: For managing environment variables.
- **`httpx`**: For making asynchronous API requests to the UltraMsg API.
- **`rich`**: For pretty-printing in the console.
- **UltraMsg**: As the WhatsApp API provider.

## Getting Started

Follow these instructions to get a local copy up and running.

### Prerequisites

- Python 3.13 or higher
- `uv` (or `pip`) package installer
- An [UltraMsg](https://ultramsg.com/) account with an active instance ID and token.
- An [OpenAI API key](https://platform.openai.com/api-keys).

### Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd whatsapp-bot
    ```

2.  **Install the dependencies:**
    ```bash
    uv pip install -r requirements.txt
    ```
    *(Note: If you don't have a `requirements.txt` file, you can create one from `pyproject.toml` or install the dependencies directly.)*

### Configuration

1.  Create a file named `.env` in the root directory of the project.

2.  Add the following environment variables to the `.env` file with your credentials:
    ```env
    ULTRAMSG_INSTANCE_ID="your_ultramsg_instance_id"
    ULTRAMSG_TOKEN="your_ultramsg_token"
    OPENAI_API_KEY="your_openai_api_key"
    WEBHOOK_URL="your_ngrok_or_public_url"
    PORT=8000
    ```

### Running the Application

1.  **Start the FastAPI server:**
    ```bash
    uvicorn main:app --host 0.0.0.0 --port 8000 --reload
    ```

2.  **Set up a webhook:**
    - Use a tool like [ngrok](https://ngrok.com/) to expose your local server to the internet.
    - Configure the webhook URL in your UltraMsg instance settings to point to `your_ngrok_or_public_url/webhook`.

## API Endpoints

- **`GET /`**: A simple endpoint to confirm that the bot is running.
- **`POST /webhook`**: The main endpoint for receiving incoming messages from UltraMsg.

## Project Structure

```
.
├── bot/
│   ├── __init__.py
│   ├── midjourney_bot.py   # Core logic for the AI agents
│   └── utils.py            # Utility for sending messages via UltraMsg
├── .env.example            # Example environment file
├── main.py                 # FastAPI application entry point
├── pyproject.toml          # Project metadata and dependencies
└── README.md
```

## How it Works

1.  **Incoming Message**: A user sends a message to the WhatsApp number associated with the UltraMsg instance.
2.  **Webhook Trigger**: UltraMsg forwards the message to the `/webhook` endpoint of the FastAPI application.
3.  **Message Processing**: The `ultramsg_webhook` function in `main.py` extracts the message text and chat ID.
4.  **Agent Selection**: The `MidjourneyBot` selects or creates the appropriate agent based on the message content or a specified `agent_type`.
5.  **AI Response Generation**: The selected agent uses `gpt-4o-mini` to generate a response.
6.  **Outgoing Message**: The generated response is sent back to the user's WhatsApp via the `send_ultramsg` function.

## Customization

You can easily customize the bot by:

- **Adding new agents**: Create new system prompts in the `system_prompts` dictionary in `bot/midjourney_bot.py` to handle new types of queries.
- **Changing the AI model**: Modify the `model` variable in `bot/midjourney_bot.py` to use a different OpenAI model.
- **Adding tools to agents**: The `Agent` class in the `openai-agents` SDK can be supplied with tools for more complex tasks, such as database lookups or calendar management.

## Contributing

Contributions are welcome! Please feel free to submit a pull request or open an issue for any bugs or feature requests.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
