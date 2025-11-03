import os
import sys
import logging
from bot.midjourney_bot import MidjourneyBot
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging for main.py
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def start_automation():
    """Starts the Midjourney automation process."""
    logging.info("Starting Midjourney automation...")
    try:
        bot = MidjourneyBot(
            prompts_file=os.path.join(os.path.dirname(__file__), "prompts.txt"),
            downloads_folder=os.path.join(os.path.dirname(__file__), "downloads")
        )
        bot.run_automation()
    except ValueError as e:
        logging.error(f"Configuration error: {e}")
    except Exception as e:
        logging.critical(f"An unexpected error occurred: {e}", exc_info=True)
    logging.info("Midjourney automation finished.")

def stop_automation():
    """Placeholder for stopping automation. In this single-run script, it just exits."""
    logging.info("Stopping automation. Exiting.")
    sys.exit(0)

def view_logs():
    """Displays recent logs. For a simple script, this means printing current console logs."""
    logging.info("Viewing logs (console output above).")
    print("\n--- End of current log view ---")

def main_menu():
    """Displays the main CLI menu and handles user input."""
    while True:
        print("\n--- Discord Midjourney Bot Menu ---")
        print("1. Start Automation")
        print("2. Stop Automation")
        print("3. View Logs")
        print("4. Exit")
        choice = input("Enter your choice: ")

        if choice == '1':
            start_automation()
        elif choice == '2':
            stop_automation()
        elif choice == '3':
            view_logs()
        elif choice == '4':
            logging.info("Exiting program.")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main_menu()
