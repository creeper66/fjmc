/* 福建方块人同好会 · 站点脚本 */
(function () {
  // 移动端菜单
  var burger = document.querySelector('.burger');
  var nav = document.getElementById('nav');
  if (burger && nav) {
    burger.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') {
        nav.classList.remove('open');
        burger.setAttribute('aria-expanded', 'false');
      }
    });
  }

  // 页头滚动阴影
  var head = document.querySelector('.site-header');
  if (head) {
    var onScroll = function () {
      head.classList.toggle('stuck', window.scrollY > 8);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  // 灯箱：点图集 / 随机照片里的任意一张都能放大
  var lb = document.querySelector('.lb');
  var lbImg = lb ? lb.querySelector('img') : null;
  var hide = function () {
    lb.classList.remove('on');
    lb.setAttribute('aria-hidden', 'true');
    if (lbImg) { lbImg.removeAttribute('src'); }
    document.body.style.overflow = '';
  };
  var open = function (src, alt) {
    if (!lb || !lbImg) return;
    lbImg.src = src;
    lbImg.alt = alt || '';
    lb.classList.add('on');
    lb.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  };
  if (lb) {
    document.addEventListener('click', function (e) {
      var zoom = e.target.closest ? e.target.closest('[data-zoom]') : null;
      if (zoom) {
        e.preventDefault();
        open(zoom.getAttribute('data-zoom'), zoom.getAttribute('data-alt') || zoom.getAttribute('alt') || '');
        return;
      }
      var fig = e.target.closest ? e.target.closest('figure') : null;
      if (!fig) return;
      if (!fig.closest('.gal, .cosrow, .photorow')) return;
      var img = fig.querySelector('img');
      if (!img) return;
      open(img.getAttribute('data-full') || img.src, img.alt);
    });
    lb.addEventListener('click', function (e) {
      if (e.target === lb || e.target.classList.contains('x')) { hide(); }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && lb.classList.contains('on')) { hide(); }
    });
  }

  // 随机照片：cos / scene 每次显示 3 张，可「换一批」
  var SITE = window.SITE_PHOTOS || {};
  var MAX = 3;
  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }
  function roll(box) {
    var dir = box.getAttribute('data-dir') || '';
    var label = box.getAttribute('data-label') || '照片';
    var key = box.id.replace('roll-', '');
    var all = (SITE[key] || []).slice();
    if (!all.length) {
      box.innerHTML = '<p class="roll-empty">还没有照片。把图片放进 ' + dir + ' 后刷新页面。</p>';
      return;
    }
    // 上一批显示过的图，这一次全部排除，保证换一批一定换掉 3 张
    var shown = (box.getAttribute('data-shown') || '').split(',').filter(Boolean);
    var pool = all.filter(function (n) { return shown.indexOf(n) === -1; });
    if (pool.length < MAX) pool = all.slice();  // 总数不够时退回全量
    var picks = shuffle(pool).slice(0, MAX);
    // 若全量里仍然不足，用其他图补齐（避免只有两三张时空缺）
    box.setAttribute('data-shown', picks.join(','));
    var html = '';
    for (var i = 0; i < picks.length; i++) {
      var full = dir + picks[i];
      var thumb = full.replace(/\.jpg$/i, '-sm.jpg');
      html += '<figure><img src="' + thumb + '" alt="' + label + '" loading="lazy" data-full="' + full + '"></figure>';
    }
    box.innerHTML = html;
  }
  var boxes = document.querySelectorAll('.cosrow[id^="roll-"], .photorow[id^="roll-"]');
  boxes.forEach(roll);
  document.querySelectorAll('[data-roll]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var box = document.getElementById('roll-' + btn.getAttribute('data-roll'));
      if (box) roll(box);
    });
  });

  // 年份
  var yr = document.getElementById('yr');
  if (yr) { yr.textContent = new Date().getFullYear(); }
})();
