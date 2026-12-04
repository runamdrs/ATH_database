# sql/

Nothing here runs by itself and nothing here is imported by the app —
`db/database.py` holds every query the app actually issues.

| File | What it is |
|---|---|
| `ath_schema_and_data.sql` | **The script to submit and to set up a new machine.** Creates the `ath` database, all fifteen tables, the `athlete_portfolio` view and the sample data. It drops and recreates the tables, so never run it against the shared database |

Every table with a single-column primary key has `AUTO_INCREMENT`. The
junction tables (`activity_participant`, `athlete_sport`, `recruiter_athlete`)
have none and should not get one — their keys are composite and both halves
come from the dropdowns, so there is nothing for MySQL to generate.

## Running it

```powershell
mysql -h <host> -u <user> -p < sql/ath_schema_and_data.sql
```
