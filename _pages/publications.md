---
layout: page
permalink: /publications/
title: publications
description: newest first, including work under review.
years: [2026, 2025, 2023]
nav: true
order: 3
---
<!-- _pages/publications.md -->
<p>Also on <a href="https://scholar.google.com/citations?user=RAXK_VYAAAAJ">Google Scholar</a>.</p>
<div class="publications">

{%- for y in page.years %}
  <h2 class="year">{{y}}</h2>
  {% bibliography -f papers -q @*[year={{y}}]* %}
{% endfor %}

</div>
