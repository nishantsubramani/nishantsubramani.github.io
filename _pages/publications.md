---
layout: page
permalink: /publications/
title: publications
nav: true
nav_order: 2
---

<!-- _pages/publications.md -->

{% assign cites = site.data.citations %}
{% if cites %}

<p class="citation-summary">
  {{ cites.citations }} citations · h-index {{ cites.h_index }} ·
  <a href="https://scholar.google.com/citations?user={{ site.scholar_userid }}">Google Scholar</a> ·
  <a href="https://www.semanticscholar.org/author/{{ site.semanticscholar_id }}">Semantic Scholar</a>
</p>
{% endif %}

<!-- Bibsearch Feature -->

{% include bib_search.liquid %}

<div class="publications">

{% bibliography %}

</div>
