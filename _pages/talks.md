---
layout: page
permalink: /talks/
title: talks
hide_title: true # the navbar already says where you are
nav: true
nav_order: 3
---

I'd love to come give a talk or guest lecture in person or virtually. If you're interested, please <a class="email-link" data-subject="Talk invitation">email me</a>! A short bio is at the bottom of this page.

## Invited Talks

{% include talk_list.liquid type='invited' %}

## Guest Lectures

{% include talk_list.liquid type='lecture' %}

## Conference & Symposium Talks

{% include talk_list.liquid type='conference' %}

## Short Bio

<div class="short-bio">
  <p id="short-bio-text">Nishant Subramani is a 4th year PhD student at Carnegie Mellon University's Language Technologies Institute, advised by Mona Diab. Nishant's research focuses on interpretability science, building the scientific foundations of language model interpretability and on operationalizing interpretability to build more trustworthy NLP systems. He is best known for discovering steering vectors in language models both LSTMs and Transformers and helped build some of the first open LLMs: OLMo and BLOOM. OLMo and Dolma (its pretraining corpus) won best paper awards at ACL 2024. During his PhD, Nishant interned at Microsoft and Google on research teams working on actionable interpretability. Before CMU, he was  predoctoral researcher at AI2 and holds degrees in Statistics and Computer Science from Northwestern and NYU.</p>
  <button type="button" class="btn btn-sm z-depth-0" id="copy-short-bio">Copy</button>
</div>

<script>
  document.getElementById('copy-short-bio').addEventListener('click', function () {
    navigator.clipboard.writeText(document.getElementById('short-bio-text').innerText).then(() => {
      this.textContent = 'Copied';
      setTimeout(() => (this.textContent = 'Copy'), 1500);
    });
  });
</script>
