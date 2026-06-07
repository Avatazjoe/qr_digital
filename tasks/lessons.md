# Lessons Learned: qrdigital Dashboard Implementation

## Session: Production-Ready Full Stack Integration

- **Lesson 1: Multi-Tenant Data Isolation**: When moving from a single-user mockup to a business platform, use a centralized helper (like `get_business()`) in the backend to ensure all queries are automatically filtered by the logged-in user's business context. Bypassing this manually in ViewSets leads to security risks.
- **Lesson 2: Graceful Fallbacks for Empty States**: A dashboard that returns a `404` when a user has no data (e.g., no business record yet) breaks the frontend UI. Always return an empty initialized structure (e.g., `{ active_campaigns: 0 }`) instead of an error for optional relationships.
- **Lesson 3: Snapshotting Values at Redemption**: For financial analytics (like ROI), always snapshot the `reward_value` at the moment of redemption. If a business changes the value of a campaign reward later, it shouldn't retroactively change the historical ROI of past redemptions.
- **Lesson 4: File Integrity via Signals**: Always use Django `post_delete` signals to clean up physical files (Assets, Logos) from the storage layer. Otherwise, the database entries will disappear but the disk will fill up with orphaned "ghost" files.
- **Lesson 5: Async UX via Toasts**: Standard browser `alert()` blocks the main thread and feels unpolished. Implementing a reactive `useToast` composable allows for non-blocking success/error feedback that improves the perceived performance of API calls.
- **Lesson 6: Pagination Awareness**: DRF defaults to paginated results. Frontends must be designed to check for `.results` in the response body to avoid "Array Expected" errors when pagination is enabled in settings.
