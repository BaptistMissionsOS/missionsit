// This source code is freely given for the sake of the gospel (Matthew 10:8)
// and is licensed under MIT No Attribution (MIT-0).

// Web App home: the desk page for running the public web app at /missions. It mounts the shared
// module home island; what it shows comes from get_home in web_app.py, and how it looks lives in
// public/js/module_home.island.js.

frappe.pages["web-app"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Web App"),
		single_column: true,
	});
	const version = Date.now();
	const mountPoint = $("<div></div>").appendTo(page.body)[0];

	import(`/assets/missionsit/js/module_home.island.js?v=${version}`)
		.then((mod) => {
			wrapper.home = mod.mount(mountPoint, {
				method: "missionsit.mit_web_app.page.web_app.web_app.get_home",
				module: "web-app",
				title: __("Web App"),
				version,
			});
		})
		.catch((err) => {
			$(mountPoint).html(
				`<div class="text-muted" style="padding: 48px 0; text-align: center">${frappe.utils.escape_html(
					__("The Web App home could not load: {0}", [err.message || err]),
				)}</div>`,
			);
		});
};

frappe.pages["web-app"].on_page_show = function (wrapper) {
	wrapper.home?.reload?.();
};
