# ABM Egypt – Automation & Crawling Assessment

This repository contains my implementation of the **Python Developer (Automation & Crawling) assessment** for **ABM Egypt**.

The assessment evaluates automation, browser control, network interception, scraping techniques, and system architecture design using Python.

---

# Project Structure

abm-automation-assessment/

task1_automation/
task1.py
videos/

task2_interception/
task2.py
output/

task3_scraping/
task3_fixed.py
output/

system_design/
architecture.png
explanation.md

prompts/
task1_prompt.md
task2_prompt.md
task3_prompt.md


---

# Technologies Used

- Python 3.11
- Playwright
- AsyncIO
- JSON Processing
- Base64 Encoding
- Browser Automation
- Network Interception

---

# Task 1 – Automation (Stealth)

## Objective

Automate the verification process of **Cloudflare Turnstile CAPTCHA** using Python Playwright and measure the success rate across multiple attempts.

The required success rate is **at least 60% over 10 attempts**.

---

## Approach

The script performs the following steps:

1. Launch Chromium using Playwright
2. Navigate to the Turnstile test page
3. Simulate human-like behavior (mouse movement and delays)
4. Wait for CAPTCHA verification
5. Submit the form
6. Extract the Turnstile verification token
7. Repeat the process **10 times**
8. Calculate the final success rate

Stealth techniques used:

- Removing the `navigator.webdriver` flag
- Browser fingerprint adjustments
- Simulated mouse movements
- Randomized delays

---

## Output

```

videos/

latest\_token.txt
token\_attempt\_X.txt
final\_report.txt

```

The final report includes:

- Total attempts
- Successful attempts
- Failed attempts
- Final success rate

---

# Task 2 – Network Interception

## Objective

Intercept and block the Cloudflare Turnstile CAPTCHA script while capturing its configuration parameters and injecting a previously captured token.

---

## Approach

The script uses Playwright request routing to intercept network requests and detect Turnstile resources.

Steps:

1. Open the test page
2. Intercept the Turnstile JavaScript (`api.js`)
3. Prevent CAPTCHA from loading
4. Capture configuration parameters:

   - sitekey
   - action
   - cdata
   - pagedata

5. Load a valid token generated in Task 1
6. Inject the token into the page
7. Submit the form
8. Verify that the success message appears

---

## Output Files

```

task2\_interception/output/

captured\_details.json
result.json
final\_state.png

```

A video demonstration is also included showing:

- CAPTCHA interception
- Token injection
- Successful verification

---

# Task 3 – DOM Scraping

## Objective

Extract CAPTCHA tile images and visible instructions from the webpage.

---

## Approach

1. Load the CAPTCHA challenge page
2. Analyze the DOM using JavaScript evaluation
3. Detect potential image regions
4. Capture screenshots of detected areas
5. Convert screenshots to Base64 format
6. Extract visible instruction texts

Due to the use of **Canvas-based rendering**, traditional DOM scraping cannot access individual tiles directly.  
The script therefore uses **region detection and screenshot clipping** to approximate image extraction.

---

## Output Files

```

task3\_scraping/output/

allimages.json
visible\_images\_only.json
visible\_texts.json
visible\_texts.txt
full\_page\_debug.png

```

---

# Task 4 – System Architecture

The repository also includes a scalable system architecture design for distributed automation and crawling.

### Components

- **RabbitMQ** for task distribution
- **Worker nodes** with horizontal scaling
- **SQL database** for persistent storage
- **Monitoring stack**

### Monitoring Capabilities

- System health monitoring
- Worker load tracking
- Error logging
- Failover and recovery mechanisms

The architecture diagram is located in:

```

system\_design/

```

---

# Installation

Install dependencies:

```bash
pip install playwright
playwright install


Run the scripts:
python task1_automation/task1.py
python task2_interception/task2.py
python task3_scraping/task3_fixed.py



# Task 4 – Kubernetes Deployment & Monitoring

### Objective
Deploy and monitor browser-worker pods using Kubernetes with scaling and alerting.

### Components
- Deployment (`browser-worker.yaml`) with 3 replicas
- Liveness & Readiness probes
- Horizontal Pod Autoscaler (`hpa.yaml`) based on CPU & memory
- Prometheus alerts (`alerts.yaml`) for:
  - WorkerDown
  - HighQueueDepth
  - HighErrorRate
- Secrets for sensitive configuration (e.g., RabbitMQ URL)

### Folder Structure


kubernetes/
├── alerts.yaml
├── browser-worker.yaml
└── hpa.yaml


### Commands
```bash
kubectl apply -f kubernetes/browser-worker.yaml
kubectl apply -f kubernetes/hpa.yaml
kubectl apply -f kubernetes/alerts.yaml


Expected Outcome

Pods auto-scale based on usage.

Alerts notify of worker issues or high load.

Secure and resilient environment for browser workers.

