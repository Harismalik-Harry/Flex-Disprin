import time
import sys
from playwright.sync_api import sync_playwright

def main(username, password, extension_path):
    with sync_playwright() as p:
        # launch chromium browser with nopecha extension
        browser = p.chromium.launch_persistent_context(
            user_data_dir="./userdata",
            headless=False,
            args=[
                f"--disable-extensions-except={extension_path}",
                f"--load-extension={extension_path}"
            ],
        )

        # open new tab and go to login page
        page = browser.new_page()
        page.goto("https://flexstudent.nu.edu.pk/Login")
        # fill username and password fields
        page.fill("input[name='username']", username)
        page.fill("input[name='password']", password)

        # wait until captcha is solved
        page.wait_for_function(
            """() => {
                const el = document.getElementById("g-recaptcha-response");
                return el && el.value.trim().length > 0;
            }""",
            timeout=60000
        )

        # click login button
        page.click("button#m_login_signin_submit")

        # navigate to course registration page
        page.click("text=Course Registration")

        # keep checking seat availability for 5 minutes
        start_time = time.time()
        max_duration = 5 * 60

        while True:
            if time.time() - start_time > max_duration:
                print("timeout no seat found in 5 minutes")
                break

            devops_row = page.locator("tr:has-text('Applied DevOps')")
            checkbox = devops_row.locator("input.RegisterChkbox")

            if checkbox.count() > 0:
                print("seat found registering applied devops")
                checkbox.first.click()
                page.click("button#submit")
                try:
                    page.wait_for_selector(".loading-spinner", state="detached", timeout=60000)
                    print("registration submitted successfully")
                except:
                    print("submitted but loading did not finish in 1 minute")
                break
            else:
                print("no seat yet refreshing in 5s")
                page.reload()
                time.sleep(5)

        page.wait_for_timeout(5000)

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("usage python bot.py <username> <password> <extension_path>")
        sys.exit(1)

    main(sys.argv[1], sys.argv[2], sys.argv[3])
