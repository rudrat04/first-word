---
slug: the-first-14-days-of-a-gtm-job
title: "The first 14 days of a GTM job, before you touch a single tool"
seo_title: "First 14 Days of a GTM Job, Before Any Tools | Rudra Trivedi"
description: "What I pull, who I talk to, what I ignore and the one page I hand over in the first 14 days of a GTM job, before touching a tool. Includes a printable checklist."
date: 2026-12-01
tags: GTM, GTM audit, Revenue operations, Series
---

# The first 14 days of a GTM job, before you touch a single tool

![Cover image: the title 'The first 14 days, before any tools' on a sunset gradient, next to a two-week calendar coloured by phase: pull, talk, ignore, one page.](images/01-hero.png)

---

Day one of a new GTM job, somebody always wants a quick win.

It's usually a reasonable ask. Build us a list. Set up the sequence. Make the dashboard that shows pipeline by source. Can you look at our Clay table, it's been weird. And the stack tour starts before you've found the coffee: here's the CRM, here's the enrichment tool, here's the thing we bought in March that nobody's sure about.

The "first 30 days as a GTM engineer" posts show the shiny build in week two. What they skip is the bit before it, which is mostly reading old tables and asking slightly awkward questions. That bit is the job. If you skip it, the build in week two is a very fast way to automate whatever the founder guessed in 2023.

So this is the first post in a series on building GTM from scratch, and it's about the first 14 days. What I pull, who I talk to, what I deliberately ignore, and the one page I hand over at the end. No tools get touched. Nothing gets bought.

![A 14 day timeline. Days 1 to 3: pull the data. Days 4 to 9: talk to people. Days 10 to 12: write the ignore list. Days 13 to 14: one page with three fixes. Tools touched: 0. Things bought: 0.](images/02-fourteen-day-map.png)

## Why tools first goes wrong

Every GTM tool has opinions baked in. A sequence assumes you know who to write to and why now. A lead score assumes you know which traits predict a deal. A routing rule assumes you know who owns what. A dashboard assumes the fields underneath it mean what their names say.

When you set any of these up in week one, you're writing down answers to questions nobody has checked yet. Who is the customer, really. What counts as a lead. Who's supposed to call them back and how fast. The tool doesn't care if those answers are wrong. It just runs them, every day, at scale, and makes the wrong answer look official because now it's in a system.

Then month three arrives and you spend it unbuilding. Pulling apart the scoring model because the best accounts score low. Rewriting routing because two reps have been getting the same leads. Explaining to the founder why the dashboard and the bank account disagree.

The audit is cheaper. Two weeks of reading and talking costs less than one quarter of a confident system pointed the wrong way.

![Two paths through the same quarter. Tools first: set up the sequence, score and routing in week 1, run on unchecked guesses for weeks 2 to 10, unbuild it in month 3. Audit first: read and talk for 14 days, ship one small fix in week 3, then build on what's true.](images/03-tools-first-vs-audit-first.png)

## Days 1 to 3: pull the data before anyone tells you the story

I start with data on purpose. Once people walk you through "how things work here", you start seeing the data through their story. Get the raw stuff first, form your own rough picture, then go and hear the version people tell.

Here's what I ask for, in roughly this order.

**Every deal the CRM has ever seen.** Won, lost and open, with created date, close date, amount, source, owner and, if the CRM keeps it, the stage history. Stage history is the gold. It tells you how deals actually moved, which is often very different from how the pipeline stages say they should move. You'll find deals that jumped from "new" to "closed won" in a day (someone tidying up), deals that sat in "proposal" for 200 days (nobody wanted to mark them lost) and stages that nothing ever passes through.

**Counts on the account and contact tables.** How many records. How many have no owner. How many have had no activity in 90 days. How many share a website domain with another record (your duplicate count, roughly). How many have the key filter fields empty, usually industry, size and country. You don't need to fix any of this yet. You just need to know how much of the CRM is real.

**The sending setup.** Which domains send email, which tools send from them, roughly how many emails go out a week, and who set up the DNS. Plenty of teams don't know the answer to the last one, which is itself an answer.

**What the tools actually cost.** Ask finance or whoever holds the company card for the last three months of software charges. Not "what tools do we use", the charges. The list people give you and the list on the card statement are never the same list.

**The last 30 days of booked meetings.** From the calendar or the scheduling tool. How many, from which source, and how many actually happened.

**Your own inbound form.** This is my favourite one. Go to the company website, fill in the demo or contact form as an obviously fake test lead ("Test Lead, please ignore" works), and write down the time. Then watch. Where does it land? Does it get enriched? Who gets assigned? Does anyone get an alert? How long until a human does anything? Does it get dropped into a nurture sequence written for a completely different kind of buyer?

You learn more about a company's GTM from that one test lead than from any process doc. And you learn it from the outside, the way a buyer would.

![The test lead check in six steps: fill in your own demo form, see if it lands in the CRM, see if it gets enriched, see who gets assigned, see if anyone gets an alert, and time how long until a human replies.](images/04-be-your-own-test-lead.png)

## Days 4 to 9: talk to the people, in a specific order

Now you've got a rough picture, go and hear the story. I try to do this as short one to one calls, 30 minutes each, and I try to talk to people in this order: the people closest to the customer first, the founder last. The founder's view matters a lot, but it's also the version everyone else has already heard, so I want the other versions in my head before I hear it.

![Interview order for days 4 to 9: whoever sells, marketing, CS or support, a customer or two, finance, and the founder last. Ask everyone 'Walk me through the last deal you won.' Ask no one 'What's broken?'](images/05-who-to-talk-to.png)

**Whoever sells.** Two reps if there are reps, or the founder if they're still doing it. One question does most of the work: "walk me through the last deal you won, from the first time you heard of them". Then the last deal you lost. Listen for where the deal really came from (often not what the source field says), what they looked up before the first call, which CRM fields they actually fill in and which ones they skip.

**Marketing, if it exists.** What counts as a lead? Who decided? What happens after it's handed over, and how do they find out if it was any good? If the answer to the last one is "we don't", note it. That's a handoff with no feedback loop, and it's why lead quality arguments repeat every quarter.

**Customer success or support.** Who churns, and why. Who expands. Which customers are the easiest to keep. This is the conversation teams skip most, and it's the one that tells you whether your best-looking deals are actually good deals.

**One or two customers, if the founder is fine with it.** "How did you first hear about us, and what made you take the call?" The words customers use here are the cheapest positioning research you'll ever get.

**Finance.** Ten minutes. Which tools are on annual contracts, when they renew, and who signed them.

**The founder, last.** Now ask what they think the ideal customer is, what they think is broken, and what they'd want fixed first. You'll be able to hear where their picture matches the data and where it doesn't.

A question I don't ask anyone: "what's broken?" Everyone answers it with their own pet project. Ask people to walk you through something that actually happened and the broken bits show up on their own.

## The step most teams get wrong

They run the audit by asking people how the process works and then writing that down.

The process people describe is the process they believe in. It's how things are supposed to go, plus a bit of how they'd like it to go. The data shows how things actually went. Stage history, timestamps on the test lead, who really owns the accounts, which fields are empty. The audit is the gap between those two versions. If you only collect one, you've written a process doc, not an audit.

![Three claims people make, each paired with the data that checks it. 'Inbound leads get a call within the hour' against when the test lead got its first human reply. 'Our ICP is mid-market SaaS' against what closed won deals have in common. 'Everyone logs their calls' against accounts with no activity in 90 days.](images/06-the-gap.png)

So for every claim you hear in the interviews, try to check it against something you pulled in days 1 to 3. "Inbound leads get a call within the hour." Did the test lead? "Our ICP is mid-market SaaS." What do the closed won deals say? "Everyone logs their calls." How many accounts have no activity in 90 days?

You're not trying to catch anyone out. Usually everyone's telling the truth as they see it. The gap exists because nobody's job was to look at the whole thing at once. That's your job for these two weeks.

## Days 10 to 12: the ignore list

Some things look urgent in week one and aren't. I keep a written list of things I'm deliberately not touching yet, and I share it, so nobody thinks I missed them.

**The dashboard everyone screenshots.** It's built on fields you haven't checked. Leave it until you know what's underneath it.

**The lead score.** Check one thing only: does anyone actually use it to decide what to do? If not, it can wait. If yes, note it, because a score people trust and nobody's validated is a risk.

**The attribution report.** It mostly shows the last tracked click. It can wait for a later post in this series.

**The tool someone just bought.** Somebody championed it and they'll be defensive. Note what it does and what it costs, and don't fight about it in week one. Week one fights are expensive.

**"We need more leads."** Write it down. Don't act on it. Two weeks from now you'll know whether it's a volume problem or a message problem or a handoff problem, and those have different fixes.

**The old ICP deck.** Read it, sure. Then put it next to what the closed won deals say, and trust the deals.

## Days 13 and 14: one page, three fixes

The output of the audit is a single page. Not a deck. I write it so a founder can read it between two calls.

1. **What's true.** Five or six facts from the data, with numbers. How many deals, the real win rate, how long the test lead sat, how much of the CRM has no owner.
2. **What people believe.** The version from the interviews, in their words.
3. **The gap.** Where those two disagree. This is usually the most useful part of the page.
4. **Three fixes, in order.** Not ten. The first one should be small enough to finish in a week, so there's a real win before anything big starts.
5. **What I'm not doing yet, and why.** The ignore list, so it's a decision and not an oversight.

![A one-page GTM audit sheet with five sections: what's true, what people believe, the gap, three fixes in order, and what's not being done yet and why. Handwritten notes: readable between two calls, the gap is usually the most useful part, fix number one ships in a week, no tool recommendations.](images/07-one-page.png)

Then I walk the founder through it in person or on a call. Not by email. The page is there so the conversation has something to point at.

Notice what's not on the page: a tool recommendation. Sometimes the fix needs a tool, and that's fine, but it comes after the decision about what to build, not before.

## What to do on Monday

If you're starting a new GTM role, or you've just been handed someone else's stack:

- Export every deal with its stage history before you open anything else.
- Fill in your own company's demo form as a test lead and write down the time.
- Book six 30 minute calls: two sellers, marketing, CS, finance, founder last.
- Ask finance for the last three months of software charges.
- Start a written ignore list and share it with your manager.

If you're a founder about to hire your first GTM person: give them 14 days where the only deliverable is that one page. It'll feel slow. It's the fastest two weeks they'll spend all year, because everything they build afterwards is pointed at the right thing.

Next in this series: building the ICP from closed won data instead of from the founder's head.
The tools will still be there on day 15. They're patient like that.

---

If you want all of this on one page, here's a printable version of the 14 days you can tick off as you go: [the 14 day GTM audit checklist (PDF)](/assets/blog/the-first-14-days-of-a-gtm-job/checklist.pdf).

A new part of this series comes out every Tuesday.

**What's the first thing you'd pull on day one?** Tell me on [LinkedIn](https://www.linkedin.com/in/rudra-trivedi-t04/) or at [rudra@f1rstword.com](mailto:rudra@f1rstword.com).
