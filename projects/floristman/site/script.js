const menu = document.querySelector('.menu');
const navigation = document.querySelector('#navigation');
const compact = window.matchMedia?.('(max-width: 768px)');

if (menu && navigation && compact?.addEventListener) {
  function setMenu(open) {
    navigation.hidden = compact.matches && !open;
    menu.setAttribute('aria-expanded', String(open));
    menu.textContent = open ? 'Menüyü kapat' : 'Menü';
  }

  function syncMenu() {
    if (compact.matches) {
      menu.hidden = false;
      if (navigation.contains(document.activeElement)) menu.focus();
      setMenu(false);
    } else {
      setMenu(false);
      if (document.activeElement === menu) navigation.querySelector('a')?.focus();
      menu.hidden = true;
    }
  }

  menu.addEventListener('click', () => setMenu(navigation.hidden));
  navigation.addEventListener('click', (event) => {
    const link = event.target?.closest?.('a');
    if (!compact.matches || !link) return;
    const target = link.hash && document.getElementById(link.hash.slice(1));
    if (target) {
      if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
      target.focus({ preventScroll: true });
    } else {
      menu.focus();
    }
    setMenu(false);
  });

  document.querySelector('.header')?.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape' || menu.getAttribute('aria-expanded') !== 'true') return;
    event.preventDefault();
    menu.focus();
    setMenu(false);
  });

  compact.addEventListener('change', syncMenu);
  syncMenu();
}

document.querySelectorAll('.photo img').forEach((image) => {
  const showFallback = () => {
    image.hidden = true;
    const caption = image.closest('figure')?.querySelector('figcaption');
    if (caption) caption.textContent = `Görsel yüklenemedi — ${image.alt}. Temsili kompozisyon.`;
  };
  image.addEventListener('error', showFallback);
  if (image.complete && !image.naturalWidth) showFallback();
});
