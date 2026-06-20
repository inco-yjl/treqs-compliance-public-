# TReqs Developer Meeting 2025-Mar-26

[toc]

## About this document

This document is a memo to facilitate the meeting.
We use quotes to provide guidelines as in the following example that links to the source of this meeting memo template:

> - Source: https://workjoy.co/blog/jeff-bezoz-amazon-6-page-memo
> - Usage: Write the memo before a meeting, get it reviewed. Share and schedule 30min during the meeting for all to read. Discuss and decide. 
---

## Introduction 

> Why are we having this meeting in the first place? – Concisely explain the situation, the aim, and the relevance of the meeting.

- TReqs has gotten considerable traction. We have a group of interestest developers that have been part of the project for quite some time and it is important to provide some framework for their continuos engagement.
- Current activity streams:
    - **treqs cc:** It was always our intention to allow commercial usage of treqs. Currently we are aware of one attempt in that direction.
    - **famer project:** The Vinnova FFI Famer project considers to use treqs for their traceability demonstrator.
    - **BSc thesis project on Visual Studio Plugin:** This Engineering Bachelor thesis will need some technical and conceptual support in Spring 2025.
- This meeting is relevant for its participants, because it supports answering the question where treqs should move.
- The aim:
    - Community building for TReqs
    - Have strategic discussions about technological/roadmap decisions

## Goals

>What are we trying to accomplish? – Write down where you want to go in the form of SMART goals so that everyone is on the same page.
    
In this particular meeting, we aim to achieve the following (**bold:** priority):

- Technical discussion:
  - **Discuss testing strategy**
- Community discussion:
  - **Discuss format, structure, goals of these developer meetings**
- Conceptual discussion:
  - Discuss use cases of treqs and roadmap

## The Team
>Why this group of people? – Get everyone you invited on board by explicitly explaining how each one can contribute and which actions are expected of them.

Anybody who wants to be engaged with treqs is welcome.
Mind [our code of conduct](../../CODE_OF_CONDUCT.md).

## Background

>What needs to be shared to lay the ground for ideas? – Gather all the relevant facts, observations, and events into comprehensive paragraphs. This ensures everyone has the same information to analyse your idea.

- Testing strategy
    - Problem A: Test rely on productive data. Changing the ttim or any requirements document may cause tests to fail (see changes in !84).
    - Problem B: Tests rely on file paths, which makes them fail on Windows (see #74).
    - Problem C: Tests rely on executing a commandline command. This makes them clumsy and harder than necessary to maintain.
- Use Cases, Roadmap
  - Try ``treqs list --type stakeholder-requirement``.
  - Look into https://gitlab.com/treqs-on-git/treqs-ng/-/tree/46-trace-sh-to-sys-reqts/requirements?ref_type=heads for an attempt to lift the levels of requirements (WIP)


## The pitch

>What is your message? – You have already set the scene, now comes the time to objectively spread your message. Do not leave any key details out.

Your voice matters. Help us to determine...

- What to do (input on roadmap)
- How to do it (input on technical questions)
- How to organize the discourse (input on next developer meeting)

## The ask

>What do you need? – Explicitly share the calls to action needed to make your idea a reality.

Share your opinion about the key issues.

# Notes from the meeting

Participating: @TesfuTe, @grischal, @latiif, @neeru.knr22, @jinluy (@oerich leaving after opening the meeting)

## 1. Testing strategy

- We discussed the current challenges in testing:
  - Some historical context on why the tests are structured this way (At the time, Treqs was small, and system tests were sufficient).
  - As Treqs grows, we emphasized the importance of introducing unit testing.
  - Given the current challenges, since we rely on log results, it would be better to return structured data instead of logs. This transition will take time and cannot happen all at once but can be implemented gradually.
  - A returning a data structure was already introduced for Treqs lists, but other components still require work.
- We explicitly discussed two major problems:
  - Making the test platform-independent.
  - The issue of changing line numbers. While it is easy to update the test to be platform-independent, the line numbers are necessary only for test data, not production data.

In particular, the current side effects of various treqs functions are problematic. We should aim for a few system-level tests that can have all the gory details (line numbers, specific file content, etc.). Those could be more challenging to run and/or maintain. But the bulk of tests should be unit tests that are independent of concrete stdout outputs, line numbers etc. In particular, those latter tests should not run on our production requirements/documentation, which are much more likely to change frequently. Instead, we should expand running them more on dedicated test data.

### Type refactoring (Not Directly Related to Testing)

- We discussed that Python now supports type annotations and how introducing typing (variable types and return types) helps in understanding the code more easily.
- This will be a gradual process, but we agreed to start implementing type annotations for new features and update the existing codebase over time.

## 2. Community Discussion:

### Format of Developer Meetings:

- We discussed different formats for our meetings, including:
  - Question & Answer sessions
  - Presentations
  - Video demonstrations on how things work

### Community Engagement:

- Encouraging all members to engage in code reviews and discussions (even outside meetings).
- Looking beyond just meeting discussions, we agreed that it is beneficial to raise existing challenges or questions in Slack for broader participation and structured problem-solving.

> Example: 
> @Eric Knauss raised an issue in a previous meeting about "Treqs checks not working in multiple folders." Such issues should be posted in an organized manner in Slack to allow all members to contribute to the discussion.

### Goals of Developer Meetings:

- Discuss challenges and direction: Where are we heading?
- Share reports and demos on new features to keep everyone aligned.
- Evaluate whether we are building our application robustly.
- Discuss production usage:
  - Should it run in a CI tool or containers?
- Plan releases: How and when should releases be made?
- Discuss technical documentation improvements.
- Share progress updates and examples of real-world usage.
- Feature demos: It would also be nice to showcase how we made various changes. E.g., present a case of how we introduced a new feature/module, what changes were made in the code, etc. 

## 3. Conceptual Discussion:

### Use Cases and Roadmap for Treqs:

- We need to define and discuss the use cases for Treqs and its future roadmap.

