// This source code is freely given for the sake of the gospel (Matthew 10:8)
// and is licensed under MIT No Attribution (MIT-0).

// Configs home: the desk page that mounts the shared module home island. What it shows comes
// from get_home in configs.py; how it looks lives in public/js/module_home.island.js.

frappe.pages["configs"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Configs"),
		single_column: true,
	});
	const version = Date.now();
	const mountPoint = $("<div></div>").appendTo(page.body)[0];

	import(`/assets/missionsit/js/module_home.island.js?v=${version}`)
		.then((mod) => {
			wrapper.home = mod.mount(mountPoint, {
				method: "missionsit.mit_configs.page.configs.configs.get_home",
				module: "configs",
				title: __("Configs"),
				version,
			});
		})
		.catch((err) => {
			$(mountPoint).html(
				`<div class="text-muted" style="padding: 48px 0; text-align: center">${frappe.utils.escape_html(
					__("The Configs home could not load: {0}", [err.message || err]),
				)}</div>`,
			);
		});
};

frappe.pages["configs"].on_page_show = function (wrapper) {
	wrapper.home?.reload?.();
};
