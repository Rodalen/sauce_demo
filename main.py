from selenium import webdriver

from scraper import SauceDemoScraper
from xlsx import generate_xlsx


def main():
    with webdriver.Chrome() as driver:
        scraper = SauceDemoScraper(driver)
        items, summary = scraper.collect_data()
    generate_xlsx(items, summary)


if __name__ == "__main__":
    main()