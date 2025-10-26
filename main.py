import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains


selenium_url = os.getenv("SELENIUM_REMOTE_URL", "http://selenium:4444/wd/hub")

options = webdriver.ChromeOptions()
options.add_argument("--no-sandbox")
options.add_argument("--disable-gpu")

driver = webdriver.Remote(
    command_executor=selenium_url,
    options=options
)

wait = WebDriverWait(driver, 10)
driver.implicitly_wait(30)
driver.set_window_position(0, 0)
driver.set_window_size(1900, 1200)

params = {'behavior': 'allow', 'downloadPath': "/tmp/music"}
driver.execute_cdp_cmd('Page.setDownloadBehavior', params)


driver.get("https://ncs.io/music-search")
cookieButton = '//div[@id="cookiescript_accept"]'
wait.until(lambda driver: driver.find_element(By.XPATH, cookieButton))
driver.find_element(By.XPATH, cookieButton).click()

pagenum = 1
while True:
    try:
        driver.get('https://ncs.io/music-search?page='+str(pagenum))
        elements = driver.find_elements(By.XPATH, '/html/body/main/article[2]/div/table/tbody/tr[*]/td[8]/a/i')
        print(f"page: {pagenum}, element count: {len(elements)}")
        if elements == []: #This indicates that we are past the last page.
            break

        for element in elements:
            actions = ActionChains(driver)
            actions.move_to_element(element).perform()
            wait.until(EC.element_to_be_clickable(element))
            element.click()
            download_link = '/html/body/div[contains(@class, "panel") and contains(@class, "active")]/div[@class="inner"]/div/a'
            wait.until(EC.element_to_be_clickable((By.XPATH, download_link)))
            driver.find_element(By.XPATH, download_link).click()
            driver.find_element(By.XPATH, '//div[contains(@class, "panel") and contains(@class, "active")]/div/a[@class="panel-close"]').click()
    except Exception as error:
        print(error)
        break

    pagenum += 1

driver.quit()

print("Done")
