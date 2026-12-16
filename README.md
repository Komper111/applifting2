# Applifting AI Engineer Exercise

This is a **live coding exercise**. You will take the provided codebase, **improve it toward production quality**, **merge that change into `main` of your own copy**, and then **add one small AI feature**.

---

## 🚀 Start Here

1. Click **"Use this template"** at the top of this page, then **"Create a new repository"**. This gives you your own copy. Do not fork the repository and do not open a codespace.
2. Clone your copy to your laptop with `git clone`. You do not need the GitHub CLI.

> Open pull requests only in your own copy of the repository.

**What you need:** Node.js 22 with pnpm, [uv](https://docs.astral.sh/uv/) (it installs Python 3.12 for you), a GitHub account, an OpenAI API key (we will give you one for the session), and your usual tools. The backend also runs in Docker if you prefer that.

---

## 🧭 How the Session Works

You have **60 minutes for coding**. You will not get to everything, and that is fine. We want to see how you think and work, not how much you can build.

1. Work the way you normally do: your editor, your terminal, and any AI tools you use day to day. You can use any library you would pick in a real project.
2. Talk us through what you are doing and why. Ask us anything, as you would ask a colleague or a client.
3. Explain what you changed and why in the PR description.

---

## 📦 The Codebase

A small weather dashboard with a chat assistant:

| Folder                   | What it is      | Stack                             |
| ------------------------ | --------------- | --------------------------------- |
| [`frontend/`](frontend/) | The dashboard   | React, TypeScript, Vite, Tailwind |
| [`backend/`](backend/)   | The weather API and the assistant | Python, FastAPI, SQLite, OpenAI API |

Each folder has a README with instructions for running it.

---

## 🎯 Your Goals

1. **Refactor** the existing code to make it clean, readable, and aligned with modern best practices.  
   (Think: structure, separation of concerns, typing and validation, error handling, security, accessibility, testing, etc.)
2. **Merge it.** Open a PR with your refactoring in your own copy of the repository and merge it into `main` yourself, during the session.
3. **Add one new AI feature** that makes sense for the app, something small but useful.  
   For example: forecast questions, streaming answers, suggested prompts, etc.
4. We’re more interested in **quality over quantity**.
5. **Think about scale.** Imagine a much larger team maintaining a codebase with 100 times as many endpoints, modules, and components.
