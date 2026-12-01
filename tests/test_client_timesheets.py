# SPDX-FileCopyrightText: 2026 Pixel Nomad
#
# SPDX-License-Identifier: MIT

"""Timesheet tools call logTime / getAll / deleteTime with Leantime's names. No live Leantime."""

import asyncio

from leantime_mcp.client import LeantimeClient


class FakeClient(LeantimeClient):
    def __init__(self, result=True):
        super().__init__("https://leantime.invalid", "test-key")
        self.calls = []
        self.result = result

    async def call(self, method, params=None):
        self.calls.append((method, params))
        return self.result


def test_add_timesheet_uses_logtime_with_default_kind():
    c = FakeClient()
    asyncio.run(c.add_timesheet(ticket_id=2769, hours=1.5, date="2026-12-01"))
    assert c.calls == [(
        "leantime.rpc.Timesheets.logTime",
        {"ticketId": 2769, "params": {"date": "2026-12-01", "hours": 1.5, "kind": "GENERAL_BILLABLE"}},
    )]


def test_add_timesheet_passes_kind_description_and_user():
    c = FakeClient()
    asyncio.run(c.add_timesheet(2769, 2, "2026-12-01", kind="DEVELOPMENT", description="d", user_id=4))
    assert c.calls[0][1]["params"] == {
        "date": "2026-12-01", "hours": 2, "kind": "DEVELOPMENT", "description": "d", "userId": 4,
    }


def test_get_timesheets_uses_getall_and_ticket_filter_as_string():
    c = FakeClient(result=[])
    asyncio.run(c.get_timesheets("2026-11-01", "2026-11-30", user_id=4, project_id=13, ticket_id=2769))
    assert c.calls == [(
        "leantime.rpc.Timesheets.getAll",
        {"dateFrom": "2026-11-01 00:00:00", "dateTo": "2026-11-30 23:59:59", "userId": 4, "projectId": 13, "ticketFilter": "2769"},
    )]


def test_get_timesheets_leaves_out_unset_filters():
    c = FakeClient(result=[])
    asyncio.run(c.get_timesheets("2026-11-01", "2026-11-30"))
    assert c.calls[0][1] == {"dateFrom": "2026-11-01 00:00:00", "dateTo": "2026-11-30 23:59:59"}


def test_get_ticket_hours_sums_and_drops_empty_days():
    c = FakeClient(result={
        "2026-11-30": {"utc": "2026-11-30", "summe": "1.50"},
        "2026-12-01 12:08:53": {"utc": "2026-12-01 12:08:53", "summe": 0},
        "2026-12-02": {"utc": "2026-12-02", "summe": 2},
    })
    r = asyncio.run(c.get_ticket_hours(2769))
    assert c.calls[0] == ("leantime.rpc.Timesheets.getLoggedHoursForTicketByDate", {"ticketId": 2769})
    assert r["total_hours"] == 3.5
    assert [d["date"] for d in r["days"]] == ["2026-11-30", "2026-12-02"]


def test_delete_timesheet_uses_deletetime():
    c = FakeClient()
    asyncio.run(c.delete_timesheet(77))
    assert c.calls == [("leantime.rpc.Timesheets.deleteTime", {"id": 77})]


def test_get_timesheets_keeps_explicit_times():
    c = FakeClient(result=[])
    asyncio.run(c.get_timesheets("2026-11-01 08:00:00", "2026-11-01 12:00:00"))
    assert c.calls[0][1] == {"dateFrom": "2026-11-01 08:00:00", "dateTo": "2026-11-01 12:00:00"}
