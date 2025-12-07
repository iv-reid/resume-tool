# Questions & Answers

**Q**: *"Why did you use Cursor for the workflow implementation, and not EPAM internal products like EPAM AI/Run CodeMie?"*

> Initially considered CodeMie, but at the time it lacked file attachment capabilities needed for providing CVs and job descriptions to the AI agent. Cursor provided excellent support for working with multiple input files, making it the better choice. Recent CodeMie versions now support file attachments, so migration to CodeMie is being considered to minimize the effort needed to adhere to data privacy policies and leverage existing EPAM tools.

**Q**: *"How do you ensure data privacy and confidentiality?"*

> The tool does not implement specific security measures - data processing happens through the AI agent interface where data is sent to the LLM during processing. It is the user's responsibility to anonymize or remove any sensitive information before processing. At minimum, candidate names should be anonymized. Depending on sensitivity requirements, consider also anonymizing client company names and specific project names that could reveal proprietary information or business relationships. No data is permanently stored by the tool itself. After transformation, users should review results and make any necessary adjustments before generating final PDFs.

**Q**: *"What if the AI makes mistakes or inappropriate changes?"*

> While every change is documented with its source and ethical boundaries are in place to prevent fabrication, AI can still manipulate content or hallucinate. It is essential and the full responsibility of the user to thoroughly review and edit all final content before creating the PDF and sharing with clients. Specifically check that skills match the original CV, project details are accurate, and no invented metrics or data points have been added. A helpful approach is to ask specific questions about the source for certain information in the final output. This helps identify when data points were invented without trusted sources. The tool provides change documentation to help with review, but human validation is essential.

**Q**: *"Could information from different candidates get mixed during processing?"*

> Yes, this is a valid concern. When processing multiple candidates in the same context, there's risk of cross-contamination where details from one CV could inadvertently appear in another's refined CV. Current safeguards include change documentation, source attribution, and sequential processing, but they don't eliminate the risk entirely. It's your responsibility to verify that each refined CV contains only information from that candidate's original CV. A potential future improvement would be splitting processing across isolated sub-agents (possibly using Claude Code functionality), but this hasn't been implemented yet. If anyone wants to experiment with addressing this specific concern, I'd be very interested in seeing the results and integrating improvements into the tool.

**Q**: *"How accurate and consistent are the tool outputs?"*

> Due to the nature of AI processing, you shouldn't expect exactly identical outputs across different runs. However, extensive guardrails, instructions, and checklists have been implemented to make the output as predictable and tailored to specific requirements as possible. The tool has been tested with dozens of executions and continuously improved based on real outputs. There's always opportunity to make it better, and future users are encouraged to submit suggestions for improvements, customizations, and additions as merge requests [here](https://git.epam.com/dima_kalchevsky/epam-cv). Your feedback and contributions will help make the tool even better for everyone.

**Q**: *"Can I customize the tool for my specific needs?"*

> Yes, absolutely. The tool is fully customizable and extendable - you have complete control over scoring factors, output formats, branding, content structure, guardrails, instructions, validation checklists, and all workflow stages. Templates, CSS styling, EPAM branding, and any other components can be easily adjusted based on personal preferences, different clients, or specific project requirements. Any customization is possible.
