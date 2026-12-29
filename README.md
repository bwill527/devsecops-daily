# DevSecOps Daily

[![DevSecOps CI Pipeline](https://github.com/bwill527/devsecops-daily/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/bwill527/devsecops-daily/actions/workflows/ci.yml)

## Project Overview

DevSecOps Daily is a Python-based Windows desktop application
designed to reinforce cybersecurity, software quality engineering,
and DevSecOps knowledge through daily interactive study reminders.

## Features

- Draggable, always-on-top desktop bubble
- Five rotating cybersecurity study topics
- Configurable daily reminders
- Automatic topic rotation
- Color-coded study topics
- Persistent study progress tracking
- Interactive progress dashboard
- Custom settings and navigation menu

## Study Topics

1. OWASP Top 10
2. Understanding vulnerabilities and prevention
3. DevSecOps tools
4. DevSecOps lifecycle
5. Security testing methods

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Tkinter | Desktop graphical interface |
| JSON | Local data storage |
| Pytest | Automated unit testing |
| Bandit | Static application security testing |
| pip-audit | Software composition analysis |
| Git | Version control |
| GitHub Actions | Continuous integration |
| YAML | Pipeline configuration |

## Software Quality and Security

The project uses an automated CI pipeline that performs:

- Automated unit testing
- Static application security testing (SAST)
- Software composition analysis (SCA)
- Dependency installation and validation

Initial verified results:

- 20 automated tests passed
- No Bandit security findings
- No known dependency vulnerabilities reported

These results reflect the scans performed and do not
guarantee that the application is free of vulnerabilities.

## Installation

Requires Windows and Python 3.14 with Tkinter.

Clone the repository:

```powershell
git clone https://github.com/bwill527/devsecops-daily.git
cd devsecops-daily
```

Run the application:

```powershell
python app.py
```

## Development and Testing

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest -v
bandit app.py rotation.py progress.py
python -m pip_audit
```
## Application Screenshots

### Interactive Study Window
![Study Window](screenshots/study-window.png)

### Application Settings
![Settings](screenshots/study-window1.png)

### Study Progress Dashboard
![Study Progress](screenshots/study-progress.png)

### Automated DevSecOps CI Pipeline
![CI Pipeline](screenshots/ci-pipeline.png)

## Career Development

This project demonstrates my practical experience in Python
development, software quality engineering, secure coding,
automated testing, and DevSecOps pipeline integration.

## Author

Brandon Williams

Bachelor of Applied Technology in Software Development

Dallas College

Career Focus: DevSecOps Engineering and Software Quality Engineering