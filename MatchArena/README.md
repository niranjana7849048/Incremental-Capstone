
# MatchArena – Real-Time Multiplayer Matchmaking & Leaderboard

## 1. Project Overview

MatchArena is a Python-based, console application developed for Nexus Games Studio. It provides real-time multiplayer matchmaking and leaderboard management.

The system addresses the limitations of batch-based matchmaking by continuously processing player queue entries, matching players based on region and skill rating, and updating leaderboard ratings after match results.

### Key Functionalities

- Continuous player matchmaking.
- Region-based matchmaking.
- Skill-based matchmaking using Ranked and Casual strategies.
- Dynamic skill-band widening.
- Queue management and live queue monitoring.
- Match formation and match-result submission.
- Player rating updates using the Elo rating calculation.
- Regional queue aggregation.
- Match-found notifications.
- Player ban and unban management.
- Leaderboard snapshots.
- Concurrent in-memory queue processing.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Database | Microsoft SQL Server |
| Database Connectivity | pyodbc |
| ODBC Driver | ODBC Driver 18 for SQL Server |
| Testing Framework | Python unittest |
| Concurrency | threading, concurrent.futures, queue |
| Configuration | configparser |
| IDE | Visual Studio Code |
| Operating System | Windows |

## 3. Project Structure

```text
MatchArena/
│
├── database/
│   ├── 01_create_database.sql
│   ├── 02_create_tables.sql
│   ├── 03_insert_sample_data.sql
│   ├── 04_verify_database.sql
│   └── ER_Diagram.png
│
├── entity/
│   ├── player.py
│   ├── matchmaking_queue.py
│   ├── matche.py
│   ├── match_participant.py
│   ├── match_result.py
│   ├── leaderboard_entry.py
│   └── matchmaking_strategy.py
│
├── dao/
│   ├── i_match_arena_service.py
│   ├── match_arena_service_impl.py
│   └── in_memory_analytics.py
│
├── exception/
│   ├── player_not_found_error.py
│   └── player_banned_error.py
│
├── util/
│   ├── db.properties
│   ├── property_util.py
│   └── db_connection.py
│
├── main/
│   ├── domain_model_demo.py
│   ├── simulated_queue_stream.py
│   ├── skill_band_sweep.py
│   ├── regional_queue_aggregation.py
│   ├── match_found_fanout.py
│   ├── in_memory_processing.py
│   └── main_module.py
│
├── tests/
│   ├── test_match_formation.py
│   ├── test_insufficient_players.py
│   ├── test_skill_band_widening.py
│   ├── test_banned_player.py
│   ├── test_nonexistent_player.py
│   ├── test_matchmaking_strategies.py
│   ├── test_concurrent_matchmaking.py
│   ├── test_in_memory_analytics.py
│   ├── test_rating_update.py
│   ├── test_latency.py
│   ├── test_enqueue_validation.py
│   ├── test_dequeue_validation.py
│   ├── test_match_validation.py
│   ├── test_match_result_validation.py
│   ├── test_leaderboard_validation.py
│   ├── test_ban_unban_validation.py
│   └── test_skill_band_boundaries.py
│
├── README.md
└── .gitignore
```

## 4. Database Design

**Database Name:** `MatchArenaDB`

The database contains six relational tables.

| Table | Description |
|---|---|
| Player | Stores player information, region, skill rating and status. |
| MatchmakingQueue | Stores players waiting for matchmaking. |
| Matche | Stores formed match information. |
| MatchParticipant | Maintains the relationship between matches and participating players. |
| MatchResult | Stores match results and winning teams. |
| LeaderboardEntry | Stores player leaderboard ratings. |

### Relationships

- One Player can have multiple matchmaking queue entries.
- One Player can participate in multiple matches.
- One Matche can have multiple MatchParticipant records.
- One Matche can have match result records.
- One Player can have multiple leaderboard entries.

Primary keys and foreign keys maintain relational integrity.

### Database Setup

Execute the SQL scripts in the following order:

1. `database/01_create_database.sql`
2. `database/02_create_tables.sql`
3. `database/03_insert_sample_data.sql`
4. `database/04_verify_database.sql`

These scripts create the database, define tables, insert sample records and verify the database.

**Important:** The sample-data insertion script is not idempotent. Run it only when the database is in its intended initial state. Repeated execution can create duplicate records.

## 5. Database Configuration

Database connection settings are maintained in:

`util/db.properties`

Example configuration:

```ini
[database]
hostname = .\SQLEXPRESS
database = MatchArenaDB
username =
password =
port =
authentication = windows
```

The application uses Windows Authentication to connect to SQL Server.

- `PropertyUtil` reads the configuration and constructs the SQL Server connection string.
- `DBConnection` manages the database connection using `pyodbc`.

## 6. Installation and Setup

### Prerequisites

- Python 3.x
- Microsoft SQL Server
- SQL Server Express or another configured SQL Server instance
- ODBC Driver 18 for SQL Server
- Visual Studio Code

### Install Dependencies

Open the project folder in Visual Studio Code and execute:

```powershell
python -m pip install pyodbc
```

### Verify Python Installation

```powershell
python --version
```

### Database Preparation

1. Ensure SQL Server is running.
2. Configure `util/db.properties`.
3. Execute the database scripts in the specified order.
4. Verify that the database and tables have been created.

## 7. Application Architecture

The application follows a layered architecture.

### 7.1 Entity Layer

The `entity` package contains the domain model classes:

- Player
- MatchmakingQueue
- Matche
- MatchParticipant
- MatchResult
- LeaderboardEntry

These classes encapsulate entity attributes and implement validation.

### 7.2 Matchmaking Strategy

`matchmaking_strategy.py` implements the matchmaking strategy hierarchy.

- **RankedStrategy:** Matches players within a stricter skill-rating range.
- **CasualStrategy:** Supports a wider skill-rating range.

Polymorphism allows the matchmaking processor to use different strategies without requiring type-specific caller logic.

### 7.3 DAO Layer

The DAO layer contains the service interface and its implementation.

`IMatchArenaService` defines eight service operations:

1. `enqueue_player()`
2. `dequeue_player()`
3. `form_match()`
4. `submit_match_result()`
5. `update_rating()`
6. `get_leaderboard_snapshot()`
7. `ban_player()`
8. `unban_player()`

`MatchArenaServiceImpl` implements these operations using parameterised SQL queries and database transactions where required.

### 7.4 Exception Layer

The application defines two custom exceptions:

- `PlayerNotFoundError`
- `PlayerBannedError`

These exceptions handle player-related error conditions.

### 7.5 Utility Layer

The utility package provides:

- **PropertyUtil:** Reads database configuration.
- **DBConnection:** Establishes and manages database connectivity.

### 7.6 Real-Time Processing

The `main` package contains the processing modules:

| Module | Responsibility |
|---|---|
| simulated_queue_stream.py | Produces and consumes queue events. |
| skill_band_sweep.py | Periodically widens skill bands. |
| regional_queue_aggregation.py | Calculates queue information by region. |
| match_found_fanout.py | Distributes match-found notifications. |
| in_memory_processing.py | Processes queue events and forms matches concurrently. |

### 7.7 Main Module

`main_module.py` provides the console-based application interface.

The dashboard supports:

- Queue dashboard.
- Matches-per-minute monitoring.
- Leaderboard display.
- Player ban management.
- Player unban management.
- Dashboard refresh and region selection.

## 8. Running the Application

Execute the following command from the project root directory:

```powershell
python -m main.main_module
```

The application connects to the configured SQL Server database and starts the console dashboard.

Follow the displayed menu options to access the available operations.

## 9. Running the Domain Model Demo

To demonstrate the entity classes, validation and matchmaking strategies:

```powershell
python -m main.domain_model_demo
```

## 10. Unit Testing

The project uses Python's built-in `unittest` framework.

Run the complete test suite from the project root:

```powershell
python -m unittest discover -s tests -v
```

### Test Coverage

| Test Case | Description |
|---|---|
| TC01 | Match formation |
| TC02 | Insufficient players |
| TC03 | Skill-band widening |
| TC04 | Banned player validation |
| TC05 | Nonexistent player handling |
| TC06 | Matchmaking strategies and polymorphism |
| TC07 | Concurrent matchmaking |
| TC08 | In-memory analytics |
| TC09 | Rating update |
| TC10 | Matchmaking latency |

Additional tests cover:

- Enqueue and dequeue validation.
- Match formation validation.
- Match-result validation.
- Leaderboard validation.
- Ban and unban validation.
- Skill-band boundary conditions.

### Recorded Test Execution

The complete test suite was previously executed with the following result:

```text
Ran 42 tests
OK
```

The latency test processed 2,000 simulated players across five regions and formed 1,000 matches.

The maximum measured in-memory player wait time in that run was approximately 0.021 seconds, below the 15-second test target.

**Note:** This latency measurement is from the in-memory processing test, not an end-to-end SQL Server performance benchmark.

## 11. Error Handling and Validation

The application validates inputs before performing service operations.

Examples include:

- Invalid player IDs.
- Invalid match IDs.
- Invalid region values.
- Invalid team selections.
- Missing players.
- Banned players.
- Invalid leaderboard parameters.
- Insufficient players for match formation.

Database operations use transaction handling to commit successful operations and roll back failed operations where implemented.

## 12. Screenshots

The following screenshots should be included as actual execution evidence before final submission:

1. Database tables and relationships.
2. Successful database connection.
3. Domain model demonstration.
4. Queue processing output.
5. Match formation output.
6. Console dashboard.
7. Leaderboard output.
8. Unit test execution showing successful results.

## 13. Project Deliverables

The project covers the four development sprints.

| Sprint | Deliverables |
|---|---|
| Sprint 1 – Database | ER diagram, database creation, tables, constraints, sample data and verification scripts. |
| Sprint 2 – Object-Oriented Programming | Entity classes, encapsulation, matchmaking strategies, polymorphism and domain model demonstration. |
| Sprint 3 – Advanced Programming | Service interface, custom exceptions, analytics, simulated queue stream, scheduled sweep, aggregation and fan-out. |
| Sprint 4 – Integration and Testing | Database connectivity, service implementation, console dashboard, validation, unit tests, latency test and README. |

## 14. Conclusion

MatchArena demonstrates the development of a real-time matchmaking and leaderboard application using Python and Microsoft SQL Server.

The project applies database design, object-oriented programming, polymorphism, concurrency, collection-based processing, database connectivity, exception handling and unit testing to a multiplayer matchmaking scenario.

The implementation provides a foundation for continuous matchmaking, skill-based player grouping, regional queue monitoring and leaderboard management.
