<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg?v=261216">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg?v=261216">
  <img src="assets/hero-light.svg?v=261216" width="100%" alt="Richard Lu. LLM agents, automation, real-time interaction, RL and robotics. Bonn, Germany; Technoinformatik at HS Koblenz; 1st place at AIx ORIGIN 2026. Artwork: an agent loop (plan, act, observe, reflect) circling a tracked hand skeleton.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/typing-dark.svg?v=261216">
  <source media="(prefers-color-scheme: light)" srcset="assets/typing-light.svg?v=261216">
  <img src="assets/typing-light.svg?v=261216" width="760" alt="Ticker: building LLM agents that do real work; n8n pipelines with Claude, ChatGPT and DeepSeek; real-time WebGL and hand tracking in the browser; learning RL and robotics, one env at a time.">
</picture>

<br>

<a href="https://www.linkedin.com/in/xinbin-lu-570540299/"><img alt="LinkedIn: Xinbin (Richard) Lu" src="https://img.shields.io/badge/LinkedIn-Richard%20Lu-0A66C2?style=for-the-badge"></a>
<a href="mailto:richard.yololu@gmail.com"><img alt="Email: richard.yololu@gmail.com" src="https://img.shields.io/badge/Email-richard.yololu%40gmail.com-D14836?style=for-the-badge&amp;logo=gmail&amp;logoColor=white"></a>
<a href="https://0xrichardlu.github.io/gesture-lab/"><img alt="Live demo: gesture-lab" src="https://img.shields.io/badge/Live%20demo-gesture--lab-8250DF?style=for-the-badge"></a>

</div>

## whoami

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/whoami-dark.svg?v=261216">
  <source media="(prefers-color-scheme: light)" srcset="assets/whoami-light.svg?v=261216">
  <img src="assets/whoami-light.svg?v=261216" width="100%" alt="Model card for Richard Lu in an editor window: based in Bonn, studies Technoinformatik at HS Koblenz (2023 to 2027). Builds LLM agents and n8n pipelines (40 to 130 nodes, in production), real-time WebGL and hand tracking, hardware-driven visuals over Web Serial. Models: Claude, ChatGPT, DeepSeek. Stack: Python, TypeScript, JavaScript, React, Solidity. Exploring LLM evals, RL, legged robots. Award: AIx ORIGIN Summit 2026, 1st place. Now: building gesture-lab, shipping LLM agents, reading RL and locomotion, evaluating LLMs, writing fact-checked research notes.">
</picture>

I build **LLM agents that do real work**: sourcing, scoring, monitoring and reporting pipelines in n8n that run every day on Claude, ChatGPT and DeepSeek. I also build **interactive things you can touch**: WebGL scenes driven by your hands or by a physical controller.

On the side I study how agents reason and how robots learn to walk. *Let us become better.*

<details>
<summary>Text version</summary>

```yaml
name: Richard Lu            # Xinbin Lu
base: Bonn, Germany
study: Technoinformatik @ HS Koblenz   # 2023 – 2027
builds:
  - LLM agents & n8n pipelines         # 40–130 nodes, in production
  - real-time WebGL & hand tracking    # Three.js, GLSL, MediaPipe
  - hardware-driven visuals            # Web Serial → render loop
models: [Claude, ChatGPT, DeepSeek]
stack: [Python, TypeScript, JavaScript, React, Solidity]
exploring: [LLM evals, RL, legged robots]
awards: [AIx ORIGIN Summit 2026 — 1st place]
motto: "let us become better."
status: online
```

</details>

## Focus

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/focus-dark.svg?v=261216">
  <source media="(prefers-color-scheme: light)" srcset="assets/focus-light.svg?v=261216">
  <img src="assets/focus-light.svg?v=261216" width="100%" alt="Focus areas. LLM agents and automation: n8n pipelines of 40 to 130 nodes, LLM scoring, tiering and JSON extraction, deduplication, retries, config-driven runs. Real-time interaction: Three.js and WebGL with custom GLSL, MediaPipe hand and body tracking, Web Serial hardware input. RL and robotics: Gymnasium and tianshou experiments, legged-robot training with rsl_rl, kinematics in PyTorch.">
</picture>

<table>
<tr>
<td width="30%"><b>LLM agents & automation</b></td>
<td>Scheduled n8n agents that search and scrape public data, deduplicate against history, let an LLM score and tier each item as validated JSON, then route results to Sheets, a CRM or Slack. Every agent reads its search terms, thresholds and model choice from a shared config service, so tuning never means editing the workflow. Also: <a href="https://github.com/0xrichardlu/internship-hunter">internship-hunter</a>.</td>
</tr>
<tr>
<td width="30%"><b>Real-time interaction</b></td>
<td>Three.js / WebGL with custom GLSL, GPU wave equations and boids, MediaPipe hand and body tracking, all in the browser with the camera never uploaded. Hardware in the loop over the Web Serial API. Proof: <a href="https://github.com/0xrichardlu/gesture-lab">gesture-lab</a>, Boo Float.</td>
</tr>
<tr>
<td width="30%"><b>Studying: LLM evals, RL & robotics</b></td>
<td>Reading and running <a href="https://github.com/0xrichardlu/lm-evaluation-harness">lm-evaluation-harness</a>, <a href="https://github.com/0xrichardlu/lighteval">lighteval</a>, <a href="https://github.com/0xrichardlu/reflexion">reflexion</a>, <a href="https://github.com/0xrichardlu/tree-of-thought-llm">tree-of-thought</a>; <a href="https://github.com/0xrichardlu/Gymnasium">Gymnasium</a>, <a href="https://github.com/0xrichardlu/tianshou">tianshou</a>, <a href="https://github.com/0xrichardlu/rsl_rl">rsl_rl</a>, <a href="https://github.com/0xrichardlu/pytorch_kinematics">pytorch_kinematics</a>.</td>
</tr>
</table>

### Inside an LLM sourcing agent

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/arch-agent-dark.svg?v=261216">
  <source media="(prefers-color-scheme: light)" srcset="assets/arch-agent-light.svg?v=261216">
  <img src="assets/arch-agent-light.svg?v=261216" width="100%" alt="Architecture of an LLM sourcing agent in six steps: 1 schedule (cron or webhook); 2 collect (search and scrape public profiles); 3 normalize (clean and deduplicate against history); 4 LLM judge (score, tier, structured JSON); 5 route (accept or reject); 6 deliver (Google Sheets, CRM, Slack). A config service supplies search terms, thresholds and model choice. On failure: retry, dead-letter, alert; a failed fetch is never recorded as a rejected lead.">
</picture>

<sub>Simplified. Counting and date maths happen in code, not in the model; the LLM only judges, and its answer is parsed and checked before anything is written.</sub>

## Tech stack

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i=py%2Cts%2Cjs%2Creact%2Cthreejs%2Cnodejs%2Chtml%2Ccss&amp;theme=dark">
  <source media="(prefers-color-scheme: light)" srcset="https://skillicons.dev/icons?i=py%2Cts%2Cjs%2Creact%2Cthreejs%2Cnodejs%2Chtml%2Ccss&amp;theme=light">
  <img src="https://skillicons.dev/icons?i=py%2Cts%2Cjs%2Creact%2Cthreejs%2Cnodejs%2Chtml%2Ccss&amp;theme=light" alt="Skill icons: Python, TypeScript, JavaScript, React, Three.js, Node.js, HTML, CSS">
</picture>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i=pytorch%2Csolidity%2Cdocker%2Clinux%2Cgit%2Cgithubactions%2Cvercel&amp;theme=dark">
  <source media="(prefers-color-scheme: light)" srcset="https://skillicons.dev/icons?i=pytorch%2Csolidity%2Cdocker%2Clinux%2Cgit%2Cgithubactions%2Cvercel&amp;theme=light">
  <img src="https://skillicons.dev/icons?i=pytorch%2Csolidity%2Cdocker%2Clinux%2Cgit%2Cgithubactions%2Cvercel&amp;theme=light" alt="Skill icons: PyTorch, Solidity, Docker, Linux, Git, GitHub Actions, Vercel">
</picture>
</p>

<table>
<tr>
<td width="170"><b>LLM & agents</b></td>
<td>
<img alt="Claude" src="https://img.shields.io/badge/Claude-D97757?style=flat-square&amp;logo=anthropic&amp;logoColor=white"> <img alt="ChatGPT" src="https://img.shields.io/badge/ChatGPT-412991?style=flat-square"> <img alt="DeepSeek" src="https://img.shields.io/badge/DeepSeek-4D6BFE?style=flat-square"> <img alt="Prompt engineering" src="https://img.shields.io/badge/Prompt%20engineering-6E40C9?style=flat-square"> <img alt="Structured JSON extraction" src="https://img.shields.io/badge/Structured%20JSON%20extraction-6E40C9?style=flat-square"> <img alt="LLM scoring and classification" src="https://img.shields.io/badge/LLM%20scoring%20%26%20classification-6E40C9?style=flat-square"> <img alt="LLM evaluation" src="https://img.shields.io/badge/LLM%20evaluation-6E40C9?style=flat-square">
</td>
</tr>
<tr>
<td width="170"><b>Automation</b></td>
<td>
<img alt="n8n" src="https://img.shields.io/badge/n8n-EA4B71?style=flat-square&amp;logo=n8n&amp;logoColor=white"> <img alt="Make" src="https://img.shields.io/badge/Make-6D00CC?style=flat-square&amp;logo=make&amp;logoColor=white"> <img alt="Apify" src="https://img.shields.io/badge/Apify-97D700?style=flat-square&amp;logo=apify&amp;logoColor=black"> <img alt="Google Sheets API" src="https://img.shields.io/badge/Google%20Sheets%20API-34A853?style=flat-square&amp;logo=googlesheets&amp;logoColor=white"> <img alt="Slack webhooks" src="https://img.shields.io/badge/Slack%20webhooks-4A154B?style=flat-square"> <img alt="HubSpot" src="https://img.shields.io/badge/HubSpot-FF7A59?style=flat-square&amp;logo=hubspot&amp;logoColor=white"> <img alt="REST APIs" src="https://img.shields.io/badge/REST%20APIs-555555?style=flat-square">
</td>
</tr>
<tr>
<td width="170"><b>Graphics & interaction</b></td>
<td>
<img alt="Three.js" src="https://img.shields.io/badge/Three.js-000000?style=flat-square&amp;logo=threedotjs&amp;logoColor=white"> <img alt="WebGL" src="https://img.shields.io/badge/WebGL-990000?style=flat-square&amp;logo=webgl&amp;logoColor=white"> <img alt="GLSL shaders" src="https://img.shields.io/badge/GLSL%20shaders-5686A5?style=flat-square"> <img alt="MediaPipe" src="https://img.shields.io/badge/MediaPipe-0097A7?style=flat-square"> <img alt="Web Serial API" src="https://img.shields.io/badge/Web%20Serial%20API-555555?style=flat-square"> <img alt="MediaRecorder" src="https://img.shields.io/badge/MediaRecorder-555555?style=flat-square">
</td>
</tr>
<tr>
<td width="170"><b>Languages & web</b></td>
<td>
<img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white"> <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&amp;logo=typescript&amp;logoColor=white"> <img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&amp;logo=javascript&amp;logoColor=black"> <img alt="React" src="https://img.shields.io/badge/React-20232A?style=flat-square&amp;logo=react&amp;logoColor=61DAFB"> <img alt="Node.js" src="https://img.shields.io/badge/Node.js-339933?style=flat-square&amp;logo=nodedotjs&amp;logoColor=white"> <img alt="Solidity" src="https://img.shields.io/badge/Solidity-363636?style=flat-square&amp;logo=solidity&amp;logoColor=white">
</td>
</tr>
<tr>
<td width="170"><b>RL & robotics</b></td>
<td>
<img alt="PyTorch" src="https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&amp;logo=pytorch&amp;logoColor=white"> <img alt="Gymnasium" src="https://img.shields.io/badge/Gymnasium-0081A5?style=flat-square"> <img alt="tianshou" src="https://img.shields.io/badge/tianshou-0081A5?style=flat-square"> <img alt="rsl_rl" src="https://img.shields.io/badge/rsl__rl-0081A5?style=flat-square">
</td>
</tr>
<tr>
<td width="170"><b>Tools</b></td>
<td>
<img alt="Git" src="https://img.shields.io/badge/Git-F05032?style=flat-square&amp;logo=git&amp;logoColor=white"> <img alt="GitHub Actions" src="https://img.shields.io/badge/GitHub%20Actions-2088FF?style=flat-square&amp;logo=githubactions&amp;logoColor=white"> <img alt="Docker" src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&amp;logo=docker&amp;logoColor=white"> <img alt="Linux" src="https://img.shields.io/badge/Linux-FCC624?style=flat-square&amp;logo=linux&amp;logoColor=black"> <img alt="Vercel" src="https://img.shields.io/badge/Vercel-000000?style=flat-square&amp;logo=vercel&amp;logoColor=white">
</td>
</tr>
</table>

## Featured work

<a href="https://github.com/0xrichardlu/gesture-lab">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/cards/gesture-lab-dark.svg?v=261216">
  <source media="(prefers-color-scheme: light)" srcset="assets/cards/gesture-lab-light.svg?v=261216">
  <img src="assets/cards/gesture-lab-light.svg?v=261216" width="100%" alt="gesture-lab, Living Light: play with water, fireflies, a living garden, ink, sand, shadow puppets and a cosmic gravity field using only your hands. Real-time hand and body tracking (MediaPipe) plus GPU simulations (Three.js, GLSL) in the browser; the camera image never leaves the device. 7 demos, TypeScript. Live at 0xrichardlu.github.io/gesture-lab.">
</picture>
</a>

<table>
<tr>
<td width="50%" valign="top">
<a href="https://boo-float-motion.feifan-lan.chatgpt.site/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/cards/boo-float-dark.svg?v=261216">
  <source media="(prefers-color-scheme: light)" srcset="assets/cards/boo-float-light.svg?v=261216">
  <img src="assets/cards/boo-float-light.svg?v=261216" width="100%" alt="Boo Float, 1st place at the AIx ORIGIN Summit 2026 Greater Bay Area AI Hackathon (Shenzhen; teams from 30+ universities): an interactive motion toy where a floating character answers physical input with 18 tuned motions. Three.js and WebGL with custom shaders, driven live by a controller over Web Serial; in-browser capture with MediaRecorder.">
</picture>
</a>
</td>
<td width="50%" valign="top">
<a href="https://github.com/0xrichardlu/internship-hunter">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/cards/internship-hunter-dark.svg?v=261216">
  <source media="(prefers-color-scheme: light)" srcset="assets/cards/internship-hunter-light.svg?v=261216">
  <img src="assets/cards/internship-hunter-light.svg?v=261216" width="100%" alt="Internship Hunter: global internship discovery and tracking platform. 822 positions across 600+ companies in 33 countries; filter, save, track application stages (applied, interview, offer), Chinese and English UI, CSV export, served as static JSON on Vercel at zero running cost.">
</picture>
</a>
</td>
</tr>
</table>

## Journey

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/timeline-dark.svg?v=261216">
  <source media="(prefers-color-scheme: light)" srcset="assets/timeline-light.svg?v=261216">
  <img src="assets/timeline-light.svg?v=261216" width="100%" alt="Journey drawn as a training run with a falling loss curve. 2023: epoch 0, Technoinformatik at HS Koblenz. 2025: ETH Beijing hackathon, team-matching platform MVP. Mid 2026: n8n and LLM agent pipelines in production. Autumn 2026: 1st place at AIx ORIGIN 2026 with Boo Float. Late 2026: gesture-lab with 7 hand-driven demos. 2027: graduation expected.">
</picture>

<details>
<summary><b>Text version</b></summary>

- **2023**: start Technoinformatik at HS Koblenz (Germany).
- **2025**: ETH Beijing hackathon, a [team-matching platform](https://www.hackquest.io/zh-cn/projects/ETH-Beijing-2025-Hackathon-team-platform) that pairs hackers by complementary skills; MVP shipped within the event.
- **2026**: LLM agent pipelines in production (n8n, 40–130 nodes): sourcing agents that score and tier leads, and a risk-monitoring agent with Slack alerts and daily, weekly and monthly reports.
- **Sep 2026**: **1st place**, AIx ORIGIN Summit Greater Bay Area AI Hackathon (Shenzhen) with Boo Float.
- **Dec 2026**: [gesture-lab](https://github.com/0xrichardlu/gesture-lab), seven hand-driven demos running fully in the browser.
- **2027**: graduation (expected).

</details>

## GitHub telemetry

Rendered daily by a GitHub Action from GitHub's own data. Private repositories show up as counts only, never names or code.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/generated/telemetry-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/generated/telemetry-light.svg">
  <img src="assets/generated/telemetry-light.svg" width="100%" alt="GitHub telemetry for 0xrichardlu over the last 12 months: total, public and private contributions, active days, current and longest streak, public and private repository counts and language mix; numbers are in the image.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/generated/pulse-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/generated/pulse-light.svg">
  <img src="assets/generated/pulse-light.svg" width="100%" alt="Contribution pulse for 0xrichardlu: the last 12 months drawn as a weekly signal trace above a heat strip of every day.">
</picture>

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/footer-dark.svg?v=261216">
  <source media="(prefers-color-scheme: light)" srcset="assets/footer-light.svg?v=261216">
  <img src="assets/footer-light.svg?v=261216" width="100%" alt="Decorative divider">
</picture>

**Agents that do real work, interfaces you can touch. Let us become better.**

[LinkedIn](https://www.linkedin.com/in/xinbin-lu-570540299/) · [Email](mailto:richard.yololu@gmail.com) · [GitHub](https://github.com/0xrichardlu)

</div>
