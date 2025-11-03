import logging
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def wait_for_element(driver, by, value, timeout=30):
    """
    Waits for a web element to be present and visible on the page.
    Args:
        driver: The Selenium WebDriver instance.
        by: The By strategy (e.g., By.ID, By.XPATH).
        value: The value of the locator.
        timeout: Maximum time to wait in seconds.
    Returns:
        The web element if found, None otherwise.
    """
    try:
        element = WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )
        logging.info(f"Element found: {by}={value}")
        return element
    except TimeoutException:
        logging.error(f"Timeout waiting for element: {by}={value}")
        return None
    except NoSuchElementException:
        logging.error(f"No such element: {by}={value}")
        return None

def wait_for_elements(driver, by, value, timeout=30):
    """
    Waits for multiple web elements to be present and visible on the page.
    Args:
        driver: The Selenium WebDriver instance.
        by: The By strategy (e.g., By.ID, By.XPATH).
        value: The value of the locator.
        timeout: Maximum time to wait in seconds.
    Returns:
        A list of web elements if found, empty list otherwise.
    """
    try:
        elements = WebDriverWait(driver, timeout).until(
            EC.presence_of_all_elements_located((by, value))
        )
        logging.info(f"Elements found: {by}={value} - Count: {len(elements)}")
        return elements
    except TimeoutException:
        logging.error(f"Timeout waiting for elements: {by}={value}")
        return []
    except NoSuchElementException:
        logging.error(f"No such elements: {by}={value}")
        return []

def click_element(driver, by, value, timeout=30):
    """
    Waits for an element to be clickable and then clicks it.
    Args:
        driver: The Selenium WebDriver instance.
        by: The By strategy.
        value: The locator value.
        timeout: Maximum time to wait.
    Returns:
        True if clicked, False otherwise.
    """
    try:
        element = WebDriverWait(driver, timeout).until(
            EC.element_to_be_clickable((by, value))
        )
        element.click()
        logging.info(f"Clicked element: {by}={value}")
        return True
    except TimeoutException:
        logging.error(f"Timeout waiting for element to be clickable: {by}={value}")
        return False
    except NoSuchElementException:
        logging.error(f"No such element to click: {by}={value}")
        return False
    except Exception as e:
        logging.error(f"Error clicking element {by}={value}: {e}")
        return False

def send_keys_to_element(driver, by, value, keys, timeout=30):
    """
    Waits for an element to be visible and then sends keys to it.
    Args:
        driver: The Selenium WebDriver instance.
        by: The By strategy.
        value: The locator value.
        keys: The keys to send.
        timeout: Maximum time to wait.
    Returns:
        True if keys sent, False otherwise.
    """
    try:
        element = WebDriverWait(driver, timeout).until(
            EC.visibility_of_element_located((by, value))
        )
        element.send_keys(keys)
        logging.info(f"Sent keys to element: {by}={value}")
        return True
    except TimeoutException:
        logging.error(f"Timeout waiting for element to be visible: {by}={value}")
        return False
    except NoSuchElementException:
        logging.error(f"No such element to send keys to: {by}={value}")
        return False
    except Exception as e:
        logging.error(f"Error sending keys to element {by}={value}: {e}")
        return False
