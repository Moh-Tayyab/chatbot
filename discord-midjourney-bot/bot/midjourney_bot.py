import os
import time
import logging
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, WebDriverException, NoSuchElementException
from dotenv import load_dotenv
import requests

from bot.utils import wait_for_element, send_keys_to_element, click_element, wait_for_elements
from bot.image_processor import split_midjourney_grid

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class MidjourneyBot:
    def __init__(self, prompts_file="prompts.txt", downloads_folder="downloads"):
        """
        Initializes the MidjourneyBot with WebDriver and configurations.
        """
        self.discord_email = os.getenv("DISCORD_EMAIL")
        self.discord_password = os.getenv("DISCORD_PASSWORD")
        self.midjourney_channel_id = os.getenv("MIDJOURNEY_CHANNEL_ID")
        self.discord_server_id = os.getenv("DISCORD_SERVER_ID")
        self.chromium_profile_path = os.getenv("CHROMIUM_PROFILE_PATH")

        if not all([self.discord_email, self.discord_password, self.discord_server_id, self.midjourney_channel_id, self.chromium_profile_path]):
            logging.error("Missing one or more environment variables. Please check your .env file.")
            raise ValueError("Missing environment variables")

        self.prompts_file = prompts_file
        self.downloads_folder = downloads_folder
        self.driver = None
        self.base_url = "https://discord.com/login"
        # Construct the correct Discord channel URL based on whether it's a server channel or DM.
        # Assuming Midjourney is typically used in a server channel.
        self.midjourney_channel_url = f"https://discord.com/channels/{self.discord_server_id}/{self.midjourney_channel_id}"

        self._setup_driver()

    def _setup_driver(self):
        """
        Sets up the Selenium WebDriver for Chrome in headless mode.
        """
        chrome_options = Options()
        # chrome_options.add_argument("--headless")  # Run in headless mode
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--log-level=3") # Suppress logging
        chrome_options.add_argument(f"user-data-dir={self.chromium_profile_path}") # Use existing profile
        chrome_options.add_argument("--profile-directory=Default") # Specify profile directory

        # Disable infobars and extensions
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        # Set a custom download directory
        prefs = {"download.default_directory": os.path.abspath(self.downloads_folder)}
        chrome_options.add_experimental_option("prefs", prefs)

        try:
            # Assuming chromedriver is in PATH or specified
            self.driver = webdriver.Chrome(options=chrome_options)
            logging.info("WebDriver initialized successfully.")
        except WebDriverException as e:
            logging.error(f"Error initializing WebDriver: {e}")
            logging.error("Please ensure ChromeDriver is installed and in your system's PATH, or specify its location.")
            raise

    def _perform_discord_login(self):
        """
        Performs a fresh login to Discord using provided credentials.
        """
        logging.info("Attempting fresh login to Discord...")
        self.driver.get(self.base_url)
        time.sleep(5) # Give time for page to load

        email_field = wait_for_element(self.driver, By.NAME, "email")
        password_field = wait_for_element(self.driver, By.NAME, "password")

        if email_field and password_field:
            send_keys_to_element(self.driver, By.NAME, "email", self.discord_email)
            send_keys_to_element(self.driver, By.NAME, "password", self.discord_password + Keys.ENTER)
            time.sleep(10) # Wait for login to process

            # After login, try to navigate to the channel
            return self._navigate_to_midjourney_channel()
        else:
            logging.error("Could not find email or password fields on Discord login page for fresh login.")
            return False

    def _navigate_to_midjourney_channel(self):
        """
        Navigates to the specified Midjourney Discord channel and verifies access.
        """
        logging.info(f"Navigating to Midjourney channel: {self.midjourney_channel_url}")
        self.driver.get(self.midjourney_channel_url)
        time.sleep(5) # Give time for channel to load

        # Verify if we are in the correct channel by checking for the message input field
        if wait_for_element(self.driver, By.XPATH, "//div[contains(@class, 'chatContent')]//textarea[@aria-label='Message']", timeout=20):
            logging.info("Successfully navigated to Midjourney channel.")
            return True
        else:
            logging.warning("Failed to find message input in Midjourney channel. May not be logged in or channel ID is incorrect.")
            return False

    def _send_imagine_command(self, prompt):
        """
        Sends the /imagine command with the given prompt to the Discord channel.
        """
        logging.info(f"Sending /imagine command for prompt: {prompt}")
        message_input = wait_for_element(self.driver, By.CSS_SELECTOR, "div[role='textbox']")
        if message_input:
            message_input.send_keys("/imagine " + prompt)
            time.sleep(1) # Short delay for command to register
            message_input.send_keys(Keys.ENTER) # Confirm the /imagine command
            time.sleep(2) # Wait for the command suggestion to appear
            message_input.send_keys(Keys.ENTER) # Send the prompt
            logging.info("Prompt sent. Waiting for Midjourney to process...")
            return True
        else:
            logging.error("Could not find message input field to send prompt.")
            return False

    def _wait_for_image_generation(self, prompt, timeout=300):
        """
        Waits for Midjourney to generate the image based on the prompt.
        This is a complex step and requires robust element identification.
        It looks for the latest message from Midjourney bot that contains the prompt
        and has a 4-grid image.
        """
        logging.info(f"Waiting for image generation for prompt: '{prompt}'")
        start_time = time.time()
        last_message_count = 0

        while time.time() - start_time < timeout:
            # Find all messages in the chat
            messages = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'messageListItem')]")
            
            # Only process new messages
            if len(messages) > last_message_count:
                for i in range(last_message_count, len(messages)):
                    message = messages[i]
                    try:
                        # Check if it's a Midjourney bot message
                        author_element = message.find_element(By.XPATH, ".//span[contains(@class, 'username') and text()='Midjourney Bot']")
                        
                        # Check if the message contains the prompt (or a recognizable part of it)
                        # Midjourney often truncates prompts in the message, so a partial match is needed
                        message_text = message.text
                        if prompt.lower() in message_text.lower():
                            # Look for the image grid
                            image_elements = message.find_elements(By.XPATH, ".//img[contains(@src, 'cdn.discordapp.com') and contains(@src, 'attachments')]")
                            if image_elements:
                                # Check if it's a 4-grid image (heuristic: usually a single large image)
                                # This might need refinement based on actual Midjourney output structure
                                if len(image_elements) == 1 and image_elements[0].size['width'] > 500: # Assuming grid is large
                                    logging.info(f"Image grid found for prompt: '{prompt}'")
                                    return image_elements[0].get_attribute("src")
                    except NoSuchElementException:
                        # Not a Midjourney bot message or doesn't contain expected elements
                        pass
                last_message_count = len(messages) # Update last message count
            
            time.sleep(5) # Wait before checking for new messages again

        logging.error(f"Timeout waiting for image generation for prompt: '{prompt}'")
        return None

    def _download_image(self, image_url):
        """
        Downloads the image from the given URL to the downloads folder.
        Selenium doesn't directly support downloading, so we'll use requests.
        """
        if not image_url:
            return None

        filename = os.path.join(self.downloads_folder, f"midjourney_grid_{int(time.time())}.png")
        try:
            response = requests.get(image_url, stream=True)
            response.raise_for_status()
            with open(filename, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            logging.info(f"Downloaded image to: {filename}")
            return filename
        except requests.exceptions.RequestException as e:
            logging.error(f"Error downloading image {image_url}: {e}")
            return None

    def run_automation(self):
        """
        Main method to run the Midjourney automation process.
        """
        try:
            # First, try to navigate directly to the Midjourney channel (assumes user might be already logged in via profile)
            if not self._navigate_to_midjourney_channel():
                logging.info("Direct navigation to Midjourney channel failed. Attempting fresh login...")
                if not self._perform_discord_login():
                    logging.error("Bot failed to log in to Discord and navigate to channel. Exiting.")
                    return

            with open(self.prompts_file, 'r', encoding='utf-8') as f:
                prompts = [line.strip() for line in f if line.strip()]

            if not prompts:
                logging.warning("No prompts found in prompts.txt. Exiting.")
                return

            for prompt in prompts:
                logging.info(f"Processing prompt: {prompt}")
                if self._send_imagine_command(prompt):
                    image_url = self._wait_for_image_generation(prompt)
                    if image_url:
                        downloaded_path = self._download_image(image_url)
                        if downloaded_path:
                            logging.info(f"Splitting image: {downloaded_path}")
                            split_midjourney_grid(downloaded_path, self.downloads_folder)
                        else:
                            logging.warning(f"Could not download image for prompt: {prompt}")
                    else:
                        logging.warning(f"Could not get image URL for prompt: {prompt}")
                else:
                    logging.error(f"Failed to send imagine command for prompt: {prompt}")
                time.sleep(10) # Wait before next prompt to avoid rate limits

        except ValueError as ve:
            logging.error(f"Configuration error: {ve}")
        except Exception as e:
            logging.critical(f"An unhandled error occurred during automation: {e}", exc_info=True)
        finally:
            if self.driver:
                logging.info("Closing WebDriver.")
                self.driver.quit()
