# This source code is freely given for the sake of the gospel (Matthew 10:8)
# and is licensed under MIT No Attribution (MIT-0).

"""Switch on the web app's two new visitor forms, prayer requests and Marketplace posts.

A Single stores only the fields it had when it was last saved, so on a site that saved its
portal settings before these switches existed they would read as off. This stores them as on,
the DocType's default, and leaves any value already stored alone.
"""

import frappe

PORTAL = "Mit Web App Portal"
SWITCHES = ("enable_prayer_requests", "enable_marketplace_posts")


def execute():
	if not frappe.db.exists("DocType", PORTAL):
		return
	saved = frappe.db.sql("select count(*) from `tabSingles` where doctype = %s", PORTAL)[0][0]
	if not saved:
		# Never saved: the document already reads the DocType's defaults.
		return
	for field in SWITCHES:
		stored = frappe.db.sql(
			"select count(*) from `tabSingles` where doctype = %s and field = %s", (PORTAL, field)
		)[0][0]
		if not stored:
			frappe.db.set_single_value(PORTAL, field, 1)
	frappe.clear_document_cache(PORTAL, PORTAL)
