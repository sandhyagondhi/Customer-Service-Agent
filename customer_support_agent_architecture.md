# Customer Support Agent - System Architecture & Project Description

This document provides a comprehensive architectural overview and project description for the **Customer Support Agent** system. The system integrates a modern web interface, a robust agent runner backend, and an intelligent multi-agent routing workflow to assist customer support representatives in managing, troubleshooting, and tracking support incidents.

---

## 1. System Overview

The Customer Support Agent is an AI-powered assistant designed to automate and streamline incident troubleshooting and ticket lifecycle management. It is built as a three-tier web application consisting of:
1. **An Angular Frontend (Workspace UI)**: Provides an interactive chat workspace and a real-time dashboard displaying key support statistics (e.g., critical and open incidents).
2. **A FastAPI Backend (Agent Runner & API)**: Serves as the web server hosting both the REST API for dashboard queries and the Google Agent Development Kit (ADK) agent execution endpoints.
3. **An Agentic Graph Workflow (ADK & Gemini 2.5 Flash)**: Executes the routing, troubleshooting, and ticket-management logic utilizing a local SQLite Model Context Protocol (MCP) server.

---

## 2. Architectural Design

The overall architecture separates user interaction, business logic orchestration, agent reasoning, and database operations. Below is a high-level system diagram illustrating how these components interact:

```mermaid
graph TD
    %% Frontend Tier
    subgraph Frontend [Angular Client - Port 9091]
        UI[Workspace UI / Chat Area]
        Dash[Dashboard Statistics Panel]
    end

    %% Backend Tier
    subgraph Backend [FastAPI Server - Port 8081]
        API[REST / API Endpoints]
        ADKRunner[ADK Application Runner]
    end

    %% Agentic Workflow Tier
    subgraph Agentic [Agent Workflow - ADK & Gemini]
        Router[Router Node]
        TroubleAgent[Troubleshooting Agent]
        MonitorAgent[Ticket Status Monitoring Agent]
    end

    %% Tools and Database Tier
    subgraph ToolsAndDB [Tools & Data Layer]
        MCPServer[FastMCP SQLite Server]
        DB[(SQLite Database)]
    end

    %% Flow Connections
    UI -->|POST /run| ADKRunner
    UI -->|POST /sessions| ADKRunner
    Dash -->|GET /api/tickets/critical| API
    Dash -->|GET /api/tickets/open| API
    
    ADKRunner --> Router
    Router -->|Route: troubleshoot| TroubleAgent
    Router -->|Route: ticketstatusmonitoring| MonitorAgent
    
    TroubleAgent -->|MCP Tools| MCPServer
    MonitorAgent -->|MCP Tools| MCPServer
    API -->|Direct Queries| DB
    MCPServer -->|Direct SQL / SQLite Connection| DB
```

---

## 3. Core Component Analysis

### 3.1. Angular Frontend (Port 9091)
The user interface is developed as a single-page application using **Angular 17 (TypeScript)** and **Vanilla CSS** to maximize responsive design and modular layout. It functions as a customer service representative's console:
- **Chat Interface**: An active conversation log that allows the representative to send user inquiries directly to the agent runner backend. It renders structured messages indicating agent and user roles with exact timestamps.
- **Side Panel Dashboard**: Located on the right side of the layout, it contains interactive trigger buttons to retrieve statistics.
  - *Top 10 Critical Incidents*: Displays the 10 most recent critical-priority incidents stored in the database.
  - *Recent Open Incidents*: Lists up to 50 active, open tickets.
- **State Management & Session Initialization**: Generates a random user ID on load and issues a request to the backend `/apps/app/users/{user_id}/sessions` endpoint to establish a persistent session ID. If the backend is unavailable, it gracefully falls back to a temporary local session identifier.

### 3.2. FastAPI Backend (Port 8081)
The backend acts as the gateway between the user interface and the core agent. It is implemented in Python using the **FastAPI** framework and `uvicorn` as the ASGI web server.
- **Agent Integration**: Leverages `google.adk.cli.fast_api.get_fast_api_app` to instantiate standard ADK web-server endpoints, including the `/run` handler that receives chat payloads and drives the workflow.
- **REST Endpoints**:
  - `GET /api/tickets/critical`: Queries the SQLite database and returns the most urgent tickets.
  - `GET /api/tickets/open`: Fetches open, unresolved tickets.
  - `POST /feedback`: Receives and records system telemetry and logs user ratings.
- **Cross-Origin Resource Sharing (CORS)**: Configured explicitly via `CORSMiddleware` to allow requests originating from the Angular development workspace on port `9091` or default port `4200`.

### 3.3. SQLite Database Layer (`customer_support.db`)
The persistent data store consists of a relational database containing historical customer support incidents. To optimize retrieval speed and support efficient text search, the database utilizes index-backed querying:
- **Schema**:
  - `ticket_id` (Primary Key, INTEGER)
  - `customer_name` (TEXT)
  - `customer_email` (TEXT)
  - `product` (TEXT)
  - `category` (TEXT)
  - `issue_description` (TEXT)
  - `priority` (TEXT: Low, Medium, High, Critical)
  - `status` (TEXT: Open, Closed, Resolved)
  - `ticket_created_date` (TEXT)
  - `ticket_resolved_date` (TEXT)
  - `resolution_notes` (TEXT)
- **Indexes**: Specific indexing configurations optimize filter queries:
  - `idx_status` (on `status`)
  - `idx_priority` (on `priority`)
  - `idx_category` (on `category`)

---

## 4. Agentic Workflow & Routing Logic

The core cognitive capabilities are orchestrated by the **Google Agent Development Kit (ADK)** version `2.3.0` which defines a Graph Workflow. The workflow divides queries into specialized domains to improve accuracy and constraint enforcement.

### 4.1. Router Node
Every user input is initially processed by a deterministic **Router Node**. This node acts as an LLM classifier, prompting `gemini-2.5-flash` with a strict categorization prompt:
- **Input**: Raw user text query.
- **Reasoning**: The classifier determines if the query involves *troubleshooting* (errors, bugs, malfunction reports) or *ticket lifecycle management* (creation, closure, status monitoring).
- **Output**: Routes execution to the appropriate sub-agent node (`troubleshoot` or `ticketstatusmonitoring`).

### 4.2. Ticket Troubleshooting Agent
When queries are routed to the troubleshooting branch, this agent assumes control.
- **Goal**: Resolve customer issues dynamically using historical data or standard diagnostic methodologies.
- **System Instructions**:
  1. Use the `search_incidents` tool to find past incidents matching key terms in the query.
  2. If a similar issue is found with a resolution, suggest those resolution steps.
  3. If no matching case exists, synthesize general troubleshooting advice tailored to the product type and category.
- **Tools**: Connected directly to the MCP sqlite server toolset.

### 4.3. Ticket Status Monitoring Agent
When queries are routed to the ticket status monitoring branch, this agent executes CRUD-like operations via tool calls.
- **Goal**: Maintain the SQLite database state throughout the ticket lifecycle.
- **System Instructions**:
  1. *Ticket Creation*: If the user requests to file a ticket, the agent ensures all necessary parameters (customer name, customer email, product name, category, issue description, priority) are collected. It then calls `create_ticket`.
  2. *Ticket Closure*: If the user requests to close a ticket, the agent requests the `ticket_id` (if missing) and calls `update_ticket_status` with `status='Closed'`.
  3. *Ticket Inquiries*: Uses `get_ticket_by_id`, `get_open_incidents`, or `get_top_critical_incidents` to query relevant status logs for the user.

---

## 5. Model Context Protocol (MCP) Server Integration

To provide the agents with secure, read-write access to the database without exposing raw SQL generation directly to the model, an **MCP Server** is utilized. It is implemented with the `FastMCP` framework and runs as a separate subprocess initialized using `sys.executable` on `app/mcp_server.py`.

The MCP server exposes the following modular tools:
1. `search_incidents(query: str, limit: int)`: Performs pattern matching on `issue_description`, `category`, or `product` to find historical resolutions.
2. `create_ticket(...)`: Generates the next sequential `ticket_id` and inserts a new ticket record into the database with a default status of `'Open'`.
3. `update_ticket_status(ticket_id: int, status: str)`: Sets the status of the designated ticket and stamps the `ticket_resolved_date` with `datetime('now')`.
4. `get_open_incidents(limit: int)`: Lists active unresolved tickets.
5. `get_top_critical_incidents(limit: int)`: Lists urgent open tickets.
6. `get_ticket_by_id(ticket_id: int)`: Looks up and returns all columns of a single ticket.

---

## 6. Execution Flow & Deployment Configuration

### 6.1. Startup Commands
Both tiers run on local loops:
- **Backend (FastAPI on Port 8081)**:
  ```powershell
  $env:GEMINI_API_KEY="<API_KEY>"; $env:GOOGLE_GENAI_USE_ENTERPRISE="FALSE"; uv run python -m app.fast_api_app
  ```
- **Frontend (Angular on Port 9091)**:
  ```powershell
  npm run start
  ```

### 6.2. Security Guardrails & Test Driven Development (TDD)
Security assertions are verified via `pytest` to prevent common LLM pitfalls:
- **Prompt Injection Prevention**: The system isolates user content from agent instructions. For instance, input classification at the router node is strictly enclosed and parsed using a JSON template or raw category boundaries.
- **SQL Sanitization**: All queries executed on the MCP server use parameterized SQLite inputs (`?` placeholders) instead of raw string interpolation, blocking SQL injection attempts.
- **State Transition Constraints**: The `update_ticket_status` tool enforces checks to confirm a target ticket exists before attempting modification, returning clean JSON error responses rather than throwing raw database exceptions to the LLM.
