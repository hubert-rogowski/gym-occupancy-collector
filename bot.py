from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

class Bot:
    def __init__(self,URL):
        self.url=URL
        self.driver = None
    def define_driver(self):
        options=webdriver.ChromeOptions()

        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")            
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        self.driver = webdriver.Chrome(options=options)
    def load_gym_website(self):
        self.define_driver()
        self.driver.get(self.url)
    def select_login_button(self):
        time.sleep(5)
        wait = WebDriverWait(self.driver, 10)
        try: 
            login = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'a.login-btn'))
            )
            login.click()
            #self.driver.implicitly_wait(3)
        finally:
            pass
    def gym_login(self,login,password):
        time.sleep(5)
        wait = WebDriverWait(self.driver, 10)
        try: 
            login_text = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'input[id="Login"]'))
            )
            password_text = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'input[id="Password"]'))
            )
            login_btn=wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'input[id="SubmitCredentials"]'))
            )
            login_text.send_keys(login)
            password_text.send_keys(password)
            #self.driver.implicitly_wait(3)
            login_btn.click()
            #self.driver.implicitly_wait(3)
        finally:
            pass
    def check_how_many_members(self):
        time.sleep(5)
        wait = WebDriverWait(self.driver, 10)
        try: 
            tab_current_members = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'a[id="menu-members-inside-club"]'))
            )
            tab_current_members.click()
            #self.driver.implicitly_wait(3)
            tab_current_members = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'span[id="usersIn"]'))
            )
            return tab_current_members.text
        finally:
            pass
    def close_driver(self):
        if(self.driver!=None):
            self.driver.quit()
            self.driver=None
