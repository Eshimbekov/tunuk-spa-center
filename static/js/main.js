document.addEventListener('DOMContentLoaded', () => {
  const body = document.body;
  const burger = document.getElementById('burgerBtn');
  const mobileNav = document.getElementById('mobileMenu');
  const menuBackdrop = document.getElementById('menuBackdrop');
  const topbar = document.querySelector('.topbar');
  const progressBar = document.querySelector('.scrollProgress__bar');
  const heroIntro = document.querySelector('.hero-intro');
  const heroContent = document.querySelector('.heroContent');
  const heroVideo = document.querySelector('.heroVideo');

  const openMenu = () => {
    if (!burger || !mobileNav) return;
    burger.classList.add('is-open');
    mobileNav.classList.add('is-open');
    if (menuBackdrop) menuBackdrop.classList.add('is-visible');
    burger.setAttribute('aria-expanded', 'true');
    body.classList.add('menu-open');
  };

  const closeMenu = () => {
    if (!burger || !mobileNav) return;
    burger.classList.remove('is-open');
    mobileNav.classList.remove('is-open');
    if (menuBackdrop) menuBackdrop.classList.remove('is-visible');
    burger.setAttribute('aria-expanded', 'false');
    body.classList.remove('menu-open');
  };

  if (burger && mobileNav) {
    burger.addEventListener('click', (e) => {
      e.stopPropagation();
      mobileNav.classList.contains('is-open') ? closeMenu() : openMenu();
    });

    mobileNav.querySelectorAll('a').forEach((a) => a.addEventListener('click', closeMenu));
    if (menuBackdrop) menuBackdrop.addEventListener('click', closeMenu);

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') closeMenu();
    });
  }

  const currentPath = window.location.pathname.replace(/\/+$/, '') || '/';
  document.querySelectorAll('.nav a').forEach((link) => {
    const href = (link.getAttribute('href') || '/').replace(/\/+$/, '') || '/';
    if (href === currentPath) link.classList.add('is-active');
  });

  const items = document.querySelectorAll('.reveal');
  if (items.length) {
   items.forEach((el) => {
  el.style.transitionDelay = '0ms';
});

    const io = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.14, rootMargin: '0px 0px -8% 0px' });

    items.forEach((el) => io.observe(el));
  }

  document.querySelectorAll('.svcCard, .teamCard, .reviewCard, .adv, .planCard').forEach((card) => {
    card.addEventListener('mousemove', (e) => {
      if (window.innerWidth < 981) return;
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      const rotateY = ((x / rect.width) - 0.5) * 8;
      const rotateX = -((y / rect.height) - 0.5) * 8;
      card.style.setProperty('--mx', `${x}px`);
      card.style.setProperty('--my', `${y}px`);
      card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-8px)`;
    });
    card.addEventListener('mouseleave', () => {
      card.style.transform = '';
    });
  });

  const sliderAmount = (slider) => Math.max(280, Math.floor(slider.clientWidth * 0.86));

  document.querySelectorAll('[data-slider-prev]').forEach((button) => {
    button.addEventListener('click', () => {
      const slider = document.getElementById(button.dataset.sliderPrev);
      if (!slider) return;
      slider.scrollBy({ left: -sliderAmount(slider), behavior: 'smooth' });
    });
  });

  document.querySelectorAll('[data-slider-next]').forEach((button) => {
    button.addEventListener('click', () => {
      const slider = document.getElementById(button.dataset.sliderNext);
      if (!slider) return;
      slider.scrollBy({ left: sliderAmount(slider), behavior: 'smooth' });
    });
  });

  document.querySelectorAll('[data-auto-slider]').forEach((slider) => {
    let auto = setInterval(() => {
      const amount = Math.max(320, Math.floor(slider.clientWidth * 0.9));
      const maxScroll = slider.scrollWidth - slider.clientWidth;
      const nextLeft = slider.scrollLeft + amount >= maxScroll - 10 ? 0 : slider.scrollLeft + amount;
      slider.scrollTo({ left: nextLeft, behavior: 'smooth' });
    }, 3600);

    slider.addEventListener('mouseenter', () => clearInterval(auto));
    slider.addEventListener('mouseleave', () => {
      clearInterval(auto);
      auto = setInterval(() => {
        const amount = Math.max(320, Math.floor(slider.clientWidth * 0.9));
        const maxScroll = slider.scrollWidth - slider.clientWidth;
        const nextLeft = slider.scrollLeft + amount >= maxScroll - 10 ? 0 : slider.scrollLeft + amount;
        slider.scrollTo({ left: nextLeft, behavior: 'smooth' });
      }, 3600);
    });
  });

  if (heroIntro) {
    setTimeout(() => heroIntro.classList.add('is-loaded'), 120);
  }

  let ticking = false;
  const updateOnScroll = () => {
    const y = window.scrollY || window.pageYOffset;
    const doc = document.documentElement;
    const max = doc.scrollHeight - window.innerHeight;
    const progress = max > 0 ? (y / max) * 100 : 0;

    if (progressBar) progressBar.style.width = `${progress}%`;
    if (topbar) topbar.classList.toggle('topbar--scrolled', y > 16);
    if (heroContent) heroContent.style.transform = `translateY(${Math.min(y * 0.08, 24)}px)`;
    if (heroVideo) heroVideo.style.transform = `scale(1.04) translateY(${Math.min(y * 0.05, 18)}px)`;

    ticking = false;
  };

  window.addEventListener('scroll', () => {
    if (!ticking) {
      window.requestAnimationFrame(updateOnScroll);
      ticking = true;
    }
  }, { passive: true });

  updateOnScroll();
});
