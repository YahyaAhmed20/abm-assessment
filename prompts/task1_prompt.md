# Task 1 – AI Prompt

The following prompt was used to assist in designing the automation script.

---

## Prompt

Create a Python automation script using Playwright (async API) that performs the following tasks:

1. Navigate to the page:
   https://cd.captchaaiplus.com/turnstile.html

2. Detect the Cloudflare Turnstile CAPTCHA widget.

3. Simulate realistic human interaction such as:

* mouse movements
* random delays
* page interaction

4. Wait for the automatic verification process to complete.

5. Extract the Turnstile token from:

* the DOM
* the iframe
* or intercepted network responses.

6. Retry the process **10 times**.

7. Calculate and print the final **success rate**.

8. Ensure the success rate is at least **60%**.

9. Run the browser in both:

* headless mode
* non-headless mode

10. Record browser sessions to video files.

11. Save extracted tokens to text files.

12. Generate a final report summarizing all attempts.

The script should be written using:

* Python
* Playwright async API
* asyncio
* proper logging and error handling.
