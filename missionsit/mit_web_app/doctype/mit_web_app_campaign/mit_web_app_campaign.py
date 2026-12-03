# This source code is freely given for the sake of the gospel (Matthew 10:8)
# and is licensed under MIT No Attribution (MIT-0).

"""Campaign: a time-boxed fundraising push toward a goal."""

import frappe
from frappe.model.document import Document
from frappe.query_builder.functions import Sum


class MitWebAppCampaign(Document):
	"""A time-boxed fundraising push toward a goal."""

	def validate(self):
		if self.start_date and self.end_date and self.end_date < self.start_date:
			frappe.throw(frappe._("End date must be on or after the start date."))

	def recalculate_amount_raised(self):
		"""Sum linked Donations and store on *amount_raised*."""
		# Built with the query builder: Frappe v16 refuses SQL functions written as strings,
		# such as "SUM(amount)", in a field list.
		donation = frappe.qb.DocType("Mit Stewardship Donation")
		total = (
			frappe.qb.from_(donation)
			.select(Sum(donation.amount))
			.where(donation.campaign == self.name)
			.run()[0][0]
		)
		self.db_set("amount_raised", total or 0, update_modified=False)


def refresh_amount_raised(doc, method=None):
	"""Donation hook: refresh linked Campaign's amount_raised."""
	if not doc.campaign:
		return
	campaign = frappe.get_doc("Mit Web App Campaign", doc.campaign)
	campaign.recalculate_amount_raised()
