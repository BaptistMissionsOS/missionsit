# This source code is freely given for the sake of the gospel (Matthew 10:8)
# and is licensed under MIT No Attribution (MIT-0).

app_name = "missionsit"
app_title = "MissionsIT"
app_publisher = "MissionsIT"
app_description = "Missionary and ministry fundraising and supporter management."
app_email = "admin@missionsit.com"
app_license = "mit"

add_to_apps_screen = [
	{
		"name": "missionsit",
		"logo": "/assets/frappe/images/frappe-framework-logo.svg",
		"title": "MissionsIT",
		"route": "/desk/overview",
	}
]

fixtures = [
	{
		"dt": "Role",
		"filters": [
			["name", "in", ["Missionary", "Organization Admin", "Trip Leader", "Church User", "Agency User"]]
		],
	},
]

after_install = "missionsit.setup.after_install"

website_route_rules = [
	{"from_route": "/donate/<slug>", "to_route": "donate"},
	{"from_route": "/apply/<trip>", "to_route": "apply"},
	# The public web app is a single page app; every path under /missions serves it.
	{"from_route": "/missions/<path:app_path>", "to_route": "missions"},
]

doc_events = {
	"Mit Stewardship Donation": {
		"before_insert": "missionsit.mit_stewardship.doctype.mit_stewardship_donation.mit_stewardship_donation.mark_first_gift",
		"after_insert": [
			"missionsit.mit_stewardship.doctype.mit_stewardship_donation.mit_stewardship_donation.create_thank_you_task",
			"missionsit.mit_trips.doctype.mit_trips_participant.mit_trips_participant.refresh_amount_raised",
			"missionsit.mit_web_app.doctype.mit_web_app_campaign.mit_web_app_campaign.refresh_amount_raised",
		],
		"on_trash": [
			"missionsit.mit_trips.doctype.mit_trips_participant.mit_trips_participant.refresh_amount_raised",
			"missionsit.mit_web_app.doctype.mit_web_app_campaign.mit_web_app_campaign.refresh_amount_raised",
		],
	},
	"Mit Stewardship Pledge": {
		"on_update": "missionsit.mit_deputation.doctype.mit_deputation_support_goal.mit_deputation_support_goal.refresh_for_pledge",
		"after_delete": "missionsit.mit_deputation.doctype.mit_deputation_support_goal.mit_deputation_support_goal.refresh_for_pledge",
	},
	"Payment Request": {
		"on_update_after_submit": "missionsit.mit_stewardship.doctype.payments.stripe.on_payment_request_update",
	},
}

permission_query_conditions = {
	"Mit Contacts Supporter": "missionsit.mit_contacts.doctype.mit_contacts_supporter.mit_contacts_supporter.get_permission_query_conditions",
	"Mit Stewardship Pledge": "missionsit.mit_stewardship.doctype.mit_stewardship_pledge.mit_stewardship_pledge.get_permission_query_conditions",
	"Mit Stewardship Donation": "missionsit.mit_stewardship.doctype.mit_stewardship_donation.mit_stewardship_donation.get_permission_query_conditions",
	"Mit Correspondence Ministry Task": "missionsit.mit_correspondence.doctype.mit_correspondence_ministry_task.mit_correspondence_ministry_task.get_permission_query_conditions",
	"Mit Contacts Interaction": "missionsit.mit_contacts.doctype.mit_contacts_interaction.mit_contacts_interaction.get_permission_query_conditions",
	"Mit Correspondence Prayer Letter": "missionsit.mit_correspondence.doctype.mit_correspondence_prayer_letter.mit_correspondence_prayer_letter.get_permission_query_conditions",
	"Mit Directory Church": "missionsit.mit_directory.doctype.mit_directory_church.mit_directory_church.get_permission_query_conditions",
	"Mit Deputation Church Visit": "missionsit.mit_deputation.doctype.mit_deputation_church_visit.mit_deputation_church_visit.get_permission_query_conditions",
	"Mit Stewardship Donation Page": "missionsit.mit_stewardship.doctype.mit_stewardship_donation_page.mit_stewardship_donation_page.get_permission_query_conditions",
	"Mit Stewardship Recurring Donation": "missionsit.mit_stewardship.doctype.mit_stewardship_recurring_donation.mit_stewardship_recurring_donation.get_permission_query_conditions",
	"Mit Contacts Missionary": "missionsit.mit_stewardship.doctype.payments.scope.missionary_permission_query",
	"Mit Deputation Meeting Request": "missionsit.mit_deputation.doctype.mit_deputation_meeting_request.mit_deputation_meeting_request.get_permission_query_conditions",
	"Mit Deputation Travel Log": "missionsit.mit_deputation.doctype.mit_deputation_travel_log.mit_deputation_travel_log.get_permission_query_conditions",
	"Mit Deputation Love Offering": "missionsit.mit_deputation.doctype.mit_deputation_love_offering.mit_deputation_love_offering.get_permission_query_conditions",
	"Mit Deputation Route Plan": "missionsit.mit_deputation.doctype.mit_deputation_route_plan.mit_deputation_route_plan.get_permission_query_conditions",
	"Mit Deputation Church Contact Log": "missionsit.mit_deputation.doctype.mit_deputation_church_contact_log.mit_deputation_church_contact_log.get_permission_query_conditions",
	"Mit Deputation Missions Conference": "missionsit.mit_deputation.doctype.mit_deputation_missions_conference.mit_deputation_missions_conference.get_permission_query_conditions",
	"Mit Deputation Material": "missionsit.mit_deputation.doctype.mit_deputation_material.mit_deputation_material.get_permission_query_conditions",
	"Mit Deputation Support Goal": "missionsit.mit_deputation.doctype.mit_deputation_support_goal.mit_deputation_support_goal.get_permission_query_conditions",
}

has_permission = {
	"Mit Contacts Supporter": "missionsit.mit_contacts.doctype.mit_contacts_supporter.mit_contacts_supporter.has_permission",
	"Mit Stewardship Pledge": "missionsit.mit_stewardship.doctype.mit_stewardship_pledge.mit_stewardship_pledge.has_permission",
	"Mit Stewardship Donation": "missionsit.mit_stewardship.doctype.mit_stewardship_donation.mit_stewardship_donation.has_permission",
	"Mit Correspondence Ministry Task": "missionsit.mit_correspondence.doctype.mit_correspondence_ministry_task.mit_correspondence_ministry_task.has_permission",
	"Mit Contacts Interaction": "missionsit.mit_contacts.doctype.mit_contacts_interaction.mit_contacts_interaction.has_permission",
	"Mit Correspondence Prayer Letter": "missionsit.mit_correspondence.doctype.mit_correspondence_prayer_letter.mit_correspondence_prayer_letter.has_permission",
	"Mit Directory Church": "missionsit.mit_directory.doctype.mit_directory_church.mit_directory_church.has_permission",
	"Mit Deputation Church Visit": "missionsit.mit_deputation.doctype.mit_deputation_church_visit.mit_deputation_church_visit.has_permission",
	"Mit Stewardship Donation Page": "missionsit.mit_stewardship.doctype.mit_stewardship_donation_page.mit_stewardship_donation_page.has_permission",
	"Mit Stewardship Recurring Donation": "missionsit.mit_stewardship.doctype.mit_stewardship_recurring_donation.mit_stewardship_recurring_donation.has_permission",
	"Mit Deputation Meeting Request": "missionsit.mit_deputation.doctype.mit_deputation_meeting_request.mit_deputation_meeting_request.has_permission",
	"Mit Deputation Travel Log": "missionsit.mit_deputation.doctype.mit_deputation_travel_log.mit_deputation_travel_log.has_permission",
	"Mit Deputation Love Offering": "missionsit.mit_deputation.doctype.mit_deputation_love_offering.mit_deputation_love_offering.has_permission",
	"Mit Deputation Route Plan": "missionsit.mit_deputation.doctype.mit_deputation_route_plan.mit_deputation_route_plan.has_permission",
	"Mit Deputation Church Contact Log": "missionsit.mit_deputation.doctype.mit_deputation_church_contact_log.mit_deputation_church_contact_log.has_permission",
	"Mit Deputation Missions Conference": "missionsit.mit_deputation.doctype.mit_deputation_missions_conference.mit_deputation_missions_conference.has_permission",
	"Mit Deputation Material": "missionsit.mit_deputation.doctype.mit_deputation_material.mit_deputation_material.has_permission",
	"Mit Deputation Support Goal": "missionsit.mit_deputation.doctype.mit_deputation_support_goal.mit_deputation_support_goal.has_permission",
}

scheduler_events = {
	"daily": [
		"missionsit.mit_stewardship.doctype.mit_stewardship_recurring_donation.mit_stewardship_recurring_donation.advance_due_recurring_donations",
		"missionsit.mit_correspondence.doctype.mit_correspondence_email_campaign.email_campaign_scheduler.send_due_campaigns",
	],
}
