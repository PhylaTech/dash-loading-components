// Header search: ⌘K / Ctrl+K (or "/") focuses it; typing filters the index
// the page embeds; arrows move, Enter opens, Escape closes. Results are
// plain anchors, navigated through history so Dash re-renders without a
// reload.
(function () {
  const isMac = 'mac' in document.documentElement.dataset;  // set in <head>
  let entries = [];
  let active = -1;

  const results = () => document.getElementById('site-search-results');
  const input = () => document.getElementById('site-search');

  const go = (href) => {
    close();
    // The box is a React-controlled input: set it the way a keystroke would.
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(input(), '');
    input().dispatchEvent(new Event('input', {bubbles: true}));
    input().blur();
    history.pushState({}, '', href);
    window.dispatchEvent(new PopStateEvent('popstate'));
  };

  const close = () => {
    const list = results();
    if (!list) return;
    list.hidden = true;
    unmountAiRoots();
    list.replaceChildren();
    if (previews) previews.disconnect();
    input().setAttribute('aria-expanded', 'false');
    active = -1;
  };

  // A small live preview beside each result. A couple of loaders per family are
  // in the page, hidden, as brand-mark slots: clone those. loadersz is not (its
  // canvases never stop animating), so it is made on the spot, and so is an
  // ai_spinner (a React root, since it has no element). What has neither (m3,
  // thinking_orbs, robot_heads, agent_orbs and benday draw from React, so there is no element to
  // create here; a few loaders overflow the slot) gets its family icon, which is
  // also what library and page rows show.
  const iconFor = (href) => {
    const family = href.match(/^\/(?:c\/([^/]+)\/.*|#family-(.+))$/);
    return (family && (family[1] || family[2])) || (href === '/credits' ? 'credits' : 'overview');
  };
  const aiRoots = [];
  const unmountAiRoots = () => aiRoots.splice(0).forEach((r) => setTimeout(() => r.unmount()));
  const preview = (slot, href) => {
    const detail = href.match(/^\/c\/([^/]+)\/(.+)$/);
    if (detail && detail[1] === 'loadersz') {
      const el = document.createElement('loadersz-loader');
      el.setAttribute('state', decodeURIComponent(detail[2]));
      el.setAttribute('size', '22');
      return slot.append(el);
    }
    // ai_spinner is a React component with no element to create: mount one.
    const lib = window.dash_loading_components;
    if (detail && detail[1] === 'ai_spinner' && lib && window.ReactDOM && window.ReactDOM.createRoot) {
      const root = window.ReactDOM.createRoot(slot);
      aiRoots.push(root);
      return root.render(window.React.createElement(
        lib.AiSpinnerSpinner, {set: decodeURIComponent(detail[2]), size: 22}));
    }
    const mark = detail && document.querySelector(
      `.dlc-brand-mark .dlc-mark[data-family="${CSS.escape(detail[1])}"][data-name="${CSS.escape(decodeURIComponent(detail[2]))}"]`);
    if (mark) {
      const copy = mark.cloneNode(true);
      copy.hidden = false;
      copy.classList.remove('is-entering', 'is-leaving');
      return slot.append(copy);
    }
    const icon = document.createElement('span');
    icon.className = `dlc-icon dlc-icon-${iconFor(href)}`;
    slot.append(icon);
  };
  // Only rows scrolled into view get one, so a long result list stays cheap.
  let previews = null;
  const showPreviews = (slots) => {
    previews && previews.disconnect();
    previews = new IntersectionObserver((seen) => seen.forEach((entry) => {
      if (!entry.isIntersecting) return;
      previews.unobserve(entry.target);
      preview(entry.target, entry.target.parentElement.getAttribute('href'));
    }), {root: results()});
    slots.forEach((slot) => previews.observe(slot));
  };

  const render = (query) => {
    const list = results();
    if (!list) return;
    const q = query.trim().toLowerCase();
    if (!q) return close();
    const hits = entries.filter((e) => (e.title + ' ' + e.group).toLowerCase().includes(q)).slice(0, 40);
    unmountAiRoots();
    list.replaceChildren(...hits.map((e, i) => {
      const a = document.createElement('a');
      a.href = e.href;
      a.className = 'dlc-search-option';
      a.setAttribute('role', 'option');
      a.dataset.index = i;
      a.innerHTML = `<span class="dlc-search-preview" aria-hidden="true"></span><span class="dlc-search-title"></span><span class="dlc-search-group"></span>`;
      a.children[1].textContent = e.title;
      a.lastChild.textContent = e.group;
      a.addEventListener('mousedown', (ev) => { ev.preventDefault(); go(e.href); });
      return a;
    }));
    showPreviews(list.querySelectorAll('.dlc-search-preview'));
    if (!hits.length) {
      const empty = document.createElement('div');
      empty.className = 'dlc-search-empty';
      empty.textContent = 'No components match';
      list.append(empty);
    }
    list.hidden = false;
    input().setAttribute('aria-expanded', 'true');
    highlight(hits.length ? 0 : -1);
  };

  const highlight = (i) => {
    const options = results().querySelectorAll('.dlc-search-option');
    active = options.length ? (i + options.length) % options.length : -1;
    options.forEach((o, k) => o.toggleAttribute('data-active', k === active));
    if (active >= 0) options[active].scrollIntoView({block: 'nearest'});
  };

  document.addEventListener('input', (event) => {
    if (event.target.id !== 'site-search') return;
    if (!entries.length) {
      const index = document.getElementById('site-search-index');
      entries = index ? JSON.parse(index.dataset.index) : [];
    }
    render(event.target.value);
  });
  // dcc.Input takes no ARIA props, so the combobox role is added here.
  new MutationObserver((_records, observer) => {
    const search = input();
    if (!search) return;
    search.setAttribute('role', 'combobox');
    search.setAttribute('aria-label', 'Search components');
    search.setAttribute('aria-expanded', 'false');
    search.setAttribute('aria-controls', 'site-search-results');
    search.setAttribute('aria-autocomplete', 'list');
    observer.disconnect();
  }).observe(document.documentElement, {childList: true, subtree: true});
  document.addEventListener('focusout', (event) => {
    if (event.target.id === 'site-search') setTimeout(close, 0);
  });
  document.addEventListener('keydown', (event) => {
    if (event.target.id !== 'site-search') return;
    const options = results().querySelectorAll('.dlc-search-option');
    if (event.key === 'ArrowDown' && options.length) { event.preventDefault(); highlight(active + 1); }
    if (event.key === 'ArrowUp' && options.length) { event.preventDefault(); highlight(active - 1); }
    if (event.key === 'Enter' && active >= 0) { event.preventDefault(); go(options[active].getAttribute('href')); }
    if (event.key === 'Escape') { close(); event.target.blur(); }
  });

  document.addEventListener('keydown', (event) => {
    const search = input();
    if (!search) return;
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)
      || document.activeElement.isContentEditable;
    const chord = event.key.toLowerCase() === 'k' && (isMac ? event.metaKey : event.ctrlKey);
    if (chord || (event.key === '/' && !typing)) {
      event.preventDefault();
      search.focus();
      search.select();
    }
  });

  // Dash renders the page after the browser has already tried to jump to the
  // URL's #fragment, so /#family-premium (the breadcrumbs) landed at the top.
  // Jump once the target exists, once per URL.
  let lastHashUrl = null;
  new MutationObserver(() => {
    if (!location.hash || location.href === lastHashUrl) return;
    const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (!target) return;
    lastHashUrl = location.href;
    target.scrollIntoView({block: 'start'});
  }).observe(document.documentElement, {childList: true, subtree: true});

  // Keep the current component's nav link in view, its family and category open. Arriving on /c/epic/...
  // from a search or a shared link otherwise leaves it 100 rows below the fold.
  let lastPath = null;
  new MutationObserver(() => {
    if (location.pathname === lastPath) return;
    const active = document.querySelector('#dlc-navbar a[data-active]');
    if (!active || !active.getAttribute('href').endsWith(location.pathname)) return;
    lastPath = location.pathname;
    // Families and categories start closed; open the ones holding this link.
    for (let d = active.closest('details'); d; d = d.parentElement.closest('details')) d.open = true;
    active.scrollIntoView({block: 'nearest'});
  }).observe(document.documentElement, {subtree: true, attributes: true, attributeFilter: ['data-active']});

  // Overview families past the first start as ghost cards; ask the server for
  // the real ones when a family nears the viewport (see fill_family).
  const lazy = new IntersectionObserver((seen) => seen.forEach((entry) => {
    if (!entry.isIntersecting) return;
    lazy.unobserve(entry.target);
    window.dash_clientside.set_props({type: 'family-lazy', key: entry.target.dataset.key}, {data: 1});
  }), {rootMargin: '900px 0px'});
  new MutationObserver(() => {
    document.querySelectorAll('.dlc-lazy:not([data-watched])').forEach((el) => {
      el.dataset.watched = '1';
      lazy.observe(el);
    });
  }).observe(document.documentElement, {childList: true, subtree: true});

  // Color control: text field, native picker and swatch stay in step.
  window.dash_clientside = Object.assign({}, window.dash_clientside, {
    dlc: {
      syncColor(picked, typed) {
        const noUpdate = window.dash_clientside.no_update;
        const trigger = window.dash_clientside.callback_context.triggered[0] || {};
        const fromPicker = trigger.prop_id.includes('color-swatch');
        const value = fromPicker ? picked : (typed || '').trim();
        const hex = /^#[0-9a-fA-F]{6}$/.test(value) ? value : noUpdate;
        return [fromPicker ? picked : noUpdate, hex, {'--chip': value || 'transparent'}];
      },
    },
  });

  // Brand mark: a random loader every few seconds, sliding in from below.
  // Hero carousel: featured loaders in order, auto-advancing, paused while
  // hovered. Both work on stacked elements already in the page.
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const swap = (items, from, to, axis) => {
    if (from === to) return;
    const leaving = items[from], entering = items[to];
    entering.hidden = false;
    if (!reduced && leaving) {
      leaving.classList.add('is-leaving');
      entering.classList.add('is-entering');
      setTimeout(() => {
        leaving.hidden = true;
        leaving.classList.remove('is-leaving');
        entering.classList.remove('is-entering');
      }, 440);
    } else if (leaving) {
      leaving.hidden = true;
    }
  };

  const cycleMark = () => {
    const marks = document.querySelectorAll('.dlc-brand-mark .dlc-mark');
    if (!marks.length) return;
    let current = [...marks].findIndex((m) => !m.hidden);
    if (current < 0) { current = Math.floor(Math.random() * marks.length); marks[current].hidden = false; }
    setInterval(() => {
      let next = Math.floor(Math.random() * (marks.length - 1));
      if (next >= current) next += 1;
      swap(marks, current, next);
      current = next;
    }, 4000);
  };

  const carousel = () => {
    const root = document.querySelector('.dlc-hero-carousel');
    if (!root || root.dataset.ready) return;
    root.dataset.ready = '1';
    const slides = root.querySelectorAll('.dlc-slide');
    const dots = root.querySelector('.dlc-carousel-dots');
    dots.replaceChildren(...[...slides].map(() => document.createElement('i')));
    let current = 0, timer;
    const show = (i) => {
      const next = (i + slides.length) % slides.length;
      swap(slides, current, next);
      current = next;
      dots.querySelectorAll('i').forEach((d, k) => d.classList.toggle('is-active', k === current));
    };
    // Under reduced motion the arrows still work; the page just stops moving on its own.
    const start = () => { clearInterval(timer); if (!reduced) timer = setInterval(() => show(current + 1), 5000); };
    slides[0].hidden = false;
    show(0);
    start();
    root.querySelectorAll('.dlc-carousel-btn').forEach((b) => b.addEventListener('click', () => { show(current + +b.dataset.step); start(); }));
    root.addEventListener('mouseenter', () => clearInterval(timer));
    root.addEventListener('mouseleave', start);
  };

  let markStarted = false;
  new MutationObserver(() => {
    if (!markStarted && document.querySelector('.dlc-brand-mark .dlc-mark')) { markStarted = true; cycleMark(); }
    carousel();
  }).observe(document.documentElement, {childList: true, subtree: true});
})();
