# BOLNA — बोलना

### Because your brain has 37 tabs open.

**BOLNA** is a personal journaling and psycholinguistic self-reflection platform designed primarily for college students and young adults.

It provides a private space where users can write freely about whatever is on their mind — college, relationships, achievements, frustration, uncertainty, everyday experiences, or thoughts that simply need somewhere to go.

Unlike conventional mood trackers, BOLNA does not ask users to categorise how they feel before writing. There are no compulsory questions, mood selectors, or chatbot conversations.

You simply write.

Behind the journal, BOLNA analyses patterns in language, vocabulary, sentence structure, emotional expression, and writing behaviour to help users understand how the way they express themselves changes over time.

> **Your mind is allowed to be messy. You don't have to organise your thoughts before writing.**

---

## About the Project

Most digital journaling applications focus on storing entries or asking users to manually record their mood.

BOLNA explores a different idea:

**What can the language we naturally use while writing tell us about our patterns of expression?**

Instead of interrupting journaling with questionnaires, BOLNA performs linguistic analysis in the background.

The original journal always remains the primary experience. Analysis exists as a secondary reflection layer that users can explore when they want to understand their writing patterns.

BOLNA is therefore not designed as a chatbot, diagnostic system, or clinical mental-health application.

It is a **language-based self-reflection system**.

---

## Core Philosophy

BOLNA is built around a few simple principles:

- Write first. Analyse later.
- No compulsory mood selection.
- No pressure to organise your thoughts.
- No judgement.
- Your journal remains private.
- Insights should come from actual language patterns.
- A user's writing should primarily be compared with their own historical patterns.
- Emotional-expression analysis represents patterns in written language, not psychological diagnoses.

The intelligence stays in the background while the journaling experience remains simple and human.

---

## Features

### Personal Journal

BOLNA provides a distraction-free writing environment designed for longer, free-form journal entries.

Users can:

- Create journal entries
- Edit previous entries
- Delete entries
- Automatically save writing
- View word and character counts
- Search journal history
- Navigate previous entries
- Access journals from their personal account

No emotion or mood needs to be selected before an entry can be saved.

---

### Secure User Accounts

Each user has an independent account and private journal history.

The application includes:

- Registration
- Login and logout
- Password hashing
- Authenticated sessions
- Protected application routes
- User-specific database access
- Server-side journal persistence

Journal entries are associated with their authenticated owner rather than being stored as browser-only data.

---

## Language Analysis

One of BOLNA's central components is its NLP pipeline.

When a journal entry is processed, the application extracts measurable linguistic features from the user's writing.

### Lexical Analysis

BOLNA examines features including:

- Total word count
- Unique words
- Vocabulary diversity
- Frequently used words
- Repeated vocabulary
- Repeated expressions
- Lexical variation

These measurements make it possible to observe how someone's vocabulary and writing style develop across entries.

---

### Psycholinguistic Features

BOLNA uses transparent dictionary-based linguistic feature extraction to identify categories of expression.

Examples include:

| Category | Example expressions |
| --- | --- |
| Causal language | because, therefore, since, hence |
| Contrast | but, however, although, whereas |
| Tentative language | maybe, perhaps, possibly |
| Certainty | definitely, certainly, absolutely |
| Absolutist language | always, never, everything, nothing |
| Self-reference | I, me, my, myself |
| Social language | we, us, they, friends, family |
| Obligation | should, must, need to, have to |
| Negation | not, never, cannot, neither |

Rather than treating the presence of a single word as a psychological conclusion, these features are treated as linguistic observations.

---

## Context Matters

Words cannot always be interpreted independently.

Consider:

```text
I am happy.
```

```text
I am not happy.
```

```text
I thought I would be happy, but I am not.
```

All three contain the word **"happy"**, but they clearly communicate different things.

BOLNA therefore considers contextual signals such as:

- Negation
- Contrast
- Sentence boundaries
- Mixed expressions
- Punctuation
- Surrounding words

This helps prevent simplistic word-matching from becoming the entire interpretation.

---

## Emotional Expression

BOLNA can identify multiple types of emotional language within the same journal entry.

Potential dimensions include:

- Happiness
- Sadness
- Anger
- Anxiety-related expression
- Stress
- Loneliness
- Hope
- Uncertainty
- Calmness
- Excitement

An entry is not forced into one universal mood label.

Someone can write about excitement and uncertainty, happiness and stress, or several different experiences within the same entry.

Most importantly:

> **BOLNA analyses emotional expression in language. It does not determine a person's actual psychological state.**

The system is not intended to diagnose mental-health conditions.

---

## Your Patterns Over Time

Individual journal entries become more useful when considered alongside previous writing.

BOLNA is designed to develop a personal language profile based on a user's own journal history.

This can include patterns such as:

- Frequently used vocabulary
- Vocabulary diversity
- Average sentence length
- Pronoun usage
- Causal expressions
- Contrast expressions
- Uncertainty-related language
- Emotional-expression distribution
- Writing frequency

Rather than comparing everyone against one supposedly "normal" psychological standard, BOLNA focuses on changes relative to the individual's own writing.

---

## Insights

Extracted features can be transformed into understandable observations.

For example:

> You've been using more contrast-related expressions in your recent entries.

> Your vocabulary has become more varied this month.

> Uncertainty-related expressions appear more frequently than in your earlier writing.

These observations must be supported by measurable features.

BOLNA intentionally avoids generating dramatic psychological conclusions from ordinary language.

---

## Dashboard & Analytics

The dashboard transforms journal history into visual patterns without turning the application into an overwhelming analytics product.

It can surface information such as:

- Writing activity
- Recent journal entries
- Recent insights
- Emotional-expression patterns
- Vocabulary diversity
- Frequently used words
- Linguistic-category distribution
- Historical writing patterns

The goal is reflection rather than performance tracking.

---

## NLP Pipeline

The conceptual processing pipeline is:

```text
Journal Entry
      ↓
Text Validation
      ↓
Tokenisation
      ↓
Linguistic Parsing
      ↓
Lexical Feature Extraction
      ↓
Psycholinguistic Feature Extraction
      ↓
Context & Negation Analysis
      ↓
Emotional Expression Analysis
      ↓
Feature Integration
      ↓
Personal Historical Comparison
      ↓
Insight Generation
      ↓
Dashboard Visualisation
```

The NLP components are separated from the main API logic so that individual analysis techniques can be improved independently.

---

## Technology Stack

### Frontend

- HTML5
- CSS3
- JavaScript
- Responsive web design

### Backend

- Python
- FastAPI
- REST API
- SQLAlchemy
- Gunicorn
- Uvicorn

### NLP & Analysis

- Python-based NLP pipeline
- Custom lexical feature extraction
- Dictionary-based psycholinguistic analysis
- Context and negation handling
- Extensible architecture for spaCy and transformer-based models

### Database

- PostgreSQL for production
- SQLAlchemy ORM
- Alembic database migrations

### Security

- Password hashing
- Secure authentication
- HttpOnly session cookies
- User-level data isolation
- Protected API routes
- Environment-based configuration

---

## Project Architecture

```text
BOLNA/
│
├── backend/
│   ├── nlp/
│   │   └── analyzer.py
│   ├── db.py
│   └── main.py
│
├── frontend/
│   ├── app.js
│   ├── config.js
│   ├── index.html
│   └── style.css
│
├── alembic/
│   └── versions/
│
├── tests/
│   └── test_analyzer.py
│
├── alembic.ini
├── requirements.txt
├── render.yaml
├── Procfile
└── README.md
```

The architecture deliberately remains understandable and modular rather than introducing unnecessary microservices.

---

## Privacy by Design

Journal entries can contain extremely personal information, so privacy is a fundamental part of BOLNA rather than an optional feature.

The project follows several principles:

- Journal entries are private by default.
- Accounts have separate journal histories.
- Cross-user journal access is restricted.
- Users control deletion of their entries.
- Journal content is stored server-side.
- Secrets and database credentials are configured through environment variables.
- Journal content should never be used for model training without explicit consent.
- Public sharing is not enabled by default.

---

## What BOLNA Is Not

BOLNA is **not**:

- A chatbot
- A conversational AI assistant
- A clinical mental-health application
- A diagnostic tool
- A conventional mood tracker
- A productivity manager
- A generic AI diary

BOLNA is a **personal journal with a language-based reflection layer**.

---

## Design Identity

BOLNA uses a warm, minimal visual language intended to feel closer to a personal notebook than an enterprise analytics dashboard.

### Primary Palette

| Colour | Hex |
| --- | --- |
| Baby Blue | `#C6DFF0` |
| Mocha Brown | `#8B6955` |
| Warm Ivory | `#F4EFE8` |
| Espresso Brown | `#40332E` |
| Soft Beige | `#E9DFD2` |
| Muted Blue | `#A9C8DC` |
| White | `#FFFFFF` |

Baby blue and mocha brown form the core visual identity.

The interface aims to feel:

**Warm · Minimal · Youthful · Modern · Comfortable · Editorial**

---

## Responsible AI

BOLNA intentionally separates **language analysis** from **psychological diagnosis**.

A journal entry can provide evidence about what someone wrote. It cannot, by itself, establish their mental-health condition or determine exactly how they feel.

For this reason:

- Insights are presented as observations.
- Emotional results are treated as estimates.
- Multiple expressions can coexist.
- Insufficient historical data should not produce strong trend claims.
- Language patterns are not presented as medical conclusions.

This distinction is central to the project.

---

## Future Scope

BOLNA's architecture leaves room for continued development, including:

- Deeper spaCy syntactic analysis
- Part-of-speech distributions
- Sentence complexity measurements
- Transformer-based multi-label emotion classification
- Semantic topic clustering
- Sentence embeddings
- Improved repeated-theme detection
- Personal linguistic baselines
- Weekly and monthly reports
- Richer historical visualisations
- Research-grade evaluation of NLP components
- Expanded multilingual and Hinglish analysis

These features should be added only when they can provide meaningful, transparent results rather than simulated intelligence.

---

## Project Motivation

BOLNA started with a simple observation:

Sometimes people do not need another application asking them to define exactly how they feel.

Sometimes they just need somewhere to write.

The interesting technical challenge is what happens afterward — whether NLP can identify meaningful patterns in natural, unstructured writing without taking away the freedom that makes journaling useful in the first place.

That is what BOLNA explores.

---

<div align="center">

# BOLNA

### बोलना

**Because your brain has 37 tabs open.**

*A space to write first and understand your patterns later.*

</div>
