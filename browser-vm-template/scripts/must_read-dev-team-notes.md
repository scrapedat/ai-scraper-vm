# Must Read: Dev Team Notes for Working with AI in Codebases 🤖💡

3. Enforce Best Practices and Standards 🛠️
A well-structured and standardized codebase is easier for all of us to understand and work with.

Rule: Eliminate redundancy at the code level.

Actionable Step: give yourself time to identify and refactor redundant functions. A prompt might be: "Analyze module_A.py and module_B.py. Identify any functions that perform the same task and consolidate them into a single utility module."

Rule: Use a linter to ensure consistency.

Actionable Step: The linter rules for your codebase should be made available to the team. This prevents it from introducing new, inconsistent code styles or leaving behind undefined variables, which a linter would flag.

Rule: Use well-defined data structures.

Actionable Step: Ensure that all variables are explicitly defined and, in Python, use type hinting (param: str) for all functions. This helps the AI understand the expected data format, preventing it from passing incorrect variables or creating redundant data structures.

To build an optimal system with a stop-and-continue or looping mechanism, you need a "Plan and Execute" agent framework. This approach breaks down a large task into smaller, manageable steps, allowing the AI to pause, reflect, and correct its course.

The "Plan and Execute" Loop
Plan: The AI receives a high-level prompt. It then uses its reasoning to generate a detailed, step-by-step plan. This plan should be broken down into individual, discrete actions.

Execute: The system sends the first step of the plan to the appropriate VM (e.g., ai-scraper-vm).

Evaluate & Iterate: The VM executes the step and publishes the result to an MQTT topic (e.g., ai/orchestrator/job_progress). The AI, subscribed to this topic, evaluates the outcome.

Stop or Continue:

Continue: If the step was successful, the AI proceeds to the next step in its plan.

Stop/Self-Correct: If the step failed or the output wasn't what was expected, the AI "stops" its current execution path. It can then either:

Reflect: Re-evaluate the situation, analyze the error log, and modify its plan. For example, if a scraper was blocked, the AI can formulate a new plan to use a different scraping method or proxy.

for the larger model working to develop logic for scraping, manipulating websites, browsing, etc when it runs into bigger issues - Request Human Intervention: If the issue is outside of its capabilities, the smaller models can send a message to the dashboard, prompting the main scraping orchestrator, to search the web for assistance, GitHub, Stack Overflow, Redis docs, etc. while also notifying a human team member by keeping them in the loop via the dashboard.

This loop ensures that the AI's actions are deliberate and validated at each stage, preventing it from wasting time on a flawed path.