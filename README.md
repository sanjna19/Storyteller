# 🌙 Bedtime Story Generator

A Python-based bedtime story creator designed for children ages 5 to 10.  
The system uses a **storyteller LLM**, a **judge LLM**, and an **automated revision loop** to improve story quality, safety, and readability.  
Built as part of the **Hippocratic AI Coding Assignment**.

---

## 🌙 Overview

The system takes a simple story request from the user and then runs through the following stages:

### **1. Storyteller Agent**

- Generates a full cozy bedtime story using safe, gentle language.
- Ensures the story is appropriate for children ages 5 to 10.

### **2. LLM Judge**

- Reviews the story for:
  - Safety
  - Tone
  - Vocabulary level
  - Coherence
  - Story structure
- Returns **structured JSON feedback**.
- Flags any issues such as complex wording, scary content, or tone mismatch.

### **3. Automated Revision Loop**

- If the judge detects issues, the system automatically improves the story.
- Applies the judge’s **actionable revision instructions**.
- Continues looping until:
  - The story is approved, or
  - Maximum refinement rounds are reached.

### **4. Optional User Revision Loop**

- After approval, the user may optionally request tweaks.
- The system revises the story again while keeping it bedtime-safe.

This multi-step process creates **high-quality, child-friendly stories** by combining generation with validation and refinement.

---

## 🧪 Why a Judge Model?

The judge acts as a second agent that enforces:

- Age appropriateness
- Coherence and logical flow
- Soft and calming bedtime tone
- Simpler vocabulary
- Safety and sensitivity

Using an internal critic significantly improves the final story by ensuring:

✔ No scary or disturbing content  
✔ No overly advanced language  
✔ A clear story arc  
✔ A calm, cozy ending suitable for bedtime

---

## 🧩 Project Structure

storyteller/
│
![alt text](image.png)

---

## 🗂️ Module Responsibilities

### **main.py**

- Provides interactive CLI experience
- Accepts story idea and optional category
- Calls storyteller to generate first draft
- Runs the automated judge loop
- Allows optional user tweaks
- Prints the final bedtime-friendly story

### **prompts.py**

Defines system prompts for:

- **Storyteller:** cozy, gentle bedtime style
- **Judge:** strict evaluator returning JSON feedback
- **Reviser:** improves the story based on judge instructions

Also contains helper functions to build message structures.

### **judge.py**

- Wraps the OpenAI Chat API
- Parses structured JSON from the judge
- Ensures safe fallback behavior if parsing fails
- Returns approval status and revision instructions

---

## 🔐 Environment Setup

### **1. Install dependencies**

```bash
pip install openai==0.28 python-dotenv
```
