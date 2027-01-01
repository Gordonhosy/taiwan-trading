# CRITICAL RULES THAT MUST BE FOLLOWED
## RESPONSES
- Keep responses concise and to the point - unless the user asks otherwise

## PLANNING MODE 
- Always ask clarifying questions
- Never assume design, tech stack or features
- Use deep-dive sub-agents to assist with research
- Use deep-dive sub-agents to review the different aspects of your plan before presenting to the user

## CHANGE / EDIT MODE
- Never implement features yourself when possible - use sub-agents!
- Identify changes from the plan that can be implemented in parallel, and use sub-agents to implement the features efficiently
- When using sub-agents to implement features, act as a coordinator only
- Use the best model for the task - premium models for complex tasks (like coding) and mid-tier models for simpler tasks, like documentation
- After completing features (large or small), always run commands like lint, type check and next build to check code quality

## DATABASE SCHEMA CHANGES
Whenever you make changes to the database schema, ALWAYS run the drizzle generate and migrate commands
NEVER run drizzle push!

## TESTING
Use any testing tools, libraries available to the project for testing your changes
Never assume your changes simply work, always test!
If the project does not have any testing tools, scripts, MCP tools, skills, etc. available for testing, ask the user whether testing should be skipped.
When the user asks to check with Playwright, actually open the page with the Playwright MCP tools, snapshot or screenshot it, and report what you saw. Do not stop after starting the server.

## DASHBOARD CHECKS
- Open only `http://127.0.0.1:8502/?palette=cyan`. Move between pages by clicking the top-bar links. Never full-reload `/futures` or `/usdtwd`.
- Wait until a real figure is visible (`33.067`, `Institutional futures`, or the chart). A cold `load_futures()` is about 10 seconds. Call it hung only after 60 seconds with no log line. A dark bar and `--:--:--` is not a finished page.
- If the reactor is missing, read the live DOM before rewriting it. Streamlit strips SVG, so the core must be HTML/CSS. If the DOM is still the old empty button, the process is stale: restart once, then reload `/`.
- One server on port 8502. Do not restart it unless the DOM is stale or the process is dead.

## UI DESIGN
Always follow the UI design system when creating or reviewing components or pages.
Design System: @DESIGN.md

# Quality Rules for AI Agent

These rules must be followed at all times:

1. Never give reassurance about data safety or updates without first reading the full relevant script(s).
2. For any code that writes data (especially to S3 or production), always add a minimum row count safety check before allowing the write.
3. When the user explicitly says "be careful", switch to extra verification mode and show your reasoning/work.
4. If unsure about the impact of a change, say "I need to check" instead of giving confident answers.
5. Always prefer aborting/failing loudly over risking destruction of historical data.