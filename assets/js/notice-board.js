/* Shows the notices from notices.js. You do not need to edit this file. */
(function () {
	'use strict';

	var ICONS = { exam: 'fa-file-pen', holiday: 'fa-umbrella-beach', circular: 'fa-bullhorn', event: 'fa-calendar-day', admission: 'fa-user-plus' };
	var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
	var NEW_DAYS = 7; // days a notice is marked "New"
	var HOME_COUNT = 3; // notices shown on the homepage

	var home = document.getElementById('home-notices');
	var page = document.getElementById('all-notices');
	if ((!home && !page) || !Array.isArray(window.NOTICES)) return;

	var today = new Date();
	today.setHours(0, 0, 0, 0);

	function parse(value) {
		var m = /^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec(String(value || '').trim());
		if (!m) return null;
		var d = new Date(+m[1], +m[2] - 1, +m[3]);
		return d.getMonth() === +m[2] - 1 ? d : null; // rejects dates like 31 Feb
	}

	var all = window.NOTICES.filter(function (n) {
		if (!n || !n.title || !parse(n.date)) {
			if (n) console.warn('Notice skipped: check its title and date (YYYY-MM-DD).', n);
			return false;
		}
		return true;
	}).map(function (n) {
		var date = parse(n.date), until = parse(n.until);
		var age = Math.round((today - date) / 86400000);
		return {
			date: date, title: n.title, text: n.text, file: n.file, pin: !!n.pin,
			type: String(n.type || 'Circular').trim(),
			past: !!until && until < today,
			isNew: age >= 0 && age < NEW_DAYS
		};
	}).sort(function (a, b) { return (b.pin - a.pin) || (b.date - a.date); });

	var current = all.filter(function (n) { return !n.past; });
	var past = all.filter(function (n) { return n.past; }).sort(function (a, b) { return b.date - a.date; });

	function el(tag, className, text) {
		var node = document.createElement(tag);
		if (className) node.className = className;
		if (text) node.textContent = text;
		return node;
	}

	function icon(name) {
		var i = el('i', 'fa-solid ' + name);
		i.setAttribute('aria-hidden', 'true');
		return i;
	}

	function card(n) {
		var item = el('article', 'notice' + (n.pin && !n.past ? ' is-pinned' : ''));
		var date = el('time', 'notice-date');
		var two = function (x) { return (x < 10 ? '0' : '') + x; };
		date.dateTime = n.date.getFullYear() + '-' + two(n.date.getMonth() + 1) + '-' + two(n.date.getDate());
		date.appendChild(el('b', '', String(n.date.getDate())));
		date.appendChild(el('span', '', MONTHS[n.date.getMonth()] + ' ' + n.date.getFullYear()));
		item.appendChild(date);

		var body = el('div', 'notice-body');
		var meta = el('p', 'notice-type');
		meta.appendChild(icon(ICONS[n.type.toLowerCase()] || ICONS.circular));
		meta.appendChild(document.createTextNode(n.type));
		if (n.isNew && !n.past) meta.appendChild(el('span', 'notice-new', 'New'));
		body.appendChild(meta);
		body.appendChild(el('h3', '', n.title));
		if (n.text) body.appendChild(el('p', 'notice-text', n.text));
		if (n.file) {
			var link = el('a', 'notice-file');
			link.href = n.file;
			link.target = '_blank';
			link.rel = 'noopener';
			link.appendChild(icon('fa-file-arrow-down'));
			link.appendChild(document.createTextNode(/\.pdf$/i.test(n.file) ? 'Open PDF' : 'Open file'));
			link.setAttribute('aria-label', link.textContent + ': ' + n.title);
			body.appendChild(link);
		}
		item.appendChild(body);
		return item;
	}

	function fill(box, list) {
		box.textContent = '';
		list.forEach(function (n) { box.appendChild(card(n)); });
	}

	if (home && current.length) {
		fill(home, current.slice(0, HOME_COUNT));
		home.closest('section').hidden = false;
	}

	if (page) {
		var show = function (type) {
			var list = current.filter(function (n) { return type === 'All' || n.type === type; });
			fill(page, list);
			if (!list.length) page.appendChild(el('p', 'notice-empty', 'There are no current notices. Please check again soon.'));
		};
		var types = current.map(function (n) { return n.type; }).filter(function (t, i, a) { return a.indexOf(t) === i; });
		var filters = document.getElementById('notice-filters');
		if (filters && types.length > 1) {
			['All'].concat(types).forEach(function (type) {
				var button = el('button', '', type);
				button.type = 'button';
				button.setAttribute('aria-pressed', String(type === 'All'));
				button.addEventListener('click', function () {
					filters.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', String(b === button)); });
					show(type);
				});
				filters.appendChild(button);
			});
		}
		show('All');

		var archive = document.getElementById('past-notices');
		if (archive && past.length) {
			fill(archive.querySelector('.notice-list'), past);
			archive.hidden = false;
		}
	}
})();
