# This source code is freely given for the sake of the gospel (Matthew 10:8)
# and is licensed under MIT No Attribution (MIT-0).

"""Server side of the Contacts home, read by the shared module home island.

It answers: how many people stand behind the work and where each is in the partnership funnel,
who has gone quiet, who was talked to lately, and whose birthday or anniversary is coming.
"""

import frappe
from frappe import _

from missionsit import module_home as mh
from missionsit.mit_overview.page.overview.overview import _next_occurrence, _planned_cards

SUPPORTER = "Mit Contacts Supporter"
INTERACTION = "Mit Contacts Interaction"
REFERRAL = "Mit Contacts Supporter Referral"
STAGE = "Mit Deputation Partnership Stage"
PLAN_API = "missionsit.mit_overview.page.overview.overview.plan_action"

QUIET_DAYS = 90
NEW_DAYS = 30
OCCASION_DAYS = 30


@frappe.whitelist(methods=["GET"])
def get_home() -> dict:
	active = mh.count(SUPPORTER, {"status": "Active"})
	partner_stages = _partner_stages()
	partners = (
		mh.count(SUPPORTER, {"status": "Active", "partnership_stage": ["in", partner_stages]})
		if partner_stages
		else 0
	)
	new = mh.count(SUPPORTER, {"creation": [">=", mh.days_ago(NEW_DAYS)]})

	if active:
		headline = mh.plural(
			active, _("1 supporter stands with the work."), _("{0} supporters stand with the work.")
		)
	else:
		headline = _("No supporters yet. Add the first person who said they would pray or give.")

	return mh.home(
		module="contacts",
		title=_("Contacts"),
		icon="users",
		sidebar="Contacts",
		lede=_("Supporters, missionaries, and the churches and agencies behind them."),
		headline=headline,
		stats=[
			mh.stat(_("Active supporters"), active, SUPPORTER, {"status": "Active"}),
			mh.stat(
				_("Partners"),
				partners,
				SUPPORTER,
				{"status": "Active", "partnership_stage": ["in", partner_stages]} if partner_stages else {},
				hint=_("{0}% of active").format(round(partners / active * 100)) if active else None,
			),
			mh.stat(_("New this month"), new, SUPPORTER, {"creation": [">=", mh.days_ago(NEW_DAYS)]}),
			mh.stat(_("Lapsed"), mh.count(SUPPORTER, {"status": "Lapsed"}), SUPPORTER, {"status": "Lapsed"}),
		],
		actions=[
			mh.action(_("New supporter"), SUPPORTER, "user-plus", primary=True),
			mh.action(_("Log an interaction"), INTERACTION, "message-square"),
		],
		attention_rows=[
			_gone_quiet(),
			mh.attention(
				_("Active supporters with no partnership stage"),
				SUPPORTER,
				{"status": "Active", "partnership_stage": ["is", "not set"]},
				"layers",
			),
			mh.attention(
				_("Active supporters with no email or phone"),
				SUPPORTER,
				{
					"status": "Active",
					"email": ["is", "not set"],
					"phone": ["is", "not set"],
					"mobile_no": ["is", "not set"],
				},
				"phone-off",
			),
			mh.attention(_("Referrals to follow up"), REFERRAL, {"status": "Active"}, "user-plus"),
		],
		sections=[
			_funnel(),
			_recent_interactions(),
			_occasions(),
			_new_supporters(),
		],
	)


def _partner_stages() -> list[str]:
	"""Stages that mean a supporter is giving or praying: the ones counted as certain."""
	return [s.name for s in mh.rows(STAGE, {"is_active": 1, "probability": [">=", 100]}, ["name"])]


def _gone_quiet() -> dict | None:
	"""Active supporters no one has called, written or met in the last ninety days."""
	if not mh.can_read(SUPPORTER) or not mh.can_read(INTERACTION):
		return None
	active = {r.name for r in mh.rows(SUPPORTER, {"status": "Active"}, ["name"])}
	touched = {
		r.supporter
		for r in mh.rows(INTERACTION, {"date": [">=", mh.days_ago(QUIET_DAYS)]}, ["name", "supporter"])
		if r.supporter
	}
	quiet = sorted(active - touched)
	return {
		"label": _("Not heard from in {0} days").format(QUIET_DAYS),
		"doctype": SUPPORTER,
		"filters": {"name": ["in", quiet]} if quiet else {},
		"icon": "message-circle-off",
		"count": len(quiet),
	}


def _funnel() -> dict:
	"""Active supporters in each partnership stage, in the stage order, each in its colour."""
	stages = mh.rows(STAGE, {"is_active": 1}, ["name", "stage_order", "color"], order_by="stage_order asc")
	counts = {}
	for r in mh.rows(SUPPORTER, {"status": "Active"}, ["name", "partnership_stage"]):
		counts[r.partnership_stage or ""] = counts.get(r.partnership_stage or "", 0) + 1
	bars = [
		{
			"label": _(s.name),
			"value": counts.get(s.name, 0),
			"color": s.color or None,
			"doctype": SUPPORTER,
			"filters": {"status": "Active", "partnership_stage": s.name},
		}
		for s in stages
	]
	if counts.get(""):
		bars.append(
			{
				"label": _("No stage"),
				"value": counts[""],
				"doctype": SUPPORTER,
				"filters": {"status": "Active", "partnership_stage": ["is", "not set"]},
			}
		)
	return mh.section(
		"bars",
		"funnel",
		_("Partnership funnel"),
		rows=bars,
		total_label=_("active supporters"),
		empty=_("No active supporters yet."),
		card=True,
	)


def _recent_interactions() -> dict:
	found = mh.rows(
		INTERACTION,
		{},
		["name", "supporter", "interaction_type", "date", "outcome", "summary"],
		order_by="date desc, creation desc",
		limit=8,
	)
	return mh.section(
		"list",
		"interactions",
		_("Recent interactions"),
		rows=[
			mh.row(
				r.supporter or _("No supporter"),
				INTERACTION,
				r.name,
				meta=mh.join(
					_(r.interaction_type) if r.interaction_type else "",
					mh.excerpt(r.outcome or r.summary, 90),
				),
				date=mh.iso(r.date),
			)
			for r in found
		],
		empty=_("No interactions logged yet. Log a call, a visit or a letter to start the timeline."),
		more=mh.more(_("All interactions"), INTERACTION),
	)


def _occasions() -> dict:
	"""Supporters' birthdays and anniversaries in the next thirty days, each with a card to plan."""
	today = mh.today()
	until = mh.days_ahead(OCCASION_DAYS - 1)
	found = []
	for s in mh.rows(
		SUPPORTER,
		{"status": "Active"},
		["name", "full_name", "birthday", "anniversary"],
		or_filters={"birthday": ["is", "set"], "anniversary": ["is", "set"]},
	):
		for field, kind, icon in (("birthday", "Birthday", "cake"), ("anniversary", "Anniversary", "heart")):
			date = _next_occurrence(s.get(field), today)
			if date and date <= until:
				found.append((date, kind, s, icon))
	found.sort(key=lambda f: (f[0], f[1]))
	planned = _planned_cards([s.name for _, _, s, _ in found], today, until)
	return mh.section(
		"days",
		"occasions",
		_("Birthdays and anniversaries"),
		area="side",
		note=_("The next {0} days.").format(OCCASION_DAYS),
		rows=[
			{
				"date": str(date),
				"title": s.full_name or s.name,
				"kind": kind,
				"icon": icon,
				"doctype": SUPPORTER,
				"name": s.name,
				"action": {
					**mh.row_action(
						_("Plan a card"),
						PLAN_API,
						{"doctype": SUPPORTER, "name": s.name, "kind": kind, "date": str(date)},
						_("Card planned"),
						"mail-plus",
					),
					"already": (s.name, kind) in planned,
				},
			}
			for date, kind, s, icon in found[:12]
		],
		empty=_("No birthdays or anniversaries in the next {0} days.").format(OCCASION_DAYS),
	)


def _new_supporters() -> dict:
	found = mh.rows(
		SUPPORTER,
		{},
		["name", "full_name", "partnership_stage", "organization", "status", "creation"],
		order_by="creation desc",
		limit=6,
	)
	return mh.section(
		"list",
		"new",
		_("Newest supporters"),
		area="side",
		rows=[
			mh.row(
				r.full_name or r.name,
				SUPPORTER,
				r.name,
				meta=mh.join(_(r.partnership_stage) if r.partnership_stage else "", r.organization),
				badge=r.status if r.status != "Active" else None,
				tone="orange" if r.status == "Lapsed" else "red" if r.status == "Do Not Contact" else None,
				date=mh.iso(r.creation),
			)
			for r in found
		],
		empty=_("No supporters yet."),
		more=mh.more(_("All supporters"), SUPPORTER),
	)
