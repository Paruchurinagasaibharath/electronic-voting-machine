# Electronic Voting Machine (Software Simulation)

## CODTECH IT Solutions Internship

| Internship Detail     | Information                        |
| --------------------- | ---------------------------------- |
| **Name**              | Paruchuri Naga Sai Bharath         |
| **Internship ID**     | CITS8174                           |
| **Company**           | CODTECH IT Solutions               |
| **Task**              | Task 3 - Electronic Voting Machine |
| **Duration**          | 8 Weeks                            |
| **Internship Period** | 05 August 2026 - 30 September 2026 |

---

## Project Overview

This project is developed as part of my **CODTECH IT Solutions Internship**.

It is a software-only **Electronic Voting Machine (EVM) simulation** built using Flask and SQLite. The application reproduces important concepts of a real EVM, including voter registration, candidate management, one vote per registered voter, secret ballots, election control, and sealed results.

The project demonstrates how these election-related operations can be implemented and managed through a web-based software simulation without requiring physical EVM hardware.

---

## Features

* **Voter Registration** - Admin can pre-register eligible voters with a unique Voter ID, simulating the process of issuing a voter card or biometric enrollment.
* **Candidate Management** - Admin can add candidates along with their names and political parties.
* **Election Control** - Admin can open and close the election. Voting and results are controlled based on the election state.
* **ID Verification + One Vote per Voter** - A voter's ID is verified before accessing the ballot, and the system prevents a voter from voting more than once.
* **Secret Ballot** - The audit log records that a voter has voted along with a timestamp, but does not record which candidate was selected.
* **Sealed Results** - Results remain unavailable while the election is open. Final vote tallies and the winner are displayed only after the admin closes the election.

---

## Tech Stack

* **Python 3**
* **Flask**
* **SQLite**
* HTML/CSS

---

## Project Structure

```text
task-3-electronic-voting-machine/
|-- app.py                  # Flask application
|-- requirements.txt        # Python dependencies
|-- test_app.py             # Application tests
|-- .gitignore              # Git ignored files
|-- README.md               # Project documentation
|-- static/
|   `-- style.css           # Application styling
`-- templates/
    |-- base.html           # Base template
    |-- index.html          # Dashboard
    |-- admin.html          # Candidates, voters and election control
    |-- vote.html           # Voter verification and ballot
    `-- results.html        # Results displayed after election closes
```

---

## Setup & Run

### 1. Create a virtual environment

```bash
python -m venv venv
```

### 2. Activate the virtual environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux/macOS:**

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

### 5. Open the application

Open:

```text
http://127.0.0.1:5000
```

---

## Demo Flow

1. Go to **Admin**.
2. Add at least two candidates.
3. Register a few voters using unique Voter IDs.
4. Click **Open Election**.
5. Go to **Vote**.
6. Enter a registered Voter ID and complete verification.
7. Select a candidate and cast the vote.
8. Try voting again with the same Voter ID - the system should reject the second attempt.
9. Return to **Admin** and click **Close Election**.
10. Go to **Results** to view the final vote tally and winning candidate.

---

## How It Simulates Real EVM Behavior

| Real EVM                                                | This Software Simulation                                                |
| ------------------------------------------------------- | ----------------------------------------------------------------------- |
| Voter ID card / biometric verification at polling booth | Voter ID lookup against the `voters` table                              |
| One vote per voter enforced by hardware                 | `has_voted` flag checked before every vote                              |
| Results remain sealed until polling closes              | `/results` is blocked while `election_state.is_open = 1`                |
| Ballot secrecy                                          | Audit log stores voter ID and timestamp, but not the selected candidate |
| Election control by polling officials                   | Admin interface controls opening and closing of the election            |

---

## Security and Privacy Concepts Demonstrated

This simulation demonstrates several important concepts related to electronic voting systems:

* **Voter authentication** through unique Voter IDs
* **Duplicate vote prevention**
* **Election state management**
* **Ballot secrecy**
* **Controlled access to election results**
* **Audit logging**
* **Separation of voter activity from candidate selection**

> **Note:** This is an educational software simulation and is not intended for use as a production electronic voting system.

---

## Possible Extensions

The project can be extended by:

* Hashing or encrypting voter IDs at rest instead of storing them in plaintext.
* Adding a live turnout percentage without revealing candidate vote splits.
* Exporting final results as a digitally signed PDF certificate.
* Adding support for multiple constituencies.
* Implementing stronger authentication for administrators.
* Adding database backup and recovery mechanisms.
* Adding cryptographic verification of election results.

---

## Learning Outcomes

Through this project, I gained practical experience in:

* Flask web application development
* SQLite database integration
* CRUD operations
* Voter authentication and validation
* Election state management
* Secret-ballot concepts
* Database-driven application design
* Software simulation of electronic voting systems
* Python project organization and testing

---

## Internship Acknowledgement

This project was completed as **Task 3 of my CODTECH IT Solutions Internship**.

| Internship Detail       | Information                        |
| ----------------------- | ---------------------------------- |
| **Intern**              | Paruchuri Naga Sai Bharath         |
| **Internship ID**       | CITS8174                           |
| **Internship Duration** | 8 Weeks                            |
| **Internship Period**   | 05 August 2026 - 30 September 2026 |

The project provided practical experience in developing a software simulation of an electronic voting system while exploring concepts such as voter verification, one-vote enforcement, ballot secrecy, election control, and secure result management.

---

## License

MIT License - free to use for academic and internship purposes.
