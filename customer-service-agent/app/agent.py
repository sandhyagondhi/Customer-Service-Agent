# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
import sys
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.workflow import Workflow, START, node
from google.adk.agents.context import Context
from google.adk.tools import McpToolset
from mcp import StdioServerParameters
from google.adk.tools.mcp_tool import StdioConnectionParams
from google.genai import Client, types

if "GEMINI_API_KEY" not in os.environ:
    raise ValueError("GEMINI_API_KEY environment variable is not set. Please set the GEMINI_API_KEY environment variable before running the application.")

try:
    import google.auth
    _, project_id = google.auth.default()
    os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
except Exception:
    os.environ["GOOGLE_CLOUD_PROJECT"] = "mock-project"

os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"

# Initialize the MCP Toolset connecting to the local SQLite MCP server
mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["-u", os.path.join(os.path.dirname(os.path.abspath(__file__)), "mcp_server.py")],
        )
    )
)

# Define the Routing Node
@node(name="router", rerun_on_resume=True)
async def router(ctx: Context, node_input: str):
    """Classifies the user query and routes to the appropriate agent."""
    client = Client()
    prompt = f"""Classify the user query into exactly one of these two categories:
1. 'troubleshoot' (if the user is reporting an incident, complaining about a bug, error, malfunction, crash, or asking for troubleshooting steps).
2. 'ticketstatusmonitoring' (if the user is asking to create a ticket, close a ticket, update a ticket status, or check a ticket status).

User query: "{node_input}"

Output ONLY the category name ('troubleshoot' or 'ticketstatusmonitoring')."""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    category = response.text.strip().lower()
    
    if "ticketstatusmonitoring" in category:
        ctx.route = "ticketstatusmonitoring"
    else:
        ctx.route = "troubleshoot"
        
    ctx.output = node_input

# Define troubleshooting agent
ticket_troubleshooting_agent = Agent(
    name="ticket_troubleshooting_agent",
    model=Gemini(
        model="gemini-2.5-flash",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="""You are an expert ticket troubleshooting agent.
When a user reports an incident, complain about a bug, error, crash, or ask for troubleshooting, you MUST:
1. Search historical incidents using search_incidents tool to find similar tickets and check their resolution notes.
2. If similar cases are found in the database, suggest those resolution steps to the user.
3. If no matching case is found or the issue is generic, suggest standard troubleshooting steps based on the product and issue category.
4. Keep your response helpful, concise, and professional.""",
    tools=[mcp_toolset],
)

# Define ticketstatusmonitoring agent
ticketmonitoring_agent = Agent(
    name="ticketmonitoring_agent",
    model=Gemini(
        model="gemini-2.5-flash",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="""You are an expert ticket status monitoring agent.
Your job is to manage the ticket lifecycle in the SQLite database:
1. If the user asks to create a ticket, you MUST collect: customer name, customer email, product name, category, issue description, and priority. Call the create_ticket tool to store it and return the generated ticket ID to the user.
2. If the user asks to close a ticket, you MUST ask for the ticket ID (if they haven't provided it) and call update_ticket_status with status='Closed'. Inform the user when it is done.
3. If the user asks to open or view tickets, use the appropriate database search/query tools.""",
    tools=[mcp_toolset],
)

# Assemble the Graph Workflow
workflow = Workflow(
    name="customer_service_workflow",
    edges=[
        (START, router),
        (router, {"troubleshoot": ticket_troubleshooting_agent, "ticketstatusmonitoring": ticketmonitoring_agent})
    ]
)

app = App(
    root_agent=workflow,
    name="app",
)
