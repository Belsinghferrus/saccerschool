/* Share buttons on blog posts. */
(function () {
	'use strict';

	document.querySelectorAll('.share').forEach(function (bar) {
		var title = bar.dataset.title;
		var url = bar.dataset.url;
		var status = bar.querySelector('.share-status');
		var more = bar.querySelector('.js-share');

		bar.querySelector('.js-copy').addEventListener('click', function () {
			var done = function () { status.textContent = 'Link copied'; };
			var failed = function () { window.prompt('Copy this link:', url); };
			if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, failed);
			else failed();
		});

		// Phones can open their own share menu (Instagram, Messages and more).
		if (navigator.share) {
			more.hidden = false;
			more.addEventListener('click', function () {
				navigator.share({ title: title, url: url }).catch(function () { });
			});
		}
	});
})();
