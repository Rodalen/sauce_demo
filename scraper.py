import time
from random import randint

from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class SauceDemoScraper:
    URL = "https://www.saucedemo.com/"

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 5)
        self.saved_items = []
        self.checkout_summary = {}

    def _login(self):
        username = self.wait.until(
            EC.presence_of_element_located((By.ID, "login_credentials"))
        ).text.split("\n")[1]

        password = self.wait.until(
            EC.presence_of_element_located((By.CLASS_NAME, "login_password"))
        ).text.split("\n")[-1]

        self.driver.find_element(By.ID, "user-name").send_keys(username)
        self.driver.find_element(By.ID, "password").send_keys(password)
        self.driver.find_element(By.ID, "login-button").click()

        self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, "inventory_item")))

    @staticmethod
    def _extract_item_data(item):
        return {
            "name": item.find_element(By.CLASS_NAME, "inventory_item_name").text,
            "description": item.find_element(By.CLASS_NAME, "inventory_item_desc").text,
            "price": item.find_element(By.CLASS_NAME, "inventory_item_price").text,
        }

    def _add_to_cart(self, name):
        cart_button_id = f"add-to-cart-{name.lower().replace(' ' , '-')}"
        self.driver.find_element(By.ID, cart_button_id).click()

    def _add_items_to_cart(self):
        items = self.driver.find_elements(By.CLASS_NAME, "inventory_item")

        for item in items:
            if not randint(0, 1):
                continue

            item_data = self._extract_item_data(item)
            self._add_to_cart(item_data["name"])
            self.saved_items.append(item_data)

    def _go_to_cart(self):
        self.driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
        self.wait.until(EC.presence_of_element_located((By.ID, "checkout")))

    def _remove_random_item(self):
        if not self.saved_items:
            raise ValueError("No saved items")
        item = self.saved_items.pop(randint(0, len(self.saved_items) - 1))
        remove_id = f"remove-{item['name'].lower().replace(" ", "-")}"
        self.driver.find_element(By.ID, remove_id).click()

    def _enter_checkout_info(self):
        self.driver.find_element(By.ID, "checkout").click()
        self.wait.until(EC.presence_of_element_located((By.ID, "first-name")))

        self.driver.find_element(By.ID, "first-name").send_keys("Ivan")
        self.driver.find_element(By.ID, "last-name").send_keys("Ivanov")
        self.driver.find_element(By.ID, "postal-code").send_keys("1")
        self.driver.find_element(By.ID, "continue").click()

        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-test="payment-info-value"]')))

    def _get_checkout_summary(self):
        return {
            "payment": self.driver.find_element(By.CSS_SELECTOR, '[data-test="payment-info-value"]').text,
            "shipping": self.driver.find_element(By.CSS_SELECTOR, '[data-test="shipping-info-value"]').text,
            "tax": self.driver.find_element(By.CSS_SELECTOR, '[data-test="tax-label"]').text.split(" ")[-1],
            "total": self.driver.find_element(By.CSS_SELECTOR, '[data-test="total-label"]').text.split(" ")[-1],
        }

    def _complete_checkout(self):
        self._go_to_cart()
        self._remove_random_item()
        self._enter_checkout_info()
        return self._get_checkout_summary()

    def _finish_checkout(self):
        self.driver.find_element(By.ID, "finish").click()
        self.wait.until(EC.presence_of_element_located((By.ID, "generate-pdf-order")))
        self.driver.find_element(By.ID, "generate-pdf-order").click()
        time.sleep(1)

    def collect_data(self):
        self.driver.get(self.URL)
        self._login()
        self._add_items_to_cart()
        self.checkout_summary = self._complete_checkout()
        self._finish_checkout()
        return self.saved_items, self.checkout_summary