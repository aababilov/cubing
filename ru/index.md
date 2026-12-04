---
title: Инструкции по сборке кубика Рубика и других головоломок
description: Шпаргалки и PDF-инструкции по сборке кубика Рубика 3×3, 2×2 и пирамидки с плавным переходом к CFOP.
---

# Инструкции по сборке

Когда я начал вести школьный кружок по кубику Рубика, то сразу обнаружил недостатки стандартных инструкций для начинающих. Большинство послойных методов (LBL) учат собирать последний слой в специфическом порядке (сначала решать рёбра, а потом углы) и заставляют заучивать неудобные алгоритмы вроде Niklas, которые придется выбросить при переходе на метод Фридрих (CFOP).

В этих инструкциях логика исправлена:
* **Один базовый триггер:** обратный пиф-паф (`U R U' R'`) используется на первых двух слоях, сборке жёлтого креста и ориентации углов верхнего слоя.
* **Простое распознавание:** вместо сложного распознавания для рёбер и углов верхнего слоя, вы ищете очевидные паттерны («глазки» и блок) и применяете алгоритмы из 2-Look PLL (Aa-perm и Ub-perm).
* **Фундамент для скоростной сборки:** для ускорения сборки добавляем новые алгоритмы в базовую последовательность этапов, которая плавно переходит в метод Фридрих (CFOP).

## PDF-инструкции для печати

<div class="guide-grid">
  <a class="guide-card" href="{{ '/ru/pdf/3x3-beginners.pdf' | relative_url }}">
    <div class="guide-meta"><span class="puzzle-tag">3×3</span><span class="file-tag">PDF</span></div>
    <h3>Кубик 3×3: метод для начинающих</h3>
    <p>Шпаргалка на 2 страницы. Первые два слоя, жёлтый крест и углы решаются через обратный пиф-паф.</p>
  </a>
  <a class="guide-card" href="{{ '/ru/pdf/3x3-2look-oll-pll.pdf' | relative_url }}">
    <div class="guide-meta"><span class="puzzle-tag">3×3</span><span class="file-tag">PDF</span></div>
    <h3>Кубик 3×3: переход на 2-Look OLL и PLL</h3>
    <p>Убираем перевороты кубика с помощью «рыбки» и добавляем базовые алгоритмы с заметками по фингертриксам.</p>
  </a>
  <a class="guide-card" href="{{ '/ru/pdf/3x3-patterns.pdf' | relative_url }}">
    <div class="guide-meta"><span class="puzzle-tag">3×3</span><span class="file-tag">PDF</span></div>
    <h3>Кубик 3×3: узоры</h3>
    <p>Шпаргалка по узорам на кубике.</p>
  </a>
  <a class="guide-card" href="{{ '/ru/pdf/2x2-beginners.pdf' | relative_url }}">
    <div class="guide-meta"><span class="puzzle-tag">2×2</span><span class="file-tag">PDF</span></div>
    <h3>Кубик 2×2: метод для начинающих</h3>
    <p>Тот же обратный пиф-паф и кувалда (sledgehammer).</p>
  </a>
  <a class="guide-card" href="{{ '/ru/pdf/pyraminx-beginners.pdf' | relative_url }}">
    <div class="guide-meta"><span class="puzzle-tag">Pyraminx</span><span class="file-tag">PDF</span></div>
    <h3>Пирамидка (Pyraminx): метод для начинающих</h3>
    <p>Пошаговая инструкция для новичков.</p>
  </a>
  <a class="guide-card" href="{{ '/ru/pdf/pyraminx-l3e.pdf' | relative_url }}">
    <div class="guide-meta"><span class="puzzle-tag">Pyraminx</span><span class="file-tag">PDF</span></div>
    <h3>Пирамидка (Pyraminx): последние 3 ребра (L3E)</h3>
    <p>Все 5 случаев L3E в один алгоритм, используя обратные пиф-пафы и кувалду.</p>
  </a>
</div>

## Заметки и статьи
*(Скоро: заметки о разнице в обучении детей и взрослых, почему правильные фингертриксы можно ставить сразу и как переходить к интуитивному F2L.)*
