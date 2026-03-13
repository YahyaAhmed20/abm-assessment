# Task 2 – AI Prompt

The following prompt was used to assist in designing the network interception and token injection automation.

---

## Prompt

Create a Python automation script using Playwright (async API) that performs the following tasks:

1. Navigate to the page:
   https://cd.captchaaiplus.com/turnstile.html

2. Intercept and block all requests related to Cloudflare Turnstile before the widget loads.

3. Capture Turnstile configuration parameters from the intercepted requests, including:

* sitekey
* action
* cdata
* pagedata
* rdomain

4. Prevent the Turnstile challenge from rendering on the page.

5. Extract any visible configuration values from the DOM if available.

6. Load a valid Turnstile token captured from a previous automation task.

7. Inject the token into the page by creating or updating the hidden field:

cf-turnstile-response

8. Simulate the Turnstile verification callback if necessary.

9. Submit the form after token injection.

10. Verify that the page displays a success message such as:

"Success! Verified"

11. Save captured parameters and results into JSON files.

12. Record the browser session to video to demonstrate that the captcha never loads and that verification succeeds after token injection.

The script should use:

* Python
* Playwright async API
* asyncio
* request interception
* DOM manipulation
* structured logging
* JSON output files.
