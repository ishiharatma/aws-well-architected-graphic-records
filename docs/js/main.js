// 共通スクリプト: トップへ戻るボタン / スクロール連動のカード出現
document.addEventListener('DOMContentLoaded', () => {
  // トップへ戻るボタン
  const btn = document.getElementById('scroll-to-top');
  if (btn) {
    const toggle = () => btn.classList.toggle('show', window.scrollY > 300);
    window.addEventListener('scroll', toggle, { passive: true });
    toggle();
    btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  }

  // スクロールに連動したカードの出現 (IntersectionObserver 非対応環境では即表示)
  const targets = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) {
    targets.forEach((el) => el.classList.add('visible'));
    return;
  }
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting) {
        e.target.classList.add('visible');
        io.unobserve(e.target);
      }
    });
  }, { threshold: 0.08 });
  targets.forEach((el) => io.observe(el));
});
