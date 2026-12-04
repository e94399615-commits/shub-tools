/* S-Hub Tools Library: optional, consent-based analytics. No form values sent by this module. */
(function () {
  'use strict';
  const ID = 114877768;
  const KEY = 'shub.analytics.consent.v1';
  const FLAG = 'disableYaCounter' + ID;
  const allowed = new Set(['demo_open','new_map','csv_export','print_request']);
  let active = false;
  let choice = null;
  try { choice = localStorage.getItem(KEY); } catch (_) {}
  window[FLAG] = true;
  function enable() {
    if (active || choice !== 'yes') return;
    window[FLAG] = false;
    window.ym = window.ym || function () { (window.ym.a = window.ym.a || []).push(arguments); };
    window.ym.l = Date.now();
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://mc.yandex.ru/metrika/tag.js';
    document.head.appendChild(script);
    window.ym(ID, 'init', {webvisor:false, clickmap:false, trackLinks:false, trackHash:false, ecommerce:false, accurateTrackBounce:true, disableYtm:true});
    active = true;
  }
  window.shubAnalyticsGoal = function (goal) {
    if (active && choice === 'yes' && allowed.has(goal) && typeof window.ym === 'function') {
      try { window.ym(ID, 'reachGoal', goal); } catch (_) {}
    }
  };
  const style = document.createElement('style');
  style.textContent = '.shub-analytics-notice{margin:12px 0;padding:14px 16px;border:1px solid #bacbd1;border-radius:8px;background:#fff;color:#233c49;font:14px/1.5 system-ui,sans-serif}.shub-analytics-notice p{margin:6px 0}.shub-analytics-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}.shub-analytics-notice button,.shub-analytics-settings{font:inherit;cursor:pointer;background:white;color:#233c49;border:1px solid #465e68;border-radius:6px;padding:8px 12px}.shub-analytics-settings{font-size:13px;margin:12px 0}.shub-analytics-notice a{color:#465e68;text-decoration:underline}@media print{.shub-analytics-notice,.shub-analytics-settings{display:none!important}}';
  document.head.appendChild(style);
  const main = document.querySelector('main') || document.body;
  const notice = document.createElement('aside');
  notice.className = 'shub-analytics-notice';
  notice.setAttribute('aria-label','Настройки аналитики');
  notice.innerHTML = '<strong>Помогите улучшить инструменты S-Hub</strong><p>С вашего разрешения Яндекс Метрика собирает статистику посещений, технические сведения о браузере и события использования инструментов. Для аналитики могут использоваться cookies. Введённые в рабочие карты значения не передаются нашим модулем аналитики; Вебвизор и карты кликов отключены. Вы можете пользоваться всеми инструментами без аналитики.</p><p><a href="https://yandex.ru/legal/confidential/" target="_blank" rel="noopener noreferrer">Политика конфиденциальности Яндекса</a>. Изменить выбор можно внизу страницы.</p>';
  const actions = document.createElement('div');
  actions.className = 'shub-analytics-actions';
  const yes = document.createElement('button');
  yes.type = 'button'; yes.textContent = 'Разрешить аналитику';
  const no = document.createElement('button');
  no.type = 'button'; no.textContent = 'Без аналитики';
  actions.append(yes,no); notice.append(actions);
  const settings = document.createElement('button');
  settings.type = 'button'; settings.className = 'shub-analytics-settings';
  settings.textContent = 'Настройки аналитики';
  const status = document.createElement('p');
  status.setAttribute('aria-live','polite');
  notice.append(status);
  function paint() {
    status.textContent = choice === 'yes' ? 'Текущий выбор: аналитика разрешена.' : choice === 'no' ? 'Текущий выбор: без аналитики.' : '';
  }
  function select(value) {
    const wasActive = active;
    choice = value;
    try { localStorage.setItem(KEY,value); } catch (_) {}
    if (value === 'yes') enable();
    else {
      window[FLAG] = true;
      active = false;
      if (wasActive && typeof window.ym === 'function') {
        try { window.ym(ID,'destruct'); } catch (_) {}
      }
    }
    paint(); notice.hidden = true;
  }
  yes.addEventListener('click',()=>select('yes'));
  no.addEventListener('click',()=>select('no'));
  settings.addEventListener('click',()=>{paint(); notice.hidden = !notice.hidden; if(!notice.hidden) notice.scrollIntoView({block:'nearest'});});
  main.insertBefore(notice,main.firstChild);
  main.append(settings);
  notice.hidden = choice === 'yes' || choice === 'no';
  paint();
  if (choice === 'yes') enable();
  window.addEventListener('storage',function(e) {
    if(e.key===KEY && e.newValue!=='yes'){
      choice='no';window[FLAG]=true;
      if(active && typeof window.ym==='function'){try{window.ym(ID,'destruct');}catch(_){}}
      active=false;paint();
    }
  });
})();