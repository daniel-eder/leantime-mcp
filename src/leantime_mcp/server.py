# SPDX-FileCopyrightText: 2025 Daniel Eder
#
# SPDX-License-Identifier: MIT

"""Leantime MCP Server - Main server implementation."""

import os
import sys
import json
import logging
from typing import Any
from dotenv import load_dotenv

from fastmcp import FastMCP

from leantime_mcp.client import LeantimeClient, LeantimeAPIError
from leantime_mcp.filters import filter_tickets, select_fields

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Initialize the FastMCP server
app = FastMCP("leantime-mcp")

# Global Leantime client instance
leantime_client: LeantimeClient = None


def get_client() -> LeantimeClient:
    """Get or create the Leantime client instance."""
    global leantime_client
    
    if leantime_client is None:
        # Get configuration from environment
        leantime_url = os.getenv("LEANTIME_URL")
        leantime_api_key = os.getenv("LEANTIME_API_KEY")
        leantime_user_email = os.getenv("LEANTIME_USER_EMAIL")
        
        if not leantime_url:
            raise ValueError(
                "LEANTIME_URL environment variable is required. "
                "Please set it in your .env file or environment."
            )
        
        if not leantime_api_key:
            raise ValueError(
                "LEANTIME_API_KEY environment variable is required. "
                "Please set it in your .env file or environment."
            )
        
        if not leantime_user_email:
            raise ValueError(
                "LEANTIME_USER_EMAIL environment variable is required. "
                "Please set it in your .env file or environment."
            )
        
        leantime_client = LeantimeClient(leantime_url, leantime_api_key)
        logger.info(f"Initialized Leantime client for {leantime_url}")
    
    return leantime_client


# Tool functions will be defined below


@app.tool()
async def get_project(project_id: int) -> str:
    """Get details of a specific project by ID."""
    client = get_client()
    result = await client.get_project(project_id)
    return json.dumps(result, indent=2)


@app.tool()
async def list_projects() -> str:
    """List all projects accessible to the user."""
    client = get_client()
    result = await client.list_projects()
    return json.dumps(result, indent=2)


@app.tool()
async def create_project(name: str, details: str = None, clientId: int = None) -> str:
    """Create a new project."""
    client = get_client()
    result = await client.create_project(name=name, details=details, clientId=clientId)
    return json.dumps(result, indent=2)


@app.tool()
async def get_ticket(ticket_id: int) -> str:
    """Get details of a specific ticket by ID."""
    client = get_client()
    result = await client.get_ticket(ticket_id)
    return json.dumps(result, indent=2)


@app.tool()
async def list_tickets(project_id: int = None, assignee: int = None, status: str = None,
                       tag: str = None, due_before: str = None, fields: str = None) -> str:
    """List tickets, optionally filtered.

    project_id: one project. assignee: user id. status: "open", "done" or codes like "1,4"
    (3 New, 4 In Progress, 1 Blocked, 2 Waiting for Approval, 0 Done, -1 Archived).
    tag: exact tag or prefix with "*" (e.g. "top5-*"). due_before: YYYY-MM-DD.
    fields: "compact" (id, headline, status, priority, assignee, due, tags, project, type)
    or a comma-separated list. Without filters or fields you get every field of every
    ticket (large): prefer status="open" and fields="compact"."""
    client = get_client()
    result = await client.list_tickets(project_id)
    tickets = filter_tickets(result or [], assignee=assignee, status=status, tag=tag,
                             due_before=due_before)
    return json.dumps(select_fields(tickets, fields), indent=2)


@app.tool()
async def create_ticket(headline: str, project_id: int, user_id: int, date: str = None,
                       description: str = None, status: str = None, priority: str = None,
                       assignedTo: str = None, tags: str = None, type: str = None,
                       dateToFinish: str = None) -> str:
    """Create a new ticket. Pass type='milestone' to create a milestone instead of a regular task.
    dateToFinish is the due date, YYYY-MM-DD."""
    client = get_client()
    extra = {"dateToFinish": dateToFinish} if dateToFinish else {}
    result = await client.create_ticket(
        headline=headline, project_id=project_id, user_id=user_id, date=date,
        description=description, status=status, priority=priority,
        assignedTo=assignedTo, tags=tags, type=type, **extra
    )
    return json.dumps(result, indent=2)


@app.tool()
async def update_ticket(ticket_id: int, project_id: int, headline: str = None, description: str = None,
                       status: int = None, priority: str = None, assignedTo: int = None, tags: str = None,
                       dateToFinish: str = None, created_date: str = None) -> str:
    """Update an existing ticket. Only the fields you pass change; the created date is kept.
    dateToFinish is the due date, YYYY-MM-DD. tags replaces the whole tag list, so pass the
    existing tags plus yours. created_date (YYYY-MM-DD HH:MM:SS) only restores a lost created date."""
    client = get_client()
    kwargs = {}
    if headline is not None:
        kwargs['headline'] = headline
    if description is not None:
        kwargs['description'] = description
    if status is not None:
        kwargs['status'] = status
    if priority is not None:
        kwargs['priority'] = priority
    if assignedTo is not None:
        kwargs['assignedTo'] = assignedTo
    if tags is not None:
        kwargs['tags'] = tags
    if dateToFinish is not None:
        kwargs['dateToFinish'] = dateToFinish
    if created_date is not None:
        kwargs['date'] = created_date

    result = await client.update_ticket(ticket_id, project_id, **kwargs)
    return json.dumps(result, indent=2)


@app.tool()
async def delete_ticket(ticket_id: int) -> str:
    """Delete a ticket by ID."""
    client = get_client()
    result = await client.delete_ticket(ticket_id)
    return json.dumps(result, indent=2)


@app.tool()
async def get_status_labels() -> str:
    """Get available status labels."""
    client = get_client()
    result = await client.get_status_labels()
    return json.dumps(result, indent=2)


@app.tool()
async def get_user(user_id: int) -> str:
    """Get details of a specific user by ID."""
    client = get_client()
    result = await client.get_user(user_id)
    return json.dumps(result, indent=2)


@app.tool()
async def list_users() -> str:
    """List all users."""
    client = get_client()
    result = await client.list_users()
    return json.dumps(result, indent=2)


@app.tool()
async def add_comment(module: str, module_id: int, comment: str) -> str:
    """Add a comment to a module (ticket, project, etc.)."""
    client = get_client()
    result = await client.add_comment(module=module, module_id=module_id, comment=comment)
    return json.dumps(result, indent=2)


@app.tool()
async def get_comments(module: str, module_id: int) -> str:
    """Get comments for a module. module is singular: "ticket", "project", etc."""
    client = get_client()
    result = await client.get_comments(module=module, module_id=module_id)
    return json.dumps(result, indent=2)


@app.tool()
async def add_timesheet(
    ticket_id: int,
    hours: float,
    date: str,
    kind: str = "GENERAL_BILLABLE",
    description: str = None,
    user_id: int = None,
) -> str:
    """Log hours on a ticket. date is YYYY-MM-DD. kind is one of GENERAL_BILLABLE,
    GENERAL_NOT_BILLABLE, PROJECTMANAGEMENT, DEVELOPMENT, BUGFIXING_NOT_BILLABLE, TESTING.
    Logging the same ticket, date and kind again adds to the hours already there.
    user_id is only honoured for a manager key; otherwise hours go on the key's own user."""
    client = get_client()
    result = await client.add_timesheet(
        ticket_id=ticket_id, hours=hours, date=date, kind=kind,
        description=description, user_id=user_id,
    )
    return json.dumps(result, indent=2)


@app.tool()
async def get_ticket_hours(ticket_id: int) -> str:
    """Hours logged on one ticket: total and per day."""
    client = get_client()
    result = await client.get_ticket_hours(ticket_id)
    return json.dumps(result, indent=2)


@app.tool()
async def get_timesheets(
    date_from: str,
    date_to: str,
    user_id: int = None,
    project_id: int = None,
    ticket_id: int = None,
) -> str:
    """Timesheet entries with their ids, between two dates (YYYY-MM-DD).
    Without timesheets.manage the key may only read its own entries, so pass its own user_id."""
    client = get_client()
    result = await client.get_timesheets(
        date_from=date_from, date_to=date_to, user_id=user_id,
        project_id=project_id, ticket_id=ticket_id,
    )
    return json.dumps(result, indent=2)


@app.tool()
async def delete_timesheet(entry_id: int) -> str:
    """Delete one timesheet entry by its id (from get_timesheets)."""
    client = get_client()
    result = await client.delete_timesheet(entry_id)
    return json.dumps(result, indent=2)


@app.tool()
async def get_all_subtasks(ticket_id: int) -> str:
    """Get all subtasks for a ticket."""
    client = get_client()
    result = await client.get_all_subtasks(ticket_id)
    return json.dumps(result, indent=2)


@app.tool()
async def upsert_subtask(parent_ticket: int, headline: str,
                        date: str = None, description: str = None, status: str = None,
                        priority: str = None, assignedTo: str = None, tags: str = None) -> str:
    """Create or update a subtask."""
    client = get_client()
    result = await client.upsert_subtask(
        parent_ticket_id=parent_ticket, headline=headline,
        date=date, description=description, status=status, priority=priority,
        assignedTo=assignedTo, tags=tags
    )
    return json.dumps(result, indent=2)


def main():
    """Main entry point for the MCP server."""
    app.run()


if __name__ == "__main__":
    main()
