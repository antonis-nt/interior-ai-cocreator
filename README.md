# AI Interior Design Co-Creator

A co-creative AI interior design system developed to compare two different AI-assisted interior design workflows:

- **One-shot workflow** – the user describes how they want to redesign a room and receives one generated redesign.
- **Co-creative workflow** – the AI first proposes several design directions, the user selects one, and then iteratively refines the generated design.

The main research question is whether iterative human–AI co-creation increases users' perceived control, ownership, collaboration, and satisfaction compared with a one-shot AI redesign.

## Live Application

The application is available online:

[AI Interior Design Co-Creator](https://your-app.streamlit.app)

Users can try both the one-shot and co-creative
interior design workflows without installing the
application locally.

## Project Overview

Participants complete two interior design tasks using two different living-room images.

The study uses four counterbalanced assignment groups so that:

- both workflows can appear first,
- both room images are used with both workflows,
- order effects and room effects are reduced.

After each task, participants complete a short questionnaire about:

- control
- ownership
- satisfaction
- creativity
- usefulness of AI ideas
- collaboration

At the end, participants indicate which design process they preferred overall.

## Co-Creative Workflow

The co-creative condition follows this process:

1. The user describes their redesign preferences.
2. The language model proposes three design directions.
3. The user selects one direction and may add extra preferences.
4. The image model generates the redesigned room.
5. The user completes at least one refinement.
6. Further refinements are optional, up to an internal maximum.
7. The participant completes the questionnaire.

## One-Shot Workflow

The one-shot condition follows this process:

1. The user describes their redesign preferences.
2. The system internally creates one design direction.
3. The image model generates one final redesign.
4. The participant completes the questionnaire.

## Project Structure

```text
interior-ai-cocreator/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── images/
│   ├── living_room_a.jpg
│   └── living_room_b.jpg
│
├── utils/
│   ├── db_utils.py
│   ├── image_utils.py
│   └── llm_utils.py
│
└── experiments/
    ├── test_database.py
    ├── test_image.py
    ├── test_llm.py
    └── test_refine.py
```

Generated images, local data, virtual environments, cache files, and secrets are excluded from Git using `.gitignore`.

## Local Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create a local `.env` file containing:

```text
OPENAI_API_KEY=your_openai_api_key
SUPABASE_URL=your_supabase_project_url
SUPABASE_SECRET_KEY=your_supabase_secret_key
```

Do not commit `.env` to GitHub.

## Running the App

Start the Streamlit application with:

```powershell
streamlit run app.py
```

## Database

Supabase is used to store study data persistently.

The project uses three main tables:

- `participants` – tracks participant progress and incomplete sessions.
- `task_results` – stores questionnaire responses and task-level data.
- `final_preferences` – stores the participant's final workflow preference.

Anonymous participant IDs are generated automatically.

## Experiment Testing

The `experiments/` folder contains small scripts used to test individual system components:

- LLM connection
- image generation
- image refinement
- Supabase database connection

These files are retained for transparency and reproducibility.

## Deployment

The application is intended to be deployed using Streamlit Community Cloud.


## Research Purpose

This system was built for a Computational Creativity research project investigating how interaction design influences the experience of human–AI co-creation in interior design.

The focus is not on developing a new generative model, but on designing and evaluating a structured co-creative interaction between a human user and existing generative AI systems.
