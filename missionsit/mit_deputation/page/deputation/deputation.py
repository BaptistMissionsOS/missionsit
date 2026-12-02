# This source code is freely given for the sake of the gospel (Matthew 10:8)
# and is licensed under MIT No Attribution (MIT-0).

"""Server side of the Deputation home, read by the shared module home island.

The road ahead (visits by day, each with its follow-up to plan), how far each itinerary has
come against its target, how the visits went, and the presentations to take along.
"""

import frappe
from frappe import _

from missionsit import module_home as mh

VISIT = "Mit Deputation Church Visit"
SCHEDULE = "Mit Deputation Schedule"
PRESENTATION = "Mit Deputation Presentation"
CHURCH = "Mit Directory Church"
PLAN_API = "missionsit.mit_overview.page.overview.overview.plan_action"

AHEAD_DAYS = 60
OUTCOME_COLORS = {
	"Positive": "#3e7a5c",
	"Follow-up Needed": "#a8741c",
	"Neutral": "#9ca3af",
	"Negative": "#c33a3a",
}
VISIT_ICONS = {
	"Sunday Service": "church",
	"Meeting with Pastor": "user-round",
	"Mission Committee": "users",
	"Presentation": "presentation",
	"Furlough Report": "luggage",
}


@frappe.whitelist(methods=["GET"])
def get_home() -> dict:
	today = mh.today()
	year_ago = mh.days_ago(365)
	ahead = {"status": "Planned", "visit_date": ["between", [today, mh.days_ahead(AHEAD_DAYS)]]}
	planned = mh.count(VISIT, ahead)
	completed = mh.rows(VISIT, {"status": "Completed", "visit_date": [">=", year_ago]}, ["name", "outcome"])
	positive = sum(1 for v in completed if v.outcome == "Positive")

	if planned:
		headline = (
			_("1 church visit in the next {0} days.").format(AHEAD_DAYS)
			if planned == 1
			else _("{0} church visits in the next {1} days.").format(planned, AHEAD_DAYS)
		)
	else:
		headline = _("No visits booked for the next {0} days. Time to call a pastor.").format(AHEAD_DAYS)

	return mh.home(
		module="deputation",
		title=_("Deputation"),
		icon="handshake",
		sidebar="Deputation",
		lede=_("Plan an itinerary, schedule visits, and reuse the presentations you take with you."),
		headline=headline,
		stats=[
			mh.stat(_("Visits ahead"), planned, VISIT, ahead, hint=_("next {0} days").format(AHEAD_DAYS)),
			mh.stat(
				_("Visited this year"),
				len(completed),
				VISIT,
				{"status": "Completed", "visit_date": [">=", year_ago]},
				hint=_("the last 12 months"),
			),
			mh.stat(
				_("Went well"),
				positive,
				VISIT,
				{"status": "Completed", "outcome": "Positive", "visit_date": [">=", year_ago]},
				hint=_("{0}% of visits").format(round(positive / len(completed) * 100))
				if completed
				else None,
			),
			mh.stat(
				_("Active itineraries"),
				mh.count(SCHEDULE, {"status": ["in", ["Planning", "Active"]]}),
				SCHEDULE,
				{"status": ["in", ["Planning", "Active"]]},
			),
		],
		actions=[
			mh.action(_("Book a visit"), VISIT, "calendar-plus", primary=True),
			mh.action(_("New itinerary"), SCHEDULE, "route"),
			mh.action(_("New presentation"), PRESENTATION, "presentation"),
		],
		attention_rows=[
			mh.attention(
				_("Past visits still marked planned"),
				VISIT,
				{"status": "Planned", "visit_date": ["<", today]},
				"calendar-x",
			),
			mh.attention(
				_("Visits needing follow-up with no task"),
				VISIT,
				{"status": "Completed", "outcome": "Follow-up Needed", "follow_up_task": ["is", "not set"]},
				"phone-forwarded",
			),
			mh.attention(
				_("Completed visits with no outcome"),
				VISIT,
				{"status": "Completed", "outcome": ["is", "not set"]},
				"circle-help",
			),
		],
		sections=[
			_road_ahead(),
			_itineraries(),
			_outcomes(year_ago),
			_presentations(),
		],
	)


def _road_ahead() -> dict:
	"""Planned visits in the next sixty days by day, each with its follow-up to plan."""
	today = mh.today()
	found = mh.rows(
		VISIT,
		{"status": "Planned", "visit_date": ["between", [today, mh.days_ahead(AHEAD_DAYS)]]},
		["name", "church", "visit_date", "visit_type", "follow_up_task"],
		order_by="visit_date asc",
		limit=20,
	)
	churches = mh.titles(CHURCH, "church_name", [v.church for v in found])
	return mh.section(
		"days",
		"ahead",
		_("The road ahead"),
		rows=[
			{
				"date": mh.iso(v.visit_date),
				"title": churches.get(v.church, v.church) or _("Church to be set"),
				"kind": v.visit_type or "Church visit",
				"icon": VISIT_ICONS.get(v.visit_type, "church"),
				"doctype": VISIT,
				"name": v.name,
				"action": {
					**mh.row_action(
						_("Plan follow-up"),
						PLAN_API,
						{
							"doctype": VISIT,
							"name": v.name,
							"kind": "Church visit",
							"date": mh.iso(v.visit_date),
						},
						_("Follow-up planned"),
						"phone-forwarded",
					),
					"already": bool(v.follow_up_task),
				},
			}
			for v in found
		],
		empty=_("Nothing booked in the next {0} days.").format(AHEAD_DAYS),
		more=mh.more(_("All planned visits"), VISIT, {"status": "Planned"}),
	)


def _itineraries() -> dict:
	"""Each open itinerary: churches visited against its target."""
	schedules = mh.rows(
		SCHEDULE,
		{"status": ["in", ["Planning", "Active"]]},
		["name", "schedule_name", "region", "start_date", "end_date", "target_churches", "status"],
		order_by="start_date asc",
		limit=6,
	)
	visited, booked = {}, {}
	if schedules:
		for v in mh.rows(
			VISIT,
			{"schedule": ["in", [s.name for s in schedules]], "status": ["!=", "Cancelled"]},
			["name", "schedule", "church", "status"],
		):
			bucket = visited if v.status == "Completed" else booked
			bucket.setdefault(v.schedule, set()).add(v.church or v.name)

	return mh.section(
		"progress",
		"itineraries",
		_("Itineraries"),
		area="side",
		rows=[
			{
				"title": s.schedule_name or s.name,
				"doctype": SCHEDULE,
				"name": s.name,
				"meta": mh.join(s.region, mh.date_range(s.start_date, s.end_date), _(s.status)),
				"value": len(visited.get(s.name, ())),
				"target": s.target_churches or 0,
				"note": mh.plural(
					len(booked.get(s.name, ())), _("1 more church booked."), _("{0} more churches booked.")
				)
				if booked.get(s.name)
				else None,
			}
			for s in schedules
		],
		empty=_("No itinerary in planning. An itinerary groups visits in a region toward a target."),
		more=mh.more(_("All itineraries"), SCHEDULE),
	)


def _outcomes(since) -> dict:
	rows = mh.bar_rows(
		VISIT,
		"outcome",
		{"status": "Completed", "visit_date": [">=", since]},
		order=list(OUTCOME_COLORS),
	)
	for r in rows:
		outcome = r["filters"].get("outcome")
		r["color"] = OUTCOME_COLORS.get(outcome) if isinstance(outcome, str) else None
	return mh.section(
		"bars",
		"outcomes",
		_("How the visits went"),
		area="side",
		rows=rows,
		total_label=_("visits in the last 12 months"),
		empty=_("No completed visits in the last 12 months."),
		card=True,
	)


def _presentations() -> dict:
	found = mh.rows(
		PRESENTATION,
		{"status": ["!=", "Archived"]},
		["name", "presentation_name", "presentation_type", "status", "modified"],
		order_by="modified desc",
		limit=5,
	)
	return mh.section(
		"list",
		"presentations",
		_("Presentations"),
		rows=[
			mh.row(
				r.presentation_name,
				PRESENTATION,
				r.name,
				meta=_(r.presentation_type) if r.presentation_type else "",
				badge=r.status if r.status != "Active" else None,
				tone="orange" if r.status == "Draft" else None,
			)
			for r in found
		],
		empty=_("No presentations yet. Add the slides, video or display board you take to churches."),
		more=mh.more(_("All presentations"), PRESENTATION),
	)
