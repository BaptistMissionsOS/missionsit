// This source code is freely given for the sake of the gospel (Matthew 10:8)
// and is licensed under MIT No Attribution (MIT-0).

// Marketplace home: the desk page that mounts the shared module home island. What it shows comes
// from get_home in marketplace.py; how it looks lives in public/js/module_home.island.js.

frappe.pages["marketplace"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Marketplace"),
		single_column: true,
	});
	const version = Date.now();
	const mountPoint = $("<div></div>").appendTo(page.body)[0];

	import(`/assets/missionsit/js/module_home.island.js?v=${version}`)
		.then((mod) => {
			wrapper.home = mod.mount(mountPoint, {
				method: "missionsit.mit_marketplace.page.marketplace.marketplace.get_home",
				module: "marketplace",
				title: __("Marketplace"),
				version,
			});
		})
		.catch((err) => {
			$(mountPoint).html(
				`<div class="text-muted" style="padding: 48px 0; text-align: center">${frappe.utils.escape_html(
					__("The Marketplace home could not load: {0}", [err.message || err]),
				)}</div>`,
			);
		});
};

frappe.pages["marketplace"].on_page_show = function (wrapper) {
	wrapper.home?.reload?.();
};
