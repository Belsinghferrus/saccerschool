/* Admission popup on the homepage. Shows once per visit. */
(function () {
	'use strict';

	var OPEN_AFTER = 1500; // 1.5 seconds
	var popup = document.getElementById('admission-popup');
	if (!popup || !popup.showModal) return;

	try {
		if (sessionStorage.getItem('admissionSeen')) return;
	} catch (e) { /* storage blocked: show it anyway */ }

	popup.querySelector('.admit-close').addEventListener('click', function () { popup.close(); });

	// Clicking the dark area outside closes it.
	popup.addEventListener('click', function (event) {
		if (event.target === popup) popup.close();
	});

	setTimeout(function () {
		if (document.body.classList.contains('mobile-menu-visible')) return;
		popup.showModal();
		try { sessionStorage.setItem('admissionSeen', '1'); } catch (e) { }
	}, OPEN_AFTER);
})();