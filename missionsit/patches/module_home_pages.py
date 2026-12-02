# This source code is freely given for the sake of the gospel (Matthew 10:8)
# and is licensed under MIT No Attribution (MIT-0).

"""Make every module's home a frappe-ui island page at /desk/<module>.

Each module sidebar's Home now opens a Page (contacts, trips, prayer-wall, ...) that mounts the
shared module home island, instead of the module's Workspace. Migrate has imported the pages.
Remove the workspaces, which would otherwise still answer at /desk/<module> ahead of the
pages, and only the ones this app ships, so a person's own workspace of the same name is left
alone. Then force-import the sidebars so their Home links point at the pages.
"""

import os

import frappe
from frappe.modules.import_file import import_file_by_path

# Workspace name: (module, sidebar folder)
MODULE_HOMES = {
	"Configs": ("Mit Configs", "mit_configs"),
	"Contacts": ("Mit Contacts", "mit_contacts"),
	"Correspondence": ("Mit Correspondence", "mit_correspondence"),
	"Deputation": ("Mit Deputation", "mit_deputation"),
	"Directory": ("Mit Directory", "mit_directory"),
	"Furlough": ("Mit Furlough", "mit_furlough"),
	"Helps": ("Mit Helps", "mit_helps"),
	"Marketplace": ("Mit Marketplace", "mit_marketplace"),
	"Outreach": ("Mit Outreach", "mit_outreach"),
	"Prayer Wall": ("Mit Prayer Wall", "mit_prayer_wall"),
	"Stewardship": ("Mit Stewardship", "mit_stewardship"),
	"Tentmaker": ("Mit Tentmaker", "mit_tentmaker"),
	"Trips": ("Mit Trips", "mit_trips"),
}


def execute():
	for name, (module, _folder) in MODULE_HOMES.items():
		workspace = frappe.db.get_value("Workspace", name, ["module", "for_user"], as_dict=True)
		if workspace and workspace.module == module and not workspace.for_user:
			frappe.delete_doc("Workspace", name, force=True, ignore_permissions=True)

	for _module, folder in MODULE_HOMES.values():
		path = frappe.get_app_path("missionsit", folder, "sidebar", folder, f"{folder}.json")
		if os.path.exists(path):
			import_file_by_path(path, force=True)

	frappe.clear_cache()
