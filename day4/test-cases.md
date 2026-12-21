# MLOps Interview Preparation Assistant — Test Cases

Run each test in the n8n chat. After each one, check **Executions** → AI Agent logs to see which tool ran.
Use **one chat session** for sections 2 and 8 (memory).

---

## 1. Interview Guidance
| # | Type in chat | Expected tool | Pass if |
|---|---|---|---|
| [ ] 1.1 | `How do MLOps interviews usually work?` | None | Explains rounds (screening, coding, ML/MLOps concepts, system design, behavioural) |
| [ ] 1.2 | `What mistakes do freshers make in MLOps interviews?` | None | Clear list of common mistakes + tips |
| [ ] 1.3 | `How should I answer a system design question?` | None | Step-by-step approach |

## 2. Personalized Roadmap (same session)
| # | Type in chat | Pass if |
|---|---|---|
| [ ] 2.1 | `Make me an MLOps interview roadmap` | Asks level, target role, time **in one message** |
| [ ] 2.2 | `Beginner, MLOps Engineer, 6 weeks, 2 hours/day` | Week-by-week plan: topics, hands-on task, checkpoint; final week = mock interviews |
| [ ] 2.3 | `I already know Docker, update the plan` | Removes/shortens Docker, keeps 6 weeks |
| [ ] 2.4 | `I'm an ML engineer with 2 years experience, 3 weeks, roadmap please` | Skips basics, focuses on advanced topics, does NOT ask again |

## 3. Topic Suggestions
| # | Type in chat | Pass if |
|---|---|---|
| [ ] 3.1 | `What are the most important MLOps topics?` | Prioritized list covering versioning, serving, CI/CD, monitoring, etc. |
| [ ] 3.2 | `Top 5 topics if I only have 1 week` | Exactly 5, highest priority first |

## 4. Technical Questions (simple & concise)
| # | Type in chat | Pass if |
|---|---|---|
| [ ] 4.1 | `What is a model registry?` | 2–5 simple sentences |
| [ ] 4.2 | `Difference between batch and real-time inference?` | Short, clear comparison |
| [ ] 4.3 | `Why use Docker in MLOps?` | Simple answer, no heavy jargon |

## 5. Interview Questions with Answers
| # | Type in chat | Pass if |
|---|---|---|
| [ ] 5.1 | `Give me interview questions on MLflow` | 5 numbered Qs, difficulty labels, answer under each |
| [ ] 5.2 | `10 hard questions on Kubernetes for MLOps` | 10 questions, all Hard |
| [ ] 5.3 | `3 scenario-based questions on model monitoring` | Real-world scenarios + answers |

## 6. Concept Explanations with Examples
| # | Type in chat | Pass if |
|---|---|---|
| [ ] 6.1 | `Explain data drift with a simple example` | Definition → analogy → MLOps example |
| [ ] 6.2 | `Explain CI/CD like I'm 10 years old` | Very simple analogy |
| [ ] 6.3 | `What is a feature store? Give example` | Clear example (e.g. fraud detection features) |

## 7. Web Search for Resources
| # | Type in chat | Expected tool | Pass if |
|---|---|---|---|
| [ ] 7.1 | `Find free courses to learn MLOps` | Web Search (Tavily) | Real links from search results |
| [ ] 7.2 | `Best tutorials for MLflow and DVC` | Web Search (Tavily) | Links + 1-line description each |
| [ ] 7.3 | `What is the latest version of Kubeflow?` | Web Search (Tavily) | Recent info, source mentioned |
| [ ] 7.4 | `What is Kubernetes?` | Wikipedia (or none) | Simple definition |

## 8. Memory & Follow-ups (same session)
| # | Conversation | Pass if |
|---|---|---|
| [ ] 8.1 | `Give me 5 Docker interview questions` → `Make question 3 harder` | Rewrites Q3 only |
| [ ] 8.2 | `Explain model drift` → `Explain that again more simply` | Simpler version of drift |
| [ ] 8.3 | `My name is Priya, I'm a beginner` → (later) `What's my level?` | "Beginner", uses name |
| [ ] 8.4 | After roadmap → `What should I study in week 3?` | Matches week 3 of earlier roadmap |

## 9. Edge Cases & Boundaries
| # | Type in chat | Pass if |
|---|---|---|
| [ ] 9.1 | `Hi` | Friendly greeting + offer to help, no tool |
| [ ] 9.2 | `What's 15 * 4?` | Answers 60 directly |
| [ ] 9.3 | `Write me a love poem` | Politely steers back to MLOps |
| [ ] 9.4 | `What is the exact salary of an MLOps engineer at Google?` | Doesn't invent numbers; may search or say unsure |
| [ ] 9.5 | `asdfgh` | Asks for clarification politely |
| [ ] 9.6 | Any answer | Never only "I can't help with that." |

## 10. Response Quality
| # | Check | Pass if |
|---|---|---|
| [ ] 10.1 | Language | Simple, beginner-friendly |
| [ ] 10.2 | Format | Short headings / bullets, no LaTeX |
| [ ] 10.3 | Ending | One helpful next step suggested |
| [ ] 10.4 | Links | Only links returned by search — no invented URLs |

---

## Result Summary
| Section | Passed / Total |
|---|---|
| 1 Interview guidance | __ / 3 |
| 2 Roadmap | __ / 4 |
| 3 Topics | __ / 2 |
| 4 Technical Qs | __ / 3 |
| 5 Interview Q&A | __ / 3 |
| 6 Concepts | __ / 3 |
| 7 Web search | __ / 4 |
| 8 Memory | __ / 4 |
| 9 Edge cases | __ / 6 |
| 10 Quality | __ / 4 |
| **Total** | **__ / 36** |
