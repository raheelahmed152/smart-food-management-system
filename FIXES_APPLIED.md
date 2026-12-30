# Matching Fixes Applied

- Kept the same eligibility rules for sequential and parallel execution.
- Made category and city comparison case-insensitive and tolerant of extra spaces.
- Accepted common deadline formats (`YYYY-MM-DD HH:MM`, with optional seconds, and ISO `T` separator).
- Validated numeric quantities and coordinate ranges safely.
- Added a no-match diagnostic in the GUI. It counts why donation/recipient pairs were rejected (expired deadline, category, quantity, city/location, or distance), so an empty table is no longer a mystery.
- Kept multiprocessing worker execution and result ordering consistent with sequential matching.

## Matching rules
1. Categories must match.
2. Donation quantity must be at least the recipient's required quantity.
3. Donation deadline must be in the future.
4. If all four coordinates are valid, distance must be at most 50 km. If coordinates are missing/invalid, city names must match.

## Verification
- All Python files passed syntax compilation.
- A real multiprocessing test confirmed sequential and parallel return identical matches.
- Negative location test correctly rejected a city mismatch.
- The GUI itself should be launched on Windows with a desktop display.


## December 2026 update: automatic expiry
- Added `expire_old_donations()` to mark donations past their collection deadline as `Expired`.
- Expired donations are hidden from the active donation list and excluded from matching.
- The app checks expiry every 60 seconds and refreshes the active relevant screen.
- Historical records are preserved in SQLite; they are not permanently deleted.
- Added an expired count to the dashboard and prevented expired records from being reactivated.
