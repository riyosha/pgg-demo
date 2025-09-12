# Public Goods Game (PGG) - oTree Implementation

A web-based implementation of a public goods game experiment using oTree, designed for online data collection via Amazon MTurk or other platforms.

## Game Overview

This is a multi-round public goods game where participants make contribution decisions in groups. Each participant receives an endowment and decides how much to contribute to a group project that benefits everyone.

### Game Flow

1. **Introduction Page** (Round 1 only)
   - Explains game rules and parameters
   - Shows group size, endowment, number of rounds, efficiency factor

2. **Control Questions** (Round 1 only)
   - 4 comprehension questions to ensure understanding
   - Players must answer all correctly to proceed
   - Questions test understanding of payoff calculations

3. **Round Start Wait Page** (Rounds 2+)
   - **Synchronization feature**: Ensures all players start each round together
   - No player can proceed until ALL group members are ready

4. **Contribution Page** (All rounds)
   - 60-second timer for decision making
   - Slider interface for choosing contribution (0 to endowment)
   - Auto-submission with average of previous round if timeout

5. **Group Wait Page**
   - Waits for all group members to submit contributions
   - Calculates group earnings

6. **First Stage Results** (All rounds)
   - Shows all contributions and total group investment
   - 30-second auto-advance timer

7. **Final Round Results** (Punishment condition only)
   - Shows punishment effects (if applicable)

8. **Final Game Results** (Last round only)
   - Shows total accumulated payoff
   - Converts to dollar amount (multiply by 2)

## Screenshots of the UI 

## Screenshots of the UI 

![Screenshot 1](./screenshots/Screenshot%202025-09-12%20at%2011.42.11%20AM.png)

![Screenshot 2](./screenshots/Screenshot%202025-09-12%20at%2011.42.30%20AM.png)

![Screenshot 3](./screenshots/Screenshot%202025-09-12%20at%2011.42.48%20AM.png)

![Screenshot 4](./screenshots/Screenshot%202025-09-12%20at%2011.43.05%20AM.png)

![Screenshot 5](./screenshots/Screenshot%202025-09-12%20at%2011.43.17%20AM.png)

![Screenshot 6](./screenshots/Screenshot%202025-09-12%20at%2011.44.43%20AM.png)

![Screenshot 7](./screenshots/Screenshot%202025-09-12%20at%2011.44.54%20AM.png)

![Screenshot 8](./screenshots/Screenshot%202025-09-12%20at%2011.45.11%20AM.png)

![Screenshot 9](./screenshots/Screenshot%202025-09-12%20at%2011.45.35%20AM.png)



## Configuration & Customization

### Key Parameters (in `public_goods_game/models.py`)

```python
class Constants(BaseConstants):
    players_per_group = 3        # Number of players per group
    num_rounds = 10              # Number of game rounds
    endowment = 20               # Starting tokens per round
    efficiency_factor = 1.5      # Multiplier for group investment
```

### Timer Settings

- **Contribution timer**: 60 seconds (`pages.py` line 70)
- **Results pages**: 30 seconds auto-advance
- **Change timers**: Modify `timeout_seconds` in respective page classes

### Control Questions

Located in `ControlQuestions` class (`pages.py` lines 35-50):
```python
solutions = {
    "control_question_1a": 6,    # Expected answer for question 1a
    "control_question_1b": 20,   # Expected answer for question 1b
    "control_question_2a": 11,   # Expected answer for question 2a
    "control_question_2b": 13,   # Expected answer for question 2b
}
```

### Session Configuration

In `settings.py`:
```python
SESSION_CONFIGS = [
    dict(
        name='public_goods_game',
        app_sequence=['public_goods_game'],
        num_demo_participants=3,     # For testing
        # Add custom parameters here if needed
    ),
]
```

## Project Structure

- `PGG_data_collection/`
  - `__init__.py`: Initialization file for the app.
  - `models.py`: Contains the models for the game, including `Constants`, `Subsession`, `Group`, and `Player`.
  - `pages.py`: Defines the pages of the game, including `IntroductionPage`, `Contribution`, `GroupWaitPage`, `FirstStageResults`, and `ObservationPage`.
  - `tests.py`: Contains tests for the game.
  - `_templates/`: Directory containing HTML templates for the game.
  - `settings.py`: Configuration settings for the game.
  - `requirements.txt`: Lists the dependencies required for the project.

## Deployment on Heroku

### Prerequisites
- Heroku account
- Heroku CLI installed
```bash
brew install heroku #macOS
```

### Step 1: Prepare Your App

1. **Environment Variables**: Create/update `.env` file (already in `.gitignore`):

```bash
# for local development and testing
echo "OTREE_ADMIN_PASSWORD=your_secure_password" > .env
echo "OTREE_SECRET_KEY=random_secret_key" >> .env
```

### Step 2: Deploy to Heroku

```bash
# Navigate to project directory
cd /path/to/PGG_data_collection

# Create Heroku app
heroku create pgg-app-name
heroku git:remote -a pgg-app-name

# Set environment variables for production
heroku config:set OTREE_PRODUCTION=1
heroku config:set OTREE_ADMIN_PASSWORD=your_secure_password --app pgg-app-name
heroku config:set OTREE_SECRET_KEY=your_random_secret_key --app pgg-app-name
heroku config:set OTREE_AUTH_LEVEL=STUDY --app pgg-app-name

# Add Heroku Postgres database
heroku addons:create heroku-postgresql:essential-0

# Deploy
git push heroku main

# Scale dynos
heroku ps:scale web=1 worker=1
```

### Step 3: Access Your Deployed Game

```bash
# Open your app
heroku open
```
Copy the link of the website.

### Creating Sessions for Data Collection From Participants

1. Go to your Heroku app URL (the one opened by the command 'heroku open')
2. Login with admin credentials
3. Click "Sessions" → "Create new session"
4. Set number of participants
5. Get participant links for MTurk/distribution

## Data Access & Analysis

### Method 1: Download from Admin Interface

1. Go to your app's admin interface
2. Click "Data" → "All apps"
3. Download Excel or CSV files
4. Files include:
   - `Player.csv`: Individual player data per round
   - `Group.csv`: Group-level data per round
   - `Session.csv`: Session metadata


### Method 2: Direct Database Access

```bash
# Connect to Heroku Postgres database
heroku pg:psql --app pgg-app-name

# List all tables in the database
\dt

# Get detailed schema for a specific table
\d public_goods_game_player
```

### Key Data Fields

**Player-level data:**
- `id`: Unique player identifier
- `id_in_group`: Player's position in group (1, 2, 3 etc)
- `round_number`: Current round number
- `_payoff`: Final payoff for the round (stored as text)
- `payoff_from_private`: Earnings from tokens kept for self
- `payoff_from_public`: Earnings from group contributions
- `endowment`: Starting tokens for the round
- `gross_profit`: Total payoff
- `public_investment`: Amount contributed to shared pool
- `control_question_1a`: Answer to control question 1a
- `control_question_1b`: Answer to control question 1b
- `control_question_2a`: Answer to control question 2a
- `control_question_2b`: Answer to control question 2b
- `round_number`: Current round number
- `subsession_id`: Links to subsession (round) data
- `group_id`: Links to group data




## Local Testing 

```bash
# Run development server
otree devserver

# Access at: http://localhost:8000/demo/public_goods_game
```