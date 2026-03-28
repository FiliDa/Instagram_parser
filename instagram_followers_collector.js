// Instagram Followers Collector - JavaScript скрипт для сбора подписчиков
// Запустите этот скрипт в консоли браузера после открытия списка подписчиков

// Сбор всех подписчиков с автоскроллом в диалоге Instagram
(async () => {
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));

  const getAllProfileLinks = () => {
      const dialog = document.querySelector('div[role="dialog"]');
      if (!dialog) return [];
      return Array.from(dialog.querySelectorAll('a[href*="/"]'));
  };

  const findScrollableInDialog = () => {
      const dialog = document.querySelector('div[role="dialog"]');
      if (!dialog) return null;

      const candidates = Array.from(dialog.querySelectorAll('*'));
      for (const el of candidates) {
          const style = getComputedStyle(el);
          const isScrollableY = /(auto|scroll)/i.test(style.overflowY);
          if (!isScrollableY) continue;
          if (el.scrollHeight > el.clientHeight && el.clientHeight > 0) {
              return el;
          }
      }

      const ul = dialog.querySelector('ul');
      if (ul && ul.parentElement) return ul.parentElement;
      return dialog;
  };

  const extractUsername = (href) => {
      try {
          const parts = href.split('/').filter(Boolean);
          const last = parts.pop();
          if (!last) return null;
          if (last.includes('?')) return last.split('?')[0];
          return last;
      } catch {
          return null;
      }
  };

  const usernames = new Set();
  
  // Кинетическая прокрутка с ускорением/торможением через requestAnimationFrame
  const kineticScroll = async (scrollBox, totalDistance) => {
    const direction = totalDistance >= 0 ? 1 : -1;
    const absDist = Math.max(1, Math.abs(totalDistance));
    const duration = 3000 + Math.random() * 2000; // 3-5 секунд на сегмент (~еще на 25% быстрее)
    const startTop = scrollBox.scrollTop;
    const easeInOutCubic = (t) => (t < 0.5) ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
    await new Promise((resolve) => {
      const start = performance.now();
      const frame = (now) => {
        const t = Math.min(1, (now - start) / duration);
        const eased = easeInOutCubic(t);
        const target = startTop + direction * absDist * eased;
        const delta = target - scrollBox.scrollTop;
        const wheel = new WheelEvent('wheel', { deltaY: delta, bubbles: true, cancelable: true });
        scrollBox.dispatchEvent(wheel);
        scrollBox.scrollTop += delta;
        if (t < 1) {
          requestAnimationFrame(frame);
        } else {
          resolve();
        }
      };
      requestAnimationFrame(frame);
    });
  };

  const smoothScrollDown = async (scrollBox) => {
    const remaining = scrollBox.scrollHeight - scrollBox.scrollTop - scrollBox.clientHeight;
    if (remaining <= 0) return;
    // Сегменты ~40-121px (~1.5x быстрее и длиннее)
    const seg = Math.min(remaining, 40 + Math.floor(Math.random() * 81));
    await kineticScroll(scrollBox, seg);
    // Пауза 0.6-2.4с (−40%), имитация чтения
    await simulateMouseOverList(scrollBox);
    await sleep(600 + Math.random() * 1800);
  };

  const smoothScrollUpSmall = async (scrollBox) => {
    // Уменьшаем подъем вверх на ~80%
    const upDistance = 30 + Math.floor(Math.random() * 40);
    await kineticScroll(scrollBox, -upDistance);
  };

  const simulateMouseOverList = async (container) => {
    const rect = container.getBoundingClientRect();
    const px = Math.floor(rect.left + 20 + Math.random() * Math.max(40, rect.width * 0.3));
    const pyStart = Math.floor(rect.top + 40);
    const pyEnd = Math.min(window.innerHeight - 10, rect.bottom - 20);
    const steps = 12 + Math.floor(Math.random() * 10);
    for (let i = 0; i < steps; i++) {
      const t = i / (steps - 1);
      const y = Math.floor(pyStart + t * (pyEnd - pyStart) + Math.sin(t * Math.PI) * 6);
      container.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, clientX: px, clientY: y }));
      container.dispatchEvent(new MouseEvent('mouseover', { bubbles: true, clientX: px, clientY: y }));
      await sleep(10 + Math.random() * 25);
    }
  };
  let scrollAttempts = 0;
  const maxScrollAttempts = 500; // Максимальное количество попыток прокрутки

  const collectNow = () => {
      for (const link of getAllProfileLinks()) {
          const u = extractUsername(link.href);
          if (!u) continue;
          if (/^(explore|reels|direct|accounts|about|legal|privacy|help|emails|p|stories)$/i.test(u)) continue;
          usernames.add(u);
      }
  };

  const scrollBox = findScrollableInDialog();
  if (!scrollBox) {
      console.log('Не удалось найти диалог подписчиков или скроллируемую область. Откройте список подписчиков и попробуйте снова.');
      return {
        followers: [],
        total_followers: 0,
        scroll_attempts: 0,
        done: false,
        reason: 'no_scrollbox'
      };
  }

  console.log('Начало сбора подписчиков...');

  let stableRounds = 0;
  let prevCount = 0;

  // Прогрев: 40-90с с микродействиями
  const warmupTime = 40000 + Math.random() * 50000;
  const warmupStart = performance.now();
  while (performance.now() - warmupStart < warmupTime) {
    await simulateMouseOverList(document.body);
    if (Math.random() < 0.5) await sleep(500 + Math.random() * 1000);
    if (Math.random() < 0.25) await smoothScrollUpSmall(document.scrollingElement || document.body);
    await sleep(700 + Math.random() * 1300);
  }
  collectNow();

  let forcedRetries = 0;
  let scrollPattern = 0; // Счетчик для паттерна 4 вниз, 1 вверх
  let totalScrolls = 0;
  let lastActionWasDown = false;
  let consecutiveNoNewDown = 0; // Подряд вниз без новых
  
  while (true) {
      // Фикс ReferenceError: beforeScroll is not defined
      const beforeScroll = usernames.size;
      totalScrolls++;
      console.log(`📜 Цикл прокрутки ${totalScrolls}, собрано: ${usernames.size} подписчиков`);
      
      // Паттерн прокрутки: 4 вниз (сильных), 1 вверх (средняя)
      const beforeCount = usernames.size;
      if (scrollPattern < 4) {
        // Прокручиваем вниз
        console.log('⬇️ Прокручиваем вниз...');
        await smoothScrollDown(scrollBox);
        scrollPattern++;
        lastActionWasDown = true;
      } else {
        // Третий раз - немного вверх, как будто перечитываем
        console.log('⬆️ Возвращаемся вверх для перечитывания...');
        await smoothScrollUpSmall(scrollBox);
        await sleep(2000 + Math.random() * 3000); // 2-5 сек пауза
        scrollPattern = 0; // Сбрасываем счетчик
        lastActionWasDown = false;
      }

      // Дополнительно: иногда случайно прокручиваем вверх
      if (Math.random() < 0.15) {
        console.log('🔄 Случайная прокрутка вверх...');
        await smoothScrollUpSmall(scrollBox);
        await sleep(1000 + Math.random() * 2000);
      }

      // Случайные действия для имитации человека
      if (Math.random() < 0.3) {
        console.log('🎭 Случайные действия...');
        await simulateMouseOverList(scrollBox);
        await sleep(1000 + Math.random() * 3000);
      }
      
  // Небольшая пауза между шагами: 0-1.2с (−40%)
  const waitTime = Math.random() * 1200;
  console.log(`⏳ Короткая пауза ${Math.round(waitTime/1000)} сек...`);
    await sleep(waitTime);
      
      await simulateMouseOverList(scrollBox);
      collectNow();
      
      const afterScroll = usernames.size;
      scrollAttempts++;

      console.log(`📜 Прокрутка ${scrollAttempts}: собрано ${afterScroll} пользователей (было: ${beforeScroll})`);

      // Проверка прогресса
      if (afterScroll === beforeScroll) {
          stableRounds++;
          console.log(`⚠️ Нет новых пользователей (стабильных итераций: ${stableRounds}/4)`);
          if (lastActionWasDown) {
            consecutiveNoNewDown++;
            console.log(`⬇️⬇️⬇️ Подряд вниз без новых: ${consecutiveNoNewDown}/3`);
          }
      } else {
          stableRounds = 0;
          console.log('✅ Найдены новые подписчики, продолжаем...');
          if (lastActionWasDown) consecutiveNoNewDown = 0;
      }
      // Если три прокрутки вниз подряд не дали новых — делаем сильный доскролл вниз и завершаем при отсутствии новых
      if (consecutiveNoNewDown >= 3) {
          console.log('🏁 3 прокрутки вниз без новых. Делаем сильный доскролл вниз...');
          const beforeForce = usernames.size;
          try {
            scrollBox.scrollTop = scrollBox.scrollHeight;
            await sleep(1500);
            await kineticScroll(scrollBox, Math.min(3000, scrollBox.scrollHeight));
          } catch (e) {}
          await simulateMouseOverList(scrollBox);
          collectNow();
          const afterForce = usernames.size;
          console.log(`📊 После сильного доскролла: ${afterForce} (было: ${beforeForce})`);
          if (afterForce <= beforeForce) {
            console.log('✅ Новых нет и достигнут конец — завершаем сбор.');
            break;
          }
          consecutiveNoNewDown = 0;
      }

      // Проверка достижения конца списка
      const isAtBottom = scrollBox.scrollHeight - scrollBox.scrollTop - scrollBox.clientHeight < 5;
      console.log(`📍 У дна: ${isAtBottom}, стабильных раундов: ${stableRounds}`);
      
      // Усиленная логика остановки: несколько пустых раундов + у дна
      if (isAtBottom && stableRounds >= 4) {
          if (forcedRetries < 5) {
              forcedRetries++;
              console.log(`Форсированная попытка догрузки ${forcedRetries}/5`);
              
              // Метод 1: Длинная пауза + скролл
              await sleep(60000 + Math.random() * 60000); // 1-2 минуты
              await smoothScrollDown(scrollBox);
              
              // Метод 2: Прокрутка вверх и вниз для обновления
              if (forcedRetries > 1) {
                await smoothScrollUpSmall(scrollBox);
                await sleep(10000 + Math.random() * 20000); // 10-30 сек
                await smoothScrollDown(scrollBox);
              }
              
              // Метод 3: Имитация кликов по элементам для активации
              if (forcedRetries > 2) {
                const elements = scrollBox.querySelectorAll('a, div, span');
                for (let i = 0; i < Math.min(3, elements.length); i++) {
                  const el = elements[Math.floor(Math.random() * elements.length)];
                  el.dispatchEvent(new MouseEvent('mouseover', { bubbles: true }));
                  el.dispatchEvent(new MouseEvent('click', { bubbles: true }));
                  await sleep(1000 + Math.random() * 2000);
                }
              }
              
              // Метод 4: Принудительное обновление диалога
              if (forcedRetries > 3) {
                const dialog = document.querySelector('div[role="dialog"]');
                if (dialog) {
                  dialog.scrollTop = 0;
                  await sleep(5000);
                  dialog.scrollTop = dialog.scrollHeight;
                  await sleep(5000);
                }
              }
              
              collectNow();
              continue;
          }
          await sleep(5000);
          collectNow();
          console.log('Сбор завершен: достигнут конец списка, подтверждено.');
          break;
      }

      prevCount = afterScroll;
  }

  // Финальный сбор на случай, если что-то пропустили
  await sleep(1500);
  collectNow();

  console.log('\n=== РЕЗУЛЬТАТ ===');
  console.log('Всего собрано: ' + usernames.size + ' аккаунтов');
  console.log('Попыток прокрутки: ' + scrollAttempts);
  console.log('\nСписок пользователей:\n');
  console.log(Array.from(usernames).join('\n'));

  // Создаем объект для сохранения
  const result = {
      timestamp: new Date().toISOString(),
      total_followers: usernames.size,
      scroll_attempts: scrollAttempts,
      followers: Array.from(usernames),
      done: true
  };

  // Сохраняем в localStorage для дальнейшего использования
  const username = window.location.pathname.split('/')[1];
  const filename = `followers_${username}_${new Date().toISOString().split('T')[0]}.json`;
  
  localStorage.setItem('instagram_followers_data', JSON.stringify(result));
  localStorage.setItem('instagram_followers_filename', filename);
  
  console.log('💾 Данные сохранены в localStorage');
  console.log('📁 Имя файла: ' + filename);
  console.log('📋 Для скачивания выполните: downloadFollowersData()');

  // Создаем функцию для скачивания данных
  window.downloadFollowersData = function() {
      const data = localStorage.getItem('instagram_followers_data');
      if (!data) {
          console.log('❌ Данные не найдены в localStorage');
          return;
      }
      
      const filename = localStorage.getItem('instagram_followers_filename') || 'followers_data.json';
      const blob = new Blob([data], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      
      console.log('✅ Файл скачан: ' + filename);
  };

  // Возвращаем объект результата для Python
  return result;
})();
