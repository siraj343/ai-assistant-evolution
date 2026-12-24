# Day 08: Put Tool Execution in One Place

The refactor moves function lookup, argument conversion, execution and error
reporting into `run_tool`. [Follow the dispatcher and debug logger](01_Tool_Dispatch_and_Logging.md)
to see how this also fixes the earlier multi-tool result placement.
