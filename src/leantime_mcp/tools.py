# SPDX-FileCopyrightText: 2025 Daniel Eder
#
# SPDX-License-Identifier: MIT

"""MCP tool definitions for Leantime API."""

from mcp.types import Tool
from typing import Any

# Define MCP tools that map to Leantime operations
TOOLS = [
    Tool(
        name="get_project",
        description="Get details of a specific project by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "integer",
                    "description": "The ID of the project to retrieve"
                }
            },
            "required": ["project_id"]
        }
    ),
    Tool(
        name="list_projects",
        description="List all projects accessible to the user",
        inputSchema={
            "type": "object",
            "properties": {}
        }
    ),
    Tool(
        name="create_project",
        description="Create a new project",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Name of the project"
                },
                "details": {
                    "type": "string",
                    "description": "Project description/details"
                },
                "clientId": {
                    "type": "integer",
                    "description": "Client ID associated with the project"
                }
            },
            "required": ["name"]
        }
    ),
    Tool(
        name="get_ticket",
        description="Get details of a specific ticket/task by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "ticket_id": {
                    "type": "integer",
                    "description": "The ID of the ticket to retrieve"
                }
            },
            "required": ["ticket_id"]
        }
    ),
    Tool(
        name="list_tickets",
        description="List tickets, optionally filtered by project",
        inputSchema={
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "integer",
                    "description": "Optional project ID to filter tickets"
                }
            }
        }
    ),
    Tool(
        name="create_ticket",
        description="Create a new ticket/task",
        inputSchema={
            "type": "object",
            "properties": {
                "headline": {
                    "type": "string",
                    "description": "Title/headline of the ticket"
                },
                "project_id": {
                    "type": "integer",
                    "description": "Project ID where the ticket will be created"
                },
                "user_id": {
                    "type": "integer",
                    "description": "The ID of the user creating the ticket"
                },
                "date": {
                    "type": "string",
                    "description": "The date when the ticket is created (YYYY-MM-DD format)"
                },
                "description": {
                    "type": "string",
                    "description": "Detailed description of the ticket"
                },
                "status": {
                    "type": "integer",
                    "description": "Status ID of the ticket"
                },
                "priority": {
                    "type": "string",
                    "description": "Priority level (e.g., 'high', 'medium', 'low')"
                },
                "assignedTo": {
                    "type": "integer",
                    "description": "User ID to assign the ticket to"
                },
                "tags": {
                    "type": "string",
                    "description": "Comma-separated list of tags to add to the ticket"
                }
            },
            "required": ["headline", "project_id", "user_id"]
        }
    ),
    Tool(
        name="update_ticket",
        description="Update an existing ticket",
        inputSchema={
            "type": "object",
            "properties": {
                "ticket_id": {
                    "type": "integer",
                    "description": "ID of the ticket to update"
                },
                "project_id": {
                    "type": "integer",
                    "description": "Project ID where the ticket belongs"
                },
                "headline": {
                    "type": "string",
                    "description": "New title/headline"
                },
                "description": {
                    "type": "string",
                    "description": "New description"
                },
                "status": {
                    "type": "integer",
                    "description": "New status ID"
                },
                "priority": {
                    "type": "string",
                    "description": "New priority level"
                },
                "assignedTo": {
                    "type": "integer",
                    "description": "New assignee user ID"
                },
                "tags": {
                    "type": "string",
                    "description": "Comma-separated tags (e.g. 'sla, blocker, compliance')"
                }
            },
            "required": ["ticket_id", "project_id"]
        }
    ),
    Tool(
        name="delete_ticket",
        description="Delete a ticket by ID.",
        inputSchema={
            "type": "object",
            "properties": {
                "ticket_id": {
                    "type": "integer",
                    "description": "ID of the ticket to delete"
                }
            },
            "required": ["ticket_id"]
        }
    ),
    Tool(
        name="get_status_labels",
        description="Get all available ticket status labels with their IDs. Use this to find out what status ID corresponds to what status name (e.g., Open, In Progress, Done, etc.)",
        inputSchema={
            "type": "object",
            "properties": {}
        }
    ),
    Tool(
        name="get_user",
        description="Get details of a specific user by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "user_id": {
                    "type": "integer",
                    "description": "The ID of the user to retrieve"
                }
            },
            "required": ["user_id"]
        }
    ),
    Tool(
        name="list_users",
        description="List all users in the Leantime instance",
        inputSchema={
            "type": "object",
            "properties": {}
        }
    ),
    Tool(
        name="add_comment",
        description="Add a comment to a module (ticket, project, etc.)",
        inputSchema={
            "type": "object",
            "properties": {
                "module": {
                    "type": "string",
                    "description": "Module type (e.g., 'ticket', 'project')"
                },
                "module_id": {
                    "type": "integer",
                    "description": "ID of the module to comment on"
                },
                "comment": {
                    "type": "string",
                    "description": "Comment text"
                }
            },
            "required": ["module", "module_id", "comment"]
        }
    ),
    Tool(
        name="get_comments",
        description="Get all comments for a module",
        inputSchema={
            "type": "object",
            "properties": {
                "module": {
                    "type": "string",
                    "description": "Module type (e.g., 'ticket', 'project')"
                },
                "module_id": {
                    "type": "integer",
                    "description": "ID of the module"
                }
            },
            "required": ["module", "module_id"]
        }
    ),
    Tool(
        name="add_timesheet",
        description="Log hours on a ticket (Timesheets.logTime). Same ticket, date and kind again adds hours.",
        inputSchema={
            "type": "object",
            "properties": {
                "ticket_id": {"type": "integer", "description": "ID of the ticket"},
                "hours": {"type": "number", "description": "Number of hours worked"},
                "date": {"type": "string", "description": "Date of work (YYYY-MM-DD)"},
                "kind": {
                    "type": "string",
                    "description": "Hour type",
                    "enum": [
                        "GENERAL_BILLABLE", "GENERAL_NOT_BILLABLE", "PROJECTMANAGEMENT",
                        "DEVELOPMENT", "BUGFIXING_NOT_BILLABLE", "TESTING",
                    ],
                    "default": "GENERAL_BILLABLE",
                },
                "description": {"type": "string", "description": "Description of work done"},
                "user_id": {"type": "integer", "description": "Only honoured for a manager key"},
            },
            "required": ["ticket_id", "hours", "date"]
        }
    ),
    Tool(
        name="get_ticket_hours",
        description="Hours logged on one ticket, total and per day",
        inputSchema={
            "type": "object",
            "properties": {"ticket_id": {"type": "integer", "description": "ID of the ticket"}},
            "required": ["ticket_id"]
        }
    ),
    Tool(
        name="get_timesheets",
        description="Timesheet entries with ids between two dates (Timesheets.getAll). Non-manager keys must pass their own user_id.",
        inputSchema={
            "type": "object",
            "properties": {
                "date_from": {"type": "string", "description": "Start date (YYYY-MM-DD)"},
                "date_to": {"type": "string", "description": "End date (YYYY-MM-DD)"},
                "user_id": {"type": "integer", "description": "User whose entries to read"},
                "project_id": {"type": "integer", "description": "Optional project filter"},
                "ticket_id": {"type": "integer", "description": "Optional ticket filter"}
            },
            "required": ["date_from", "date_to"]
        }
    ),
    Tool(
        name="delete_timesheet",
        description="Delete one timesheet entry by id",
        inputSchema={
            "type": "object",
            "properties": {"entry_id": {"type": "integer", "description": "Timesheet entry id"}},
            "required": ["entry_id"]
        }
    ),
    Tool(
        name="get_all_subtasks",
        description="Get all subtasks for a specific ticket",
        inputSchema={
            "type": "object",
            "properties": {
                "ticket_id": {
                    "type": "integer",
                    "description": "The ID of the parent ticket"
                }
            },
            "required": ["ticket_id"]
        }
    ),
    Tool(
        name="upsert_subtask",
        description="Create or update a subtask for a ticket",
        inputSchema={
            "type": "object",
            "properties": {
                "parent_ticket": {
                    "type": "integer",
                    "description": "The ID of the parent ticket"
                },
                "headline": {
                    "type": "string",
                    "description": "Title/headline of the subtask"
                },
                "date": {
                    "type": "string",
                    "description": "The date when the subtask is created (YYYY-MM-DD format)"
                },
                "description": {
                    "type": "string",
                    "description": "Detailed description of the subtask"
                },
                "status": {
                    "type": "integer",
                    "description": "Status ID of the subtask"
                },
                "priority": {
                    "type": "string",
                    "description": "Priority level (e.g., 'high', 'medium', 'low')"
                },
                "assignedTo": {
                    "type": "integer",
                    "description": "User ID to assign the subtask to"
                },
                "tags": {
                    "type": "string",
                    "description": "Comma-separated list of tags to add to the subtask"
                }
            },
            "required": ["parent_ticket", "headline"]
        }
    ),
]


def get_tools() -> list[Tool]:
    """Return the list of available MCP tools."""
    return TOOLS
