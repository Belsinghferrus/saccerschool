/* SACCER custom features. Kept separate from the template's script.js. */
(function () {
	'use strict';

	var LABELS = {
		name: 'Name', student_name: 'Student name', target_grade: 'Class applying for',
		dob: 'Date of birth', phone: 'Phone', email: 'Email', message: 'Message'
	};

	function whatsappUrl(form) {
		var lines = [form.dataset.kind + ' from the school website'];
		new FormData(form).forEach(function (value, key) {
			if (LABELS[key] && String(value).trim()) lines.push(LABELS[key] + ': ' + String(value).trim());
		});
		return 'https://wa.me/' + form.dataset.whatsapp + '?text=' + encodeURIComponent(lines.join('\n'));
	}

	document.querySelectorAll('form.js-enquiry').forEach(function (form) {
		var status = form.querySelector('.js-form-status');

		form.addEventListener('submit', function (event) {
			event.preventDefault();
			var url = whatsappUrl(form);
			status.textContent = 'WhatsApp is opening. Press Send there to finish your enquiry.';
			if (!window.open(url, '_blank')) window.location.href = url;
		});
	});
})();