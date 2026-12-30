/* SACCER WhatsApp chat popup. Loaded on every page. */
(function () {
	'use strict';

	var NUMBER = '919042473089';
	var OPEN_AFTER = 5000; // 5 seconds
	var QUESTIONS = [
		['Admissions', 'Hello, I would like to know about admissions at SACCER School.'],
		['Fees', 'Hello, I would like to know about the fees at SACCER School.'],
		['School bus', 'Hello, I would like to know about the school bus routes.'],
		['Visit the school', 'Hello, I would like to visit SACCER School. When can I come?']
	];

	var style = document.createElement('style');
	style.textContent =
		'.wa-chat{position:fixed;right:56px;bottom:156px;z-index:995;width:330px;overflow:hidden;background:#efe9e0;border-radius:16px;box-shadow:0 12px 40px rgba(0,0,0,.28);font-size:15px;line-height:1.45;visibility:hidden;opacity:0;transform:translateY(16px);transition:opacity .25s,transform .25s,visibility .25s}' +
		'.wa-chat.is-open{visibility:visible;opacity:1;transform:none}' +
		'.wa-head{display:flex;align-items:center;gap:10px;padding:10px 8px 10px 14px;background:#0b5c34;color:#fff}' +
		'.wa-head i{font-size:26px}.wa-head strong{display:block;color:#fff;font-size:16px}.wa-head small{color:#fff;font-size:13px}' +
		'.wa-close{margin-left:auto;width:44px;height:44px;background:none;border:0;color:#fff;font-size:26px;line-height:1;cursor:pointer}' +
		'.wa-body{padding:16px 14px}' +
		'.wa-msg{margin:0 0 12px;padding:10px 12px;background:#fff;color:#222;border-radius:0 12px 12px 12px}' +
		'.wa-options{display:flex;flex-wrap:wrap;gap:8px}' +
		'.wa-options button{min-height:44px;padding:0 14px;background:#fff;color:#0b5c34;border:1px solid #0b5c34;border-radius:22px;font-weight:600;cursor:pointer}' +
		'.wa-options button:hover{background:#0b5c34;color:#fff}' +
		'.wa-form{display:flex;gap:8px;padding:10px;background:#fff}' +
		'.wa-form input{flex:1;min-width:0;height:44px;padding:0 14px;border:1px solid #8a8a8a;border-radius:22px;font-size:16px;color:#222;background:#fff}' +
		'.wa-form button{flex:none;width:44px;height:44px;border:0;border-radius:50%;background:#0b7a3e;color:#fff;font-size:17px;cursor:pointer}' +
		'.wa-chat button:focus-visible,.wa-chat input:focus-visible{outline:3px solid #ffc107;outline-offset:1px}' +
		'@media(max-width:991px){.wa-chat{right:12px;bottom:140px;width:min(330px,calc(100vw - 24px))}}' +
		'@media(prefers-reduced-motion:reduce){.wa-chat{transition:none}}';
	document.head.appendChild(style);

	var chat = document.createElement('div');
	chat.className = 'wa-chat';
	chat.setAttribute('role', 'dialog');
	chat.setAttribute('aria-label', 'WhatsApp chat with the school');
	chat.innerHTML =
		'<div class="wa-head"><i class="fa-brands fa-whatsapp"></i><div><strong>SACCER School</strong><small>Chat with us on WhatsApp</small></div>' +
		'<button type="button" class="wa-close" aria-label="Close chat">&times;</button></div>' +
		'<div class="wa-body"><p class="wa-msg">Hello! 👋 Welcome to SACCER School. What would you like to know?</p><div class="wa-options"></div></div>' +
		'<form class="wa-form"><input type="text" placeholder="Type your message" aria-label="Your message" required>' +
		'<button type="submit" aria-label="Send on WhatsApp"><i class="fa-solid fa-paper-plane"></i></button></form>';
	document.body.appendChild(chat);

	var input = chat.querySelector('input');

	// Remember for this visit, so it pops up only once.
	function seen(save) {
		try {
			if (save) sessionStorage.setItem('waChatSeen', '1');
			return sessionStorage.getItem('waChatSeen') === '1';
		} catch (e) { return false; }
	}

	function open() { chat.classList.add('is-open'); seen(true); }
	function close() { chat.classList.remove('is-open'); }

	function send(text) {
		var url = 'https://wa.me/' + NUMBER + '?text=' + encodeURIComponent(text);
		if (!window.open(url, '_blank')) window.location.href = url;
		close();
	}

	QUESTIONS.forEach(function (question) {
		var button = document.createElement('button');
		button.type = 'button';
		button.textContent = question[0];
		button.addEventListener('click', function () { send(question[1]); });
		chat.querySelector('.wa-options').appendChild(button);
	});

	chat.querySelector('.wa-close').addEventListener('click', close);
	chat.querySelector('.wa-form').addEventListener('submit', function (event) {
		event.preventDefault();
		if (!input.value.trim()) return;
		send(input.value.trim());
		input.value = '';
	});
	document.addEventListener('keydown', function (event) { if (event.key === 'Escape') close(); });

	// The sticky WhatsApp button opens and closes the chat.
	document.addEventListener('click', function (event) {
		if (!event.target.closest('.qb-whatsapp')) return;
		event.preventDefault();
		if (chat.classList.contains('is-open')) close(); else open();
	});

	// Open by itself, but never over the menu or while someone is filling in a form.
    function autoOpen() {
		// Wait until the admission popup is closed.
		if (document.querySelector('dialog[open]')) { setTimeout(autoOpen, OPEN_AFTER); return; }
		var typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName);
		var menuOpen = document.body.classList.contains('mobile-menu-visible');
		if (!seen() && !typing && !menuOpen) open();
	}
	setTimeout(autoOpen, OPEN_AFTER);
})();