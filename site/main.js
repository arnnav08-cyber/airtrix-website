/* AIRTRIX: phone menu, and the Netlify contact form */
{
  const $ = s => document.querySelector(s), nav = $('#nav'), menu = $('#menu');
  const setMenu = on => { nav.classList.toggle('open', on); menu.setAttribute('aria-expanded', on); };
  menu.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
  nav.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { setMenu(false); menu.focus(); } });

  const pages = [...document.querySelectorAll('main[data-page]')], preview = pages.length > 0;
  const form = $('#partner-form');
  if (form) form.addEventListener('submit', async e => {
    e.preventDefault();
    const status = form.querySelector('.form-status'), button = form.querySelector('button');
    if (preview) { status.textContent = 'This is a preview, so your message was not sent. The form works on the live site.'; return; }
    button.disabled = true; status.textContent = 'Sending…';
    try {
      const reply = await fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(new FormData(form)).toString() });
      if (!reply.ok) throw new Error(reply.status);
      form.reset(); status.textContent = 'Message sent. Thank you for contacting AIRTRIX.';
    } catch (err) { status.textContent = 'Your message could not be sent. Please try again, or use the contact details below.'; }
    button.disabled = false;
  });

  /* The preview holds every page in one file and switches on the address hash. */
  if (preview) {
    const show = () => {
      const want = location.hash.slice(1); if (want === 'main') return;
      const target = want && document.getElementById(want), page = pages.find(p => p.dataset.page === want) || (target && target.closest('main')) || pages[0];
      pages.forEach(p => { p.hidden = p !== page; });
      nav.querySelectorAll('a:not(.btn)').forEach(a => a.hash === '#' + page.dataset.page ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
      target ? target.scrollIntoView() : scrollTo(0, 0);
    };
    addEventListener('hashchange', show); show();
  }
}
