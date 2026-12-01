# SPDX-FileCopyrightText: 2025 Daniel Eder
#
# SPDX-License-Identifier: MIT

"""Leantime JSON-RPC 2.0 client implementation."""

import httpx
from typing import Any, Optional
import logging

logger = logging.getLogger(__name__)


class LeantimeAPIError(Exception):
    """Exception raised for Leantime API errors."""
    
    def __init__(self, code: int, message: str, data: Any = None):
        self.code = code
        self.message = message
        self.data = data
        super().__init__(f"Leantime API Error {code}: {message}")


class LeantimeClient:
    """Client for interacting with Leantime's JSON-RPC 2.0 API."""
    
    def __init__(self, base_url: str, api_key: str):
        """Initialize the Leantime client.
        
        Args:
            base_url: Base URL of the Leantime instance (e.g., https://leantime.example.com)
            api_key: API key for authentication
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.endpoint = f"{self.base_url}/api/jsonrpc"
        self._request_id = 0
    
    def _get_next_id(self) -> int:
        """Get next JSON-RPC request ID."""
        self._request_id += 1
        return self._request_id
    
    async def call(self, method: str, params: Optional[dict] = None) -> Any:
        """Make a JSON-RPC 2.0 call to Leantime API.
        
        Args:
            method: RPC method name (e.g., "leantime.rpc.Projects.getProject")
            params: Method parameters as dictionary
            
        Returns:
            The result from the JSON-RPC response
            
        Raises:
            LeantimeAPIError: If the API returns an error
            httpx.HTTPError: If there's a network/HTTP error
        """
        payload = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params or {},
            "id": self._get_next_id()
        }
        
        headers = {
            "Content-Type": "application/json",
            "X-API-KEY": self.api_key
        }
        
        logger.debug(f"Calling Leantime RPC: {method} with params: {params}")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.endpoint,
                json=payload,
                headers=headers,
                timeout=30.0
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Check for JSON-RPC error
            if "error" in data:
                error = data["error"]
                raise LeantimeAPIError(
                    code=error.get("code", -1),
                    message=error.get("message", "Unknown error"),
                    data=error.get("data")
                )
            
            # Return the result
            return data.get("result")
    
    # Convenience methods for common operations
    
    async def get_project(self, project_id: int) -> dict:
        """Get project details by ID."""
        return await self.call("leantime.rpc.Projects.getProject", {"id": project_id})
    
    async def list_projects(self) -> list:
        """List all projects."""
        return await self.call("leantime.rpc.Projects.getAll")
    
    async def create_project(self, name: str, details: Optional[str] = None, **kwargs) -> dict:
        """Create a new project."""
        # addProject takes a single `values` array, like addTicket. Flat params
        # and null fields (clientId=None from the tool) are rejected with -32602.
        values = {"name": name, **{k: v for k, v in kwargs.items() if v is not None}}
        if details:
            values["details"] = details
        return await self.call("leantime.rpc.Projects.addProject", {"values": values})
    
    async def get_ticket(self, ticket_id: int) -> dict:
        """Get ticket details by ID."""
        return await self.call("leantime.rpc.Tickets.Tickets.getTicket", {"id": ticket_id})
    
    async def list_tickets(self, project_id: Optional[int] = None) -> list:
        """List tickets, optionally filtered by project."""
        searchCriteria = {}
        if project_id:
            searchCriteria["currentProject"] = project_id
        params = {"searchCriteria": searchCriteria}
        return await self.call("leantime.rpc.Tickets.Tickets.getAll", params)
    
    async def create_ticket(self, headline: str, project_id: int, user_id: int, date: Optional[str] = None, tags: Optional[str] = None, **kwargs) -> dict:
        """Create a new ticket.
        
        Args:
            headline: Title/headline of the ticket
            project_id: Project ID where the ticket will be created
            user_id: The ID of the user creating the ticket
            date: The date when the ticket is created (YYYY-MM-DD format). Defaults to current date if not provided.
            tags: Comma-separated list of tags to add to the ticket
            **kwargs: Additional parameters
        """
        from datetime import datetime
        
        # Use current date if none provided
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        # The API expects a 'values' parameter containing the ticket data
        if 'assignedTo' in kwargs:
            kwargs['editorId'] = kwargs.pop('assignedTo')
        values = {
            "headline": headline,
            "projectId": project_id,
            "userId": user_id,
            "date": date,
            **kwargs
        }
        
        # Add tags if provided
        if tags is not None:
            values["tags"] = tags
        
        params = {"values": values}
        return await self.call("leantime.rpc.Tickets.Tickets.addTicket", params)
    
    async def update_ticket(self, ticket_id: int, project_id: Optional[int] = None, **kwargs) -> Any:
        """Update an existing ticket: only the fields given change.

        Uses Leantime's patchTicket. The older updateTicket call sends the whole
        ticket and sets the created date (`date`) to now on every edit
        (Leantime Services/Tickets.php updateTicket). patchTicket writes only the
        patchable columns given, keeps `date`, and records ticket history.

        Args:
            ticket_id: The ID of the ticket to update
            project_id: Kept for compatibility; patchTicket finds the project itself
            **kwargs: Fields to update. assignedTo maps to editorId. date
                (YYYY-MM-DD HH:MM:SS) only to restore a lost created date.
        """
        if 'assignedTo' in kwargs:
            kwargs['editorId'] = kwargs.pop('assignedTo')
        if not kwargs:
            raise ValueError("update_ticket needs at least one field to change")
        params = {"id": ticket_id, "values": kwargs}
        return await self.call("leantime.rpc.Tickets.Tickets.patchTicket", params)

    async def delete_ticket(self, ticket_id: int) -> dict:
        """Delete a ticket by ID."""
        return await self.call("leantime.rpc.Tickets.Tickets.delete", {"id": ticket_id})

    async def get_status_labels(self) -> dict:
        """Get all available ticket status labels with their IDs.
        
        Returns:
            A dictionary mapping status IDs to their labels
        """
        return await self.call("leantime.rpc.Tickets.Tickets.getStatusLabels")
    
    async def get_user(self, user_id: int) -> dict:
        """Get user details by ID."""
        return await self.call("leantime.rpc.Users.getUser", {"id": user_id})
    
    async def list_users(self) -> list:
        """List all users."""
        return await self.call("leantime.rpc.Users.getAll")
    
    async def get_user_by_email(self, email: str) -> dict:
        """Get user details by email address."""
        return await self.call("leantime.rpc.Users.Users.getUserByEmail", {"email": email})
    
    async def add_comment(self, module: str, module_id: int, comment: str) -> dict:
        """Add a comment to a module (e.g., ticket, project).

        Leantime's Comments::addComment($values, $module, $entityId, $entity = null)
        binds RPC params by reflection parameter name, so the payload must use
        "values"/"module"/"entityId" (not "comment"/"moduleId") and $values must
        carry the text under a "text" key.
        """
        params = {
            "values": {"text": comment},
            "module": module,
            "entityId": module_id
        }
        return await self.call("leantime.rpc.Comments.addComment", params)
    
    async def get_comments(self, module: str, module_id: int) -> list:
        """Get comments for a module.

        Leantime's Comments::getComments($module, $entityId, ...) takes "entityId",
        not "moduleId" (sending moduleId gives -32602 Invalid params). Module is
        singular, e.g. "ticket".
        """
        params = {
            "module": module,
            "entityId": module_id
        }
        return await self.call("leantime.rpc.Comments.getComments", params)
    
    async def add_timesheet(
        self,
        ticket_id: int,
        hours: float,
        date: str,
        kind: str = "GENERAL_BILLABLE",
        description: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> Any:
        """Log hours on a ticket through Timesheets.logTime.

        logTime(ticketId, params) fills rate and the invoice columns itself.
        addTime(values) wants every DB column, so it is not used here.
        Logging the same user, ticket, date and kind twice adds the hours.
        A non-manager key always logs as itself; user_id is then ignored.
        """
        params: dict[str, Any] = {"date": date, "hours": hours, "kind": kind}
        if description:
            params["description"] = description
        if user_id is not None:
            params["userId"] = user_id
        return await self.call(
            "leantime.rpc.Timesheets.logTime", {"ticketId": ticket_id, "params": params}
        )

    async def get_ticket_hours(self, ticket_id: int) -> dict:
        """Hours logged on one ticket, per day, plus the total."""
        by_date = await self.call(
            "leantime.rpc.Timesheets.getLoggedHoursForTicketByDate", {"ticketId": ticket_id}
        )
        rows = list(by_date.values()) if isinstance(by_date, dict) else list(by_date or [])
        days = [
            {"date": r.get("utc"), "hours": r.get("summe")}
            for r in rows
            if r.get("summe")
        ]
        return {"ticket_id": ticket_id, "total_hours": sum(float(d["hours"]) for d in days), "days": days}

    async def get_timesheets(
        self,
        date_from: str,
        date_to: str,
        user_id: Optional[int] = None,
        project_id: Optional[int] = None,
        ticket_id: Optional[int] = None,
    ) -> Any:
        """Timesheet entries (with ids) through Timesheets.getAll.

        Leantime has no getTimesheets. getAll needs the caller's own user_id
        unless the key has timesheets.manage.

        Leantime parses a bare YYYY-MM-DD with the current time of day, which
        drops that morning's entries, so bare dates are padded to whole days.
        """
        if len(date_from) == 10:
            date_from += " 00:00:00"
        if len(date_to) == 10:
            date_to += " 23:59:59"
        params: dict[str, Any] = {"dateFrom": date_from, "dateTo": date_to}
        if user_id is not None:
            params["userId"] = user_id
        if project_id is not None:
            params["projectId"] = project_id
        if ticket_id is not None:
            params["ticketFilter"] = str(ticket_id)
        return await self.call("leantime.rpc.Timesheets.getAll", params)

    async def delete_timesheet(self, entry_id: int) -> Any:
        """Delete one timesheet entry by id. Returns false if not allowed or not found."""
        return await self.call("leantime.rpc.Timesheets.deleteTime", {"id": entry_id})

    async def get_all_subtasks(self, ticket_id: int) -> list:
        """Get all subtasks for a ticket.
        
        Args:
            ticket_id: The ID of the parent ticket
            
        Returns:
            A list of subtasks or false if an error occurred
        """
        params = {"ticketId": ticket_id}
        return await self.call("leantime.rpc.Tickets.Tickets.getAllSubtasks", params)
    
    async def upsert_subtask(self, parent_ticket_id: int, headline: str, date: Optional[str] = None, tags: Optional[str] = None, **kwargs) -> dict:
        """Create or update a subtask.
        
        Args:
            parent_ticket_id: The ID of the parent ticket
            headline: Title/headline of the subtask
            date: The date when the subtask is created (YYYY-MM-DD format). Defaults to current date if not provided.
            tags: Comma-separated list of tags to add to the subtask
            **kwargs: Additional parameters (description, status, priority, assignedTo, etc.)
            
        Returns:
            The created subtask data
        """
        from datetime import datetime
        
        # Use current date if none provided
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        # Fetch the parent ticket data to get project_id and milestone_id
        parent_ticket_data = await self.get_ticket(parent_ticket_id)
        
        if not parent_ticket_data:
            raise ValueError(f"Parent ticket with ID {parent_ticket_id} not found")
        
        # Extract required fields from parent ticket
        project_id = parent_ticket_data.get("projectId")
        if not project_id:
            raise ValueError(f"Could not determine projectId from parent ticket {parent_ticket_id}")
        
              # Extract required fields from parent ticket
        user_id = parent_ticket_data.get("userId")
        if not user_id:
            raise ValueError(f"Could not determine userId from parent ticket {parent_ticket_id}")

        milestone_id = parent_ticket_data.get("milestoneid")
        
        # The API expects a 'values' parameter containing the subtask data
        if 'assignedTo' in kwargs:
            kwargs['editorId'] = kwargs.pop('assignedTo')
        values = {
            "headline": headline,
            "type": "subtask",
            "projectId": project_id,
            "userId": user_id,
            "date": date,
            "dependingTicketId": parent_ticket_id,
            "milestoneid": milestone_id if milestone_id else "",
            **kwargs
        }
        
        # Add tags if provided
        if tags is not None:
            values["tags"] = tags
        
        # Use addTicket to create the subtask
        params = {"values": values}
        
        # Debug logging
        logger.info(f"Creating subtask via addTicket: type=subtask, dependingTicketId={parent_ticket_id}, milestoneid={milestone_id}")
        
        return await self.call("leantime.rpc.Tickets.Tickets.addTicket", params)
