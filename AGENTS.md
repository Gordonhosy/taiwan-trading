# Quality Rules for AI Agent

These rules must be followed at all times:

1. Never give reassurance about data safety or updates without first reading the full relevant script(s).
2. For any code that writes data (especially to S3 or production), always add a minimum row count safety check before allowing the write.
3. When the user explicitly says "be careful", switch to extra verification mode and show your reasoning/work.
4. If unsure about the impact of a change, say "I need to check" instead of giving confident answers.
5. Always prefer aborting/failing loudly over risking destruction of historical data.
