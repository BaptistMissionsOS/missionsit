// This source code is freely given for the sake of the gospel (Matthew 10:8)
// and is licensed under MIT No Attribution (MIT-0).

// Overview Home: the desk page that hosts a Vue3 + frappe-ui island with the dashboard.

frappe.pages["overview"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Overview"),
		single_column: true,
	});
	const cacheBust = Date.now();
	const existingCss = document.getElementById("mit-overview-home-css");
	if (existingCss) existingCss.remove();
	const link = document.createElement("link");
	link.id = "mit-overview-home-css";
	link.rel = "stylesheet";
	link.href = `/assets/missionsit/css/overview_home.css?v=${cacheBust}`;
	document.head.appendChild(link);
	const $mount = $('<div id="mit-overview-home" class="mit-overview-home"></div>').appendTo(
		page.body,
	);
	wrapper.overview_page = page;

	import(`/assets/missionsit/js/overview_home.island.js?v=${cacheBust}`)
		.then((mod) => {
			wrapper.overview_island = mod.mount($mount[0]);
		})
		.catch((err) => {
			$mount.html(
				`<div class="mit-overview-error">${frappe.utils.escape_html(
					__("Could not load the Overview island: {0}", [err.message || err]),
				)}</div>`,
			);
		});
};

frappe.pages["overview"].on_page_show = function (wrapper) {
	wrapper.overview_island?.reload?.();
};
