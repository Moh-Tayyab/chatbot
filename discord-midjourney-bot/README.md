# Discord Midjourney Bot

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Automate your Midjourney image generation workflow directly from Discord! This bot streamlines the process of sending prompts, downloading 4-grid images, and splitting them into individual high-quality images.

This bot automates the process of generating images using Midjourney on Discord via browser automation. It reads prompts from a text file, sends them to Midjourney, waits for the images to be generated, downloads the 4-grid image, and then splits it into four individual images.

## Features

*   Reads prompts from `prompts.txt`.
*   Automates Discord login and navigation.
*   Sends `/imagine` commands to Midjourney.
*   Downloads generated images.
*   Splits 4-grid images into individual images.
*   Runs silently in headless browser mode.
*   Configurable via environment variables.
*   Includes retry logic and basic error handling.

## Setup

### 1. Clone the repository

```bash
git clone <repository_url>
cd discord-midjourney-bot
```

### 2. Install Dependencies

Make sure you have Python 3.8+ installed.

```bash
pip install -r requirements.txt
```

### 3. Environment Variables

Create a `.env` file in the root directory of the project, based on `.env.example`.

```
DISCORD_EMAIL=your_discord_email@example.com
DISCORD_PASSWORD=your_discord_password
MIDJOURNEY_CHANNEL_ID=your_midjourney_channel_id
CHROMIUM_PROFILE_PATH=C:\Users\YourUser\AppData\Local\Google\Chrome\User Data\Default # Example for Windows
```

*   **`DISCORD_EMAIL`**: Your Discord account email.
*   **`DISCORD_PASSWORD`**: Your Discord account password.
*   **`MIDJOURNEY_CHANNEL_ID`**: The ID of the Discord channel where you interact with Midjourney. To get this, enable Developer Mode in Discord (User Settings -> Advanced -> Developer Mode), then right-click on the channel and select "Copy ID".
*   **`CHROMIUM_PROFILE_PATH`**: The absolute path to your Chromium/Chrome user profile. This is crucial for maintaining your login session and avoiding repeated logins.
    *   **Windows**: `C:\Users\YourUser\AppData\Local\Google\Chrome\User Data\Default` (replace `YourUser` with your actual Windows username)
    *   **macOS**: `~/Library/Application Support/Google/Chrome/Default`
    *   **Linux**: `~/.config/google-chrome/Default`
    *   **Important**: Ensure the path points to the `Default` profile or whichever profile you use for Discord.

### 4. Add Prompts

Edit `prompts.txt` and add your desired image prompts, one prompt per line.

```
a futuristic city, neon lights, cyberpunk style
a serene forest, misty morning, digital painting
a majestic dragon, flying over mountains, fantasy art
```

## Usage

Run the bot from the command line:

```bash
python main.py
```

The bot will present a simple CLI menu:

1.  **Start Automation**: Begins processing prompts from `prompts.txt`.
2.  **Stop Automation**: Gracefully shuts down the bot.
3.  **View Logs**: Displays recent bot activity.

## Project Structure

```
discord-midjourney-bot/
├── .env.
├── README.md
├── requirements.txt
├── main.py
├── bot/
│   ├── __init__.py
│   ├── midjourney_bot.py
│   ├── utils.py
│   └── image_processor.py
├── prompts.txt
└── downloads/
    └── # Generated images will be saved here
```

## Error Handling and Logging

The bot includes basic error handling and logs its activities to the console. For more detailed logging, you can modify the `logging` configuration in `main.py`.

## Troubleshooting

*   **Bot not responding**: Ensure all environment variables are correctly set and your Discord account is logged in.
*   **Image download issues**: Check your `CHROMIUM_PROFILE_PATH` to ensure it points to a valid Chrome/Chromium profile with Discord logged in.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request or open an Issue.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

Use this bot responsibly and in accordance with Discord's and Midjourney's terms of service. Automated interactions can sometimes lead to account flags or bans if misused.
