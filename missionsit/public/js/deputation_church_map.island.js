// This source code is freely given for the sake of the gospel (Matthew 10:8)
// and is licensed under MIT No Attribution (MIT-0).
//
// Deputation church map — the Church Directory on a map, for missionaries seeking support.
// Shared by the Mit Deputation Church Map form and the Deputation desk home. The pins come from
// get_church_map in mit_deputation_church_map.py; clicking one opens that church's profile.
//
// Leaflet is the desk's own when it has loaded it (the Geolocation field uses it), otherwise it
// is pulled from esm.sh, the same as the module home's Vue, so no build step is needed. Every
// church is a dot on one canvas, which keeps thousands of them quick without clustering.

const METHOD = "missionsit.mit_deputation.doctype.mit_deputation_church_map.mit_deputation_church_map.get_church_map";
const LEAFLET = "1.9.4";
const PROFILE = "Mit Directory Church";

// The pin's colour says where the reader stands with the church.
const TONES = {
	none: { color: "#2d4e9c", label: __("Not visited") },
	planned: { color: "#a8741c", label: __("Visit planned") },
	visited: { color: "#3e7a5c", label: __("Visited") },
};

const WORLD = [
	[-60, -180],
	[84, 180],
];

let leaflet = null;

async function loadLeaflet() {
	if (window.L?.map) return window.L;
	if (leaflet) return leaflet;
	ensureStylesheet("mit-leaflet-css", `https://esm.sh/leaflet@${LEAFLET}/dist/leaflet.css`);
	leaflet = import(`https://esm.sh/leaflet@${LEAFLET}`).then((mod) => mod.default || mod);
	return leaflet;
}

function ensureStylesheet(id, href) {
	if (document.getElementById(id)) return;
	const link = document.createElement("link");
	link.id = id;
	link.rel = "stylesheet";
	link.href = href;
	document.head.appendChild(link);
}

// The map's own few styles, once per page.
const STYLES = `
.mit-dcm__map { width: 100%; border-radius: var(--border-radius-md, 8px); border: 1px solid var(--border-color, #e2e6e9); background: #f2f3f0; isolation: isolate; z-index: 0; }
.mit-dcm__status { padding: 24px 0; text-align: center; }
.mit-dcm__legend { display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: center; padding: 10px 2px 0; font-size: var(--text-sm, 13px); }
.mit-dcm__total { font-weight: 600; }
.mit-dcm__key { display: inline-flex; align-items: center; gap: 6px; }
.mit-dcm__dot { width: 10px; height: 10px; border-radius: 50%; border: 1.5px solid #fff; box-shadow: 0 0 0 1px rgba(20, 33, 61, 0.25); }
.mit-dcm__tip { line-height: 1.45; }
.mit-dcm__hint { color: #6b7280; font-size: 11px; }
.leaflet-interactive { cursor: pointer; }
`;

function ensureStyles() {
	if (document.getElementById("mit-dcm-css")) return;
	const style = document.createElement("style");
	style.id = "mit-dcm-css";
	style.textContent = STYLES;
	document.head.appendChild(style);
}

function escape(text) {
	return frappe.utils.escape_html(text == null ? "" : String(text));
}

function place(c) {
	return [c.city, c.state_province, c.country].filter(Boolean).join(", ");
}

function tooltip(c) {
	const lines = [`<strong>${escape(c.name)}</strong>`];
	if (c.pastor_name) lines.push(escape(__("Pastor {0}", [c.pastor_name])));
	if (place(c)) lines.push(escape(place(c)));
	if (c.visit) {
		const when = c.visit.date ? frappe.datetime.str_to_user(c.visit.date) : "";
		const what = c.visit.status === "Planned" ? __("Visit planned {0}", [when]) : __("Last visit {0}", [when]);
		lines.push(escape(c.visit.outcome ? `${what} · ${__(c.visit.outcome)}` : what));
	}
	if (c.accommodations?.length) lines.push(escape(c.accommodations.map((a) => __(a)).join(", ")));
	lines.push(`<span class="mit-dcm__hint">${escape(c.last_verified ? __("Verified") : __("Not verified yet"))} · ${escape(__("Click to open the profile"))}</span>`);
	return lines.join("<br>");
}

function openProfile(c, newTab) {
	if (!c.id) return;
	if (newTab) window.open(frappe.utils.get_form_link(PROFILE, c.id), "_blank");
	else frappe.set_route("Form", PROFILE, c.id);
}

/**
 * Mount the church map into *target*.
 *
 * options.height    the map's height (CSS), default 32rem
 * options.filters   { view, accommodation, visits } as the form's fields name them
 * options.compact   true on the desk home: hide the whole block unless the map is for the reader
 * options.onLoad    called with the server's reply after each load
 *
 * Returns { reload(filters), destroy() }.
 */
export function mount(target, options = {}) {
	const el = typeof target === "string" ? document.querySelector(target) : target;
	ensureStyles();
	el.classList.add("mit-dcm");
	el.innerHTML = `
		<div class="mit-dcm__status text-muted">${escape(__("Loading the church map…"))}</div>
		<div class="mit-dcm__map" style="height: ${options.height || "32rem"}" hidden></div>
		<div class="mit-dcm__legend" hidden></div>`;
	const status = el.querySelector(".mit-dcm__status");
	const box = el.querySelector(".mit-dcm__map");
	const legend = el.querySelector(".mit-dcm__legend");

	let L = null;
	let map = null;
	let layer = null;
	let resize = null;
	let filters = { ...(options.filters || {}) };
	let loadId = 0;

	function say(text) {
		status.hidden = !text;
		status.textContent = text || "";
	}

	function ensureMap() {
		if (map) return;
		box.hidden = false;
		map = L.map(box, {
			center: [24, 10],
			zoom: 2,
			zoomSnap: 0.25,
			maxZoom: 18,
			maxBounds: L.latLngBounds(WORLD).pad(0.05),
			maxBoundsViscosity: 1,
			wheelPxPerZoomLevel: 90,
		});
		L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
			maxZoom: 19,
			noWrap: true,
			attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
		}).addTo(map);
		resize = new ResizeObserver(() => map.invalidateSize());
		resize.observe(box);
	}

	function draw(churches) {
		layer?.remove();
		const renderer = L.canvas({ padding: 0.5, tolerance: 4 });
		layer = L.featureGroup(
			churches.map((c) => {
				const tone = TONES[c.visit_state] || TONES.none;
				const marker = L.circleMarker([c.lat, c.lng], {
					renderer,
					radius: c.visit_state === "none" ? 5 : 6,
					weight: 1.5,
					color: "#ffffff",
					fillColor: tone.color,
					fillOpacity: 1,
				}).bindTooltip(tooltip(c), { direction: "top", offset: [0, -6], className: "mit-dcm__tip" });
				marker.on("click", (event) => {
					const e = event.originalEvent || {};
					openProfile(c, e.metaKey || e.ctrlKey);
				});
				return marker;
			}),
		).addTo(map);
		const bounds = layer.getBounds();
		if (!churches.length || !bounds.isValid()) map.setView([24, 10], 2);
		else if (bounds.getEast() - bounds.getWest() > 180) map.setView([24, 10], 2);
		else map.fitBounds(bounds, { padding: [24, 24], maxZoom: 11 });
	}

	function drawLegend(data) {
		const counts = { none: 0, planned: 0, visited: 0 };
		for (const c of data.churches) counts[c.visit_state] = (counts[c.visit_state] || 0) + 1;
		legend.hidden = false;
		legend.innerHTML = [
			`<span class="mit-dcm__total">${escape(
				data.churches.length === 1 ? __("1 church") : __("{0} churches", [data.churches.length.toLocaleString()]),
			)}</span>`,
			...Object.entries(TONES).map(
				([key, t]) =>
					`<span class="mit-dcm__key"><span class="mit-dcm__dot" style="background:${t.color}"></span>${escape(t.label)} <span class="text-muted">${counts[key].toLocaleString()}</span></span>`,
			),
		].join("");
	}

	async function load() {
		const id = ++loadId;
		say(__("Loading the church map…"));
		let data;
		try {
			[L, data] = await Promise.all([L || loadLeaflet(), frappe.xcall(METHOD, filters, "GET")]);
		} catch (err) {
			if (id !== loadId) return;
			say(__("The church map could not load: {0}", [err.message || err]));
			return;
		}
		if (id !== loadId) return;
		options.onLoad?.(data);
		if (data.access !== "ok") {
			box.hidden = true;
			legend.hidden = true;
			if (options.compact && data.access === "not_for_you") {
				el.hidden = true;
				return;
			}
			say(
				data.message ||
					__("The church map is for missionaries raising support, to share what each has gathered from the churches they visit."),
			);
			return;
		}
		el.hidden = false;
		ensureMap();
		draw(data.churches);
		drawLegend(data);
		say(data.churches.length ? "" : __("No church with a map location matches these filters."));
		// The box may have been laid out while hidden.
		setTimeout(() => map.invalidateSize(), 0);
	}

	load();

	return {
		reload(next) {
			if (next) filters = { ...filters, ...next };
			return load();
		},
		destroy() {
			loadId++;
			resize?.disconnect();
			map?.remove();
			map = null;
		},
	};
}
