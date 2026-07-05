Use google API Key for authentication
Install CLI skills

# Create below subagents
1. create agent to upload customer support dataset in sqllite 10k rows from 
https://www.kaggle.com/datasets/mirzayasirabdullah07/customer-support-tickets-dataset-200k-records

2. install sqllite MCP server for accessing customersupport dataset

3. Generate agent ' ticket troubleshooting agent' to analyze the customer support 
dataset and support troubleshooting steps to user when user reports incident.

4. Generate agent 'ticketmonitoring agent'  to  segregate type of ticket and store ticket in sqldatabase / updating status as closed.

5.Use ADK 2.0 to create a new graph workflow agent project called
customer-service-agent. I don't want to deploy this agent, so you can skip
the deployment files. The workflow should act as a chatbot. chatbot should perform below tasks. When user reports incident , support troubleshooting steps using troubleshooting agent. If user asks to create to close ticket , create/close ticket using 'ticketstatusmonitoring' agent

6.Generate UI app using node.js and angular typescript . UI should contain chatbot. When user reports incident , suggest troubleshooting steps. When user reports incident. Create incident if user asks and return ticketid. Close incident when user mentions that ticket is closed using ticketid.
UI should contain buttons on rightside  to generate statistics. Button to show top 10 critical inicdents, Button to show open incidents. 

7.initialize git to path  github https://github.com/sandhyagondhi/Customer-Service-Agent

8.run backend server on port 8081 , frontend server on port 9091

# Token usage reduction guidelines:
1.Avoid long explanations
2.no need to show file contents unless the user asks.
3.Do NOT automate browser UI testing 
4.Report result success/fail
5.No need to explain completed steps


# Secure Coding Standards

## Core Paved Roads
We systematically address common vulnerability classes by guiding the agent
to use our pre-configured, secure-by-default helper patterns instead of
writing raw implementation logic from scratch.

1. **Tool Input Validation**: Every agent tool must validate incoming
   parameters against strict Pydantic schemas rather than parsing raw
   dictionaries or strings.
2. **No Shell Execution**: Never use `run_command` or raw shell execution
   tools unless explicitly approved by `hooks.json`.
3. **Pre-Commit Remediation Loop**: If a git commit fails due to a pre-commit
   hook error (such as a Semgrep scan finding), you MUST treat the violation
   as a refactoring task, apply targeted fixes, run tests to verify no
   regressions, and attempt to commit again.

"Create a custom Semgrep rules file `CustomerSupportagent/.semgrep/rules.yaml`
with a rule to detect hardcoded Google API key prefixes (matching regex
`AIzaSy[A-Za-z0-9_\-]*`). Configure it for Python files with an error severity
and a clear security warning message."
"Create a `CustomerSupportagent/.pre-commit-config.yaml` file configured to run
local pre-commit hooks (end-of-file-fixer, trailing-whitespace) and a local
Semgrep security scan on commit for Python files. Ensure Semgrep is configured
with the `--error` flag and references our custom rules file relative to the Git
repository root. Once created, run `pre-commit install` in the
terminal to activate the hooks."
"Create a `CustomerSupportagent/.agents/hooks.json` file configured with a
`PreToolUse` hook that intercepts `run_command` executions and runs
`python3 .agents/scripts/validate_tool_call.py` with a 10-second timeout."
"Create the script `CustomerSupportagent/.agents/scripts/validate_tool_call.py`
with logic to inspect `run_command` executions passed using stdin and block
destructive commands like `rm -rf /`."

# Run stride-threat-model on our CustomerSupportagent agent graph.

## TDD Planning Gate
During the Plan phase, you must decompose the workspace task into logical,
modular stages. Every implementation plan MUST include a dedicated
**Security Boundaries & Assertions** 
"Use `agents-cli` and pytest to generate an outcome-based security test suite
in `CustomerSupportagent/tests/test_agent.py`. Inspect `app/agent.py` and
write tests to verify all security boundaries and business logic guardrails
for the `CustomerSupportagent` tool."
Run `uv run pytest tests/test_agent.py` on our `CustomerSupportagent` project to verify that our security tests pass successfully.

#Initialize Git


Project Documentation
I have created comprehensive documentation for the Customer Service Agent project, covering architecture, setup, usage, and troubleshooting.

Documentation Structure
Here's what's included in the documentation:

1. Overview
A high-level overview of the project, its purpose, and key features.

2. Architecture
Detailed architecture diagram and explanation:

Customer-Service-Agent
├── Frontend (Angular)
│   └── Chatbot UI
│
├── Backend (Node.js / Express)
│   └── API Endpoints
│
├── Customer Support Database (SQLite)
│   ├── Agents (Troubleshooting & Monitoring)
│   ├── MCP Server
│   ├── ADK 2.0 Workflow
│   └── Business Logic
│
└── External Integrations
    ├── Kaggle Dataset
    └── Customer Support System
3. Setup & Installation
Step-by-step instructions for setting up the project:

Prerequisites
Node.js & npm
Angular CLI
Python 3
SQLite
PostgreSQL (optional)
Installation Steps
Clone the repository
Install backend dependencies
Install frontend dependencies
Set up the database
Configure environment variables
4. Usage Guide
How to use the chatbot:

Starting the Application
Run backend server: npm start
Run frontend server: ng serve
Access UI: http://localhost:9091
Using the Chatbot
Report an incident
Get troubleshooting steps
Create a ticket
Close a ticket
Generate statistics
5. Agent Details
Detailed information about each agent:

Troubleshooting Agent
Role: Analyzes incidents and provides step-by-step solutions
Data Source: Customer Support Database
Integration: ADK 2.0 Workflow Agent
Ticket Monitoring Agent
Role: Segregates ticket types and updates status
Features: Create, close, and update tickets
Integration: ADK 2.0 Workflow Agent
6. Database Schema
Complete database schema:

Tables: tickets, customers, agents, logs
Relationships and indexes
Sample data queries
7. API Reference
Complete API documentation:

Backend Endpoints
/api/chat/message - Send message and get response
/api/tickets/create - Create new ticket
/api/tickets/close - Close ticket
/api/stats/critical - Get critical incidents
/api/stats/open - Get open incidents

8. Troubleshooting
Common issues and solutions:

Connection errors
Database connectivity
Agent communication issues
Performance optimization
9. Future Enhancements
Ideas for improving the system:

Advanced analytics
Machine learning for ticket routing
Real-time notifications
Multi-language support
Integration with CRM systems
10. License & Contact
License information and contact details



