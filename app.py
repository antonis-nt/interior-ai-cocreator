import hashlib
import time
import uuid
from pathlib import Path

import streamlit as st

from utils.db_utils import (
    register_participant,
    update_participant,
    save_task_result,
    save_final_preference,
)

from utils.image_utils import (
    generate_redesign,
    refine_redesign,
)

from utils.llm_utils import (
    get_design_suggestions,
    get_one_shot_design,
)


# CONFIGURATION

st.set_page_config(
    page_title="AI Interior Design Study",
    page_icon="🏠",
    layout="centered",
)


ROOMS = {
    "A": Path("images/living_room_a.jpg"),
    "B": Path("images/living_room_b.jpg"),
}


# Internal limit
MAX_REFINEMENTS = 4


# QUESTIONNAIRE

QUESTIONNAIRE = {
    "control": (
        "I felt in control of the design process."
    ),

    "ownership": (
        "The final design felt like something I helped create."
    ),

    "satisfaction": (
        "I was satisfied with the final design."
    ),

    "creativity": (
        "I found the final design creative."
    ),

    "useful_ideas": (
        "The AI contributed useful creative ideas."
    ),

    "collaboration": (
        "I felt like I was collaborating with the AI."
    ),
}


# HELPER FUNCTIONS

def generate_participant_id() -> str:
    """
    Create a short anonymous participant code.
    """

    random_part = (
        uuid.uuid4()
        .hex[:6]
        .upper()
    )

    return f"P-{random_part}"


def get_assignment(
    participant_id: str,
):
    """
    Assign participant to one of four
    counterbalanced experimental groups.
    """

    digest = hashlib.sha256(
        participant_id.encode("utf-8")
    ).hexdigest()

    group = int(
        digest,
        16,
    ) % 4


    assignments = {

        # Group 0
        # Task 1: one-shot + Room A
        # Task 2: co-creative + Room B
        0: [
            {
                "condition": "oneshot",
                "room_id": "A",
            },
            {
                "condition": "cocreative",
                "room_id": "B",
            },
        ],

        # Group 1
        # Task 1: co-creative + Room A
        # Task 2: one-shot + Room B
        1: [
            {
                "condition": "cocreative",
                "room_id": "A",
            },
            {
                "condition": "oneshot",
                "room_id": "B",
            },
        ],

        # Group 2
        # Task 1: one-shot + Room B
        # Task 2: co-creative + Room A
        2: [
            {
                "condition": "oneshot",
                "room_id": "B",
            },
            {
                "condition": "cocreative",
                "room_id": "A",
            },
        ],

        # Group 3
        # Task 1: co-creative + Room B
        # Task 2: one-shot + Room A
        3: [
            {
                "condition": "cocreative",
                "room_id": "B",
            },
            {
                "condition": "oneshot",
                "room_id": "A",
            },
        ],
    }


    return (
        group,
        assignments[group],
    )


def reset_task_state():
    """
    Clear temporary information
    before starting a new task.
    """

    st.session_state.suggestions = []

    st.session_state.current_image_path = ""

    st.session_state.refinement_count = 0

    st.session_state.current_task_data = {}

    st.session_state.task_start_time = (
        time.time()
    )

    st.session_state.design_duration_seconds = (
        0.0
    )


def record_design_duration():
    """
    Stop design timer before questionnaire.
    """

    start_time = float(
        st.session_state.task_start_time
    )


    if start_time > 0:

        st.session_state.design_duration_seconds = (
            round(
                time.time() - start_time,
                1,
            )
        )

    else:

        st.session_state.design_duration_seconds = (
            0.0
        )


def move_to_questionnaire(
    task_number: int,
):
    """
    Finish design timing and move
    participant to questionnaire.
    """

    record_design_duration()


    update_participant(
        st.session_state.participant_id,

        last_stage=(
            f"task_{task_number}_questionnaire"
        ),
    )


    st.session_state.stage = (
        "questionnaire"
    )

    st.rerun()


# INITIAL SESSION STATE

if "stage" not in st.session_state:

    st.session_state.stage = (
        "welcome"
    )


if "participant_id" not in st.session_state:

    st.session_state.participant_id = (
        generate_participant_id()
    )


if "assignment_group" not in st.session_state:

    st.session_state.assignment_group = -1


if "tasks" not in st.session_state:

    st.session_state.tasks = []


if "task_index" not in st.session_state:

    st.session_state.task_index = 0


if "suggestions" not in st.session_state:

    st.session_state.suggestions = []


if "current_image_path" not in st.session_state:

    st.session_state.current_image_path = ""


if "refinement_count" not in st.session_state:

    st.session_state.refinement_count = 0


if "current_task_data" not in st.session_state:

    st.session_state.current_task_data = {}


if "task_start_time" not in st.session_state:

    st.session_state.task_start_time = 0.0


if "design_duration_seconds" not in st.session_state:

    st.session_state.design_duration_seconds = 0.0


if "task_summaries" not in st.session_state:

    st.session_state.task_summaries = []


# WELCOME SCREEN

if st.session_state.stage == "welcome":

    st.title(
        "AI Interior Design Study"
    )


    st.write(
        """
In this study, you will complete **two interior-design tasks**
using two different AI-assisted workflows.

For each task:

1. You will be shown a room.
2. You will describe how you would like to redesign it.
3. You will use the AI system to create a redesign.
4. You will answer a short questionnaire.

The study focuses on your experience with the design process.

There are no right or wrong answers.
"""
    )


    st.info(
        "An anonymous participant code has been generated "
        "automatically. You do not need to enter any "
        "personal information."
    )


    st.subheader(
        "Your participant code"
    )


    st.code(
        st.session_state.participant_id
    )


    st.caption(
        "This code is used only to connect your responses "
        "across the two design tasks."
    )


    if st.button(
        "Start study",
        type="primary",
    ):

        try:

            group, tasks = get_assignment(
                st.session_state.participant_id
            )


            # Register participant in Supabase
            register_participant(
                {
                    "participant_id": (
                        st.session_state.participant_id
                    ),

                    "assignment_group": group,

                    "started": True,

                    "task1_condition": (
                        tasks[0]["condition"]
                    ),

                    "task1_room": (
                        tasks[0]["room_id"]
                    ),

                    "task1_completed": False,

                    "task2_condition": (
                        tasks[1]["condition"]
                    ),

                    "task2_room": (
                        tasks[1]["room_id"]
                    ),

                    "task2_completed": False,

                    "final_completed": False,

                    "last_stage": (
                        "task_1_started"
                    ),
                }
            )


            st.session_state.assignment_group = (
                group
            )

            st.session_state.tasks = (
                tasks
            )

            st.session_state.task_index = (
                0
            )

            st.session_state.task_summaries = (
                []
            )


            reset_task_state()


            st.session_state.stage = (
                "task"
            )


            st.rerun()


        except Exception as error:

            st.error(
                "The study could not start because "
                "the database connection failed."
            )

            st.exception(error)


# DESIGN TASK

elif st.session_state.stage == "task":

    task_index = (
        st.session_state.task_index
    )

    task_number = (
        task_index + 1
    )

    tasks = (
        st.session_state.tasks
    )


    if not tasks:

        st.error(
            "Experiment tasks were not initialized."
        )

        st.stop()


    task = tasks[
        task_index
    ]


    condition = (
        task["condition"]
    )

    room_id = (
        task["room_id"]
    )

    room_path = (
        ROOMS[room_id]
    )


    if not room_path.exists():

        st.error(
            f"Missing room image: {room_path}"
        )

        st.stop()


    st.progress(
        task_number / 2
    )


    st.title(
        f"Design Task {task_number}"
    )


    st.caption(
        f"Task {task_number} of 2"
    )


    st.write(
        """
Imagine that this is a room you would like to redesign.

Use the AI system below to create a version of the room
that matches your own preferences.
"""
    )


    st.image(
        str(room_path),
        caption="Room to redesign",
        use_container_width=True,
    )


    # ONE-SHOT CONDITION
    if condition == "oneshot":

        if not st.session_state.current_image_path:

            user_preferences = (
                st.text_area(
                    "How would you like to redesign this room?",

                    placeholder=(
                        "For example: I want the room "
                        "to feel warmer, calmer and "
                        "more modern. Keep the sofa "
                        "and floor."
                    ),

                    key=(
                        f"oneshot_prompt_"
                        f"{task_index}"
                    ),
                )
            )


            if st.button(
                "Generate redesign",

                disabled=(
                    not user_preferences.strip()
                ),

                key=(
                    f"oneshot_generate_"
                    f"{task_index}"
                ),
            ):

                try:

                    with st.spinner(
                        "Creating your redesign..."
                    ):

                        design = (
                            get_one_shot_design(
                                user_preferences
                            )
                        )


                        result_path = (
                            generate_redesign(
                                image_path=(
                                    str(room_path)
                                ),

                                user_preferences=(
                                    user_preferences
                                ),

                                design_name=(
                                    design["name"]
                                ),

                                design_description=(
                                    design[
                                        "description"
                                    ]
                                ),
                            )
                        )


                        st.session_state.current_image_path = (
                            result_path
                        )


                        st.session_state.current_task_data = {

                            "user_prompt": (
                                user_preferences
                            ),

                            "design_name": (
                                design["name"]
                            ),

                            "design_description": (
                                design[
                                    "description"
                                ]
                            ),

                            "additional_request": "",

                            "refinements": [],
                        }


                        st.rerun()


                except Exception as error:

                    st.error(
                        "Something went wrong while "
                        f"generating the redesign: {error}"
                    )


        else:

            st.divider()


            st.subheader(
                "Your redesign"
            )


            st.image(
                st.session_state.current_image_path,
                use_container_width=True,
            )


            st.info(
                "This is the final redesign for this task."
            )


            if st.button(
                "Continue to questionnaire",

                key=(
                    f"oneshot_continue_"
                    f"{task_index}"
                ),

                type="primary",
            ):

                try:

                    move_to_questionnaire(
                        task_number
                    )

                except Exception as error:

                    st.error(
                        "The database could not update "
                        "your progress."
                    )

                    st.exception(error)


    # CO-CREATIVE CONDITION

    elif condition == "cocreative":

        # INITIAL PREFERENCES
        if (
            not st.session_state.suggestions
            and
            not st.session_state.current_image_path
        ):

            user_preferences = (
                st.text_area(
                    "How would you like to redesign this room?",

                    placeholder=(
                        "For example: I want the room "
                        "to feel warmer, calmer and "
                        "more modern. Keep the sofa "
                        "and floor."
                    ),

                    key=(
                        f"cocreative_prompt_"
                        f"{task_index}"
                    ),
                )
            )


            if st.button(
                "Suggest design directions",

                disabled=(
                    not user_preferences.strip()
                ),

                key=(
                    f"suggest_{task_index}"
                ),
            ):

                try:

                    with st.spinner(
                        "Creating design ideas..."
                    ):

                        suggestions = (
                            get_design_suggestions(
                                user_preferences
                            )
                        )


                        st.session_state.suggestions = (
                            suggestions
                        )


                        st.session_state.current_task_data = {

                            "user_prompt": (
                                user_preferences
                            ),

                            "design_name": "",

                            "design_description": "",

                            "additional_request": "",

                            "refinements": [],
                        }


                        st.rerun()


                except Exception as error:

                    st.error(
                        "Something went wrong while "
                        f"creating suggestions: {error}"
                    )


        # CHOOSE DESIGN DIRECTION
        if (
            st.session_state.suggestions
            and
            not st.session_state.current_image_path
        ):

            st.divider()


            st.subheader(
                "Choose a design direction"
            )


            suggestions = (
                st.session_state.suggestions
            )


            option_labels = [

                (
                    f"{suggestion['name']} — "
                    f"{suggestion['description']}"
                )

                for suggestion
                in suggestions
            ]


            selected_label = (
                st.radio(
                    "AI suggestions",

                    option_labels,

                    index=None,

                    key=(
                        f"design_choice_"
                        f"{task_index}"
                    ),
                )
            )


            additional_request = (
                st.text_input(
                    "Anything you want to add or change?",

                    placeholder=(
                        "For example: Keep the sofa "
                        "and do not add many plants."
                    ),

                    key=(
                        f"additional_request_"
                        f"{task_index}"
                    ),
                )
            )


            selected_suggestion = None


            if selected_label is not None:

                selected_index = (
                    option_labels.index(
                        selected_label
                    )
                )


                selected_suggestion = (
                    suggestions[
                        selected_index
                    ]
                )


            if st.button(
                "Generate redesign",

                disabled=(
                    selected_suggestion
                    is None
                ),

                key=(
                    f"cocreative_generate_"
                    f"{task_index}"
                ),
            ):

                if selected_suggestion is None:

                    st.error(
                        "Please choose a design "
                        "direction first."
                    )


                else:

                    try:

                        with st.spinner(
                            "Creating your redesign..."
                        ):

                            selected_name = (
                                selected_suggestion[
                                    "name"
                                ]
                            )


                            selected_description = (
                                selected_suggestion[
                                    "description"
                                ]
                            )


                            result_path = (
                                generate_redesign(
                                    image_path=(
                                        str(
                                            room_path
                                        )
                                    ),

                                    user_preferences=(
                                        st.session_state
                                        .current_task_data[
                                            "user_prompt"
                                        ]
                                    ),

                                    design_name=(
                                        selected_name
                                    ),

                                    design_description=(
                                        selected_description
                                    ),

                                    additional_request=(
                                        additional_request
                                    ),
                                )
                            )


                            st.session_state.current_image_path = (
                                result_path
                            )


                            st.session_state.current_task_data[
                                "design_name"
                            ] = selected_name


                            st.session_state.current_task_data[
                                "design_description"
                            ] = selected_description


                            st.session_state.current_task_data[
                                "additional_request"
                            ] = additional_request


                            st.session_state.refinement_count = (
                                0
                            )


                            st.rerun()


                    except Exception as error:

                        st.error(
                            "Something went wrong while "
                            f"generating the redesign: {error}"
                        )


        # REFINEMENTS
        if st.session_state.current_image_path:

            st.divider()


            st.subheader(
                "Current design"
            )


            st.image(
                st.session_state.current_image_path,
                use_container_width=True,
            )


            refinement_count = (
                st.session_state.refinement_count
            )


            # FIRST REFINEMENT
            if refinement_count == 0:

                st.info(
                    "Please make at least one refinement "
                    "to experience the iterative "
                    "design process."
                )


                refinement_request = (
                    st.text_area(
                        "What would you like to change?",

                        placeholder=(
                            "For example: Make the rug "
                            "darker, add more storage, "
                            "and keep everything else "
                            "similar."
                        ),

                        key=(
                            f"refinement_"
                            f"{task_index}_0"
                        ),
                    )
                )


                if st.button(
                    "Apply refinement",

                    disabled=(
                        not refinement_request.strip()
                    ),

                    key=(
                        f"refine_button_"
                        f"{task_index}_0"
                    ),

                    type="primary",
                ):

                    try:

                        with st.spinner(
                            "Refining your design..."
                        ):

                            new_image_path = (
                                refine_redesign(
                                    image_path=(
                                        st.session_state
                                        .current_image_path
                                    ),

                                    user_feedback=(
                                        refinement_request
                                    ),
                                )
                            )


                            st.session_state.current_image_path = (
                                new_image_path
                            )


                            refinements = (
                                st.session_state
                                .current_task_data[
                                    "refinements"
                                ]
                            )


                            refinements.append(
                                refinement_request
                            )


                            st.session_state.refinement_count = (
                                1
                            )


                            st.rerun()


                    except Exception as error:

                        st.error(
                            "Something went wrong while "
                            f"refining the design: {error}"
                        )


            # OPTIONAL FURTHER REFINEMENTS
            elif refinement_count < MAX_REFINEMENTS:

                st.success(
                    "Your changes have been applied."
                )


                st.write(
                    """
You can make another refinement,
or continue if you are already happy with the design.
"""
                )


                refinement_request = (
                    st.text_area(
                        "Would you like to change anything else?",

                        placeholder=(
                            "Describe any additional "
                            "changes you would like."
                        ),

                        key=(
                            f"refinement_"
                            f"{task_index}_"
                            f"{refinement_count}"
                        ),
                    )
                )


                col1, col2 = (
                    st.columns(2)
                )


                with col1:

                    if st.button(
                        "Refine again",

                        disabled=(
                            not refinement_request.strip()
                        ),

                        key=(
                            f"refine_button_"
                            f"{task_index}_"
                            f"{refinement_count}"
                        ),
                    ):

                        try:

                            with st.spinner(
                                "Refining your design..."
                            ):

                                new_image_path = (
                                    refine_redesign(
                                        image_path=(
                                            st.session_state
                                            .current_image_path
                                        ),

                                        user_feedback=(
                                            refinement_request
                                        ),
                                    )
                                )


                                st.session_state.current_image_path = (
                                    new_image_path
                                )


                                refinements = (
                                    st.session_state
                                    .current_task_data[
                                        "refinements"
                                    ]
                                )


                                refinements.append(
                                    refinement_request
                                )


                                st.session_state.refinement_count += (
                                    1
                                )


                                st.rerun()


                        except Exception as error:

                            st.error(
                                "Something went wrong while "
                                f"refining the design: {error}"
                            )


                with col2:

                    if st.button(
                        "I'm happy with this design",

                        key=(
                            f"finish_refinement_"
                            f"{task_index}_"
                            f"{refinement_count}"
                        ),

                        type="primary",
                    ):

                        try:

                            move_to_questionnaire(
                                task_number
                            )

                        except Exception as error:

                            st.error(
                                "The database could not "
                                "update your progress."
                            )

                            st.exception(error)


            # INTERNAL REFINEMENT LIMIT REACHED
            else:

                st.success(
                    "Your changes have been applied."
                )


                if st.button(
                    "Continue to questionnaire",

                    key=(
                        f"cocreative_continue_"
                        f"{task_index}"
                    ),

                    type="primary",
                ):

                    try:

                        move_to_questionnaire(
                            task_number
                        )

                    except Exception as error:

                        st.error(
                            "The database could not "
                            "update your progress."
                        )

                        st.exception(error)


# QUESTIONNAIRE
elif st.session_state.stage == "questionnaire":

    task_index = (
        st.session_state.task_index
    )

    task_number = (
        task_index + 1
    )

    tasks = (
        st.session_state.tasks
    )


    if not tasks:

        st.error(
            "Experiment tasks were not initialized."
        )

        st.stop()


    task = (
        tasks[task_index]
    )


    condition = (
        task["condition"]
    )

    room_id = (
        task["room_id"]
    )


    st.title(
        f"Task {task_number} Questionnaire"
    )


    st.write(
        """
Please rate your experience with the design process
you just completed.

**1 = Strongly disagree**  
**5 = Strongly agree**
"""
    )


    if st.session_state.current_image_path:

        st.image(
            st.session_state.current_image_path,

            caption="Your final redesign",

            use_container_width=True,
        )


    with st.form(
        key=(
            f"questionnaire_form_"
            f"{task_index}"
        )
    ):

        ratings = {}


        for (
            variable,
            statement,
        ) in QUESTIONNAIRE.items():

            ratings[variable] = (
                st.radio(
                    statement,

                    options=[
                        1,
                        2,
                        3,
                        4,
                        5,
                    ],

                    index=None,

                    horizontal=True,

                    key=(
                        f"q_"
                        f"{task_index}_"
                        f"{variable}"
                    ),
                )
            )


        open_comment = (
            st.text_area(
                (
                    "Optional: What did you like "
                    "or dislike about this "
                    "design process?"
                ),

                key=(
                    f"comment_"
                    f"{task_index}"
                ),
            )
        )


        submitted = (
            st.form_submit_button(
                "Submit questionnaire"
            )
        )


    if submitted:

        if any(
            rating is None
            for rating
            in ratings.values()
        ):

            st.warning(
                "Please answer all six rating "
                "questions before continuing."
            )


        else:

            task_data = (
                st.session_state.current_task_data
            )


            refinements = (
                task_data.get(
                    "refinements",
                    [],
                )
            )


            refinement_1 = (
                refinements[0]
                if len(refinements) > 0
                else ""
            )


            refinement_2 = (
                refinements[1]
                if len(refinements) > 1
                else ""
            )


            refinement_3 = (
                refinements[2]
                if len(refinements) > 2
                else ""
            )


            refinement_4 = (
                refinements[3]
                if len(refinements) > 3
                else ""
            )


            result = {

                "participant_id": (
                    st.session_state.participant_id
                ),

                "assignment_group": (
                    st.session_state.assignment_group
                ),

                "task_number": (
                    task_number
                ),

                "condition": (
                    condition
                ),

                "room_id": (
                    room_id
                ),

                "user_prompt": (
                    task_data.get(
                        "user_prompt",
                        "",
                    )
                ),

                "design_name": (
                    task_data.get(
                        "design_name",
                        "",
                    )
                ),

                "design_description": (
                    task_data.get(
                        "design_description",
                        "",
                    )
                ),

                "additional_request": (
                    task_data.get(
                        "additional_request",
                        "",
                    )
                ),

                "number_of_refinements": (
                    len(refinements)
                ),

                "refinement_1": (
                    refinement_1
                ),

                "refinement_2": (
                    refinement_2
                ),

                "refinement_3": (
                    refinement_3
                ),

                "refinement_4": (
                    refinement_4
                ),

                "final_image_path": (
                    st.session_state.current_image_path
                ),

                "design_duration_seconds": (
                    st.session_state
                    .design_duration_seconds
                ),

                "control": (
                    ratings["control"]
                ),

                "ownership": (
                    ratings["ownership"]
                ),

                "satisfaction": (
                    ratings["satisfaction"]
                ),

                "creativity": (
                    ratings["creativity"]
                ),

                "useful_ideas": (
                    ratings["useful_ideas"]
                ),

                "collaboration": (
                    ratings["collaboration"]
                ),

                "open_comment": (
                    open_comment
                ),
            }


            try:

                # Save task result to Supabase
                save_task_result(
                    result
                )


                # Keep image for final comparison
                st.session_state.task_summaries.append(
                    {
                        "task_number": (
                            task_number
                        ),

                        "condition": (
                            condition
                        ),

                        "room_id": (
                            room_id
                        ),

                        "final_image_path": (
                            st.session_state
                            .current_image_path
                        ),
                    }
                )


                # Move to next task
                if task_index == 0:

                    update_participant(
                        st.session_state.participant_id,

                        task1_completed=True,

                        last_stage=(
                            "task_1_completed"
                        ),
                    )


                    st.session_state.task_index = (
                        1
                    )


                    reset_task_state()


                    update_participant(
                        st.session_state.participant_id,

                        last_stage=(
                            "task_2_started"
                        ),
                    )


                    st.session_state.stage = (
                        "task"
                    )


                else:

                    update_participant(
                        st.session_state.participant_id,

                        task2_completed=True,

                        last_stage=(
                            "task_2_completed"
                        ),
                    )


                    st.session_state.stage = (
                        "final_comparison"
                    )


                st.rerun()


            except Exception as error:

                st.error(
                    "Your answers could not be saved "
                    "to the database. Please do not "
                    "close the page."
                )

                st.exception(error)


# FINAL COMPARISON
elif st.session_state.stage == "final_comparison":

    st.title(
        "Final Comparison"
    )


    st.write(
        """
You have completed both design tasks.

Please compare your overall experience with
**Task 1** and **Task 2**.
"""
    )


    if (
        len(
            st.session_state.task_summaries
        )
        == 2
    ):

        col1, col2 = (
            st.columns(2)
        )


        task_1_summary = (
            st.session_state
            .task_summaries[0]
        )


        task_2_summary = (
            st.session_state
            .task_summaries[1]
        )


        with col1:

            st.subheader(
                "Task 1"
            )


            st.image(
                task_1_summary[
                    "final_image_path"
                ],

                use_container_width=True,
            )


        with col2:

            st.subheader(
                "Task 2"
            )


            st.image(
                task_2_summary[
                    "final_image_path"
                ],

                use_container_width=True,
            )


    with st.form(
        "final_comparison_form"
    ):

        preference = (
            st.radio(
                (
                    "Which design process did "
                    "you prefer overall?"
                ),

                options=[
                    "Task 1",
                    "Task 2",
                    "No preference",
                ],

                index=None,
            )
        )


        reason = (
            st.text_area(
                (
                    "What influenced your preference, "
                    "or why did you have no preference?"
                ),

                placeholder=(
                    "Briefly describe what "
                    "influenced your answer."
                ),
            )
        )


        final_submit = (
            st.form_submit_button(
                "Finish study"
            )
        )


    if final_submit:

        if preference is None:

            st.warning(
                "Please select an answer "
                "before finishing."
            )


        else:

            preferred_condition = (
                "no_preference"
            )


            if preference == "Task 1":

                preferred_condition = (
                    st.session_state
                    .task_summaries[0][
                        "condition"
                    ]
                )


            elif preference == "Task 2":

                preferred_condition = (
                    st.session_state
                    .task_summaries[1][
                        "condition"
                    ]
                )


            final_result = {

                "participant_id": (
                    st.session_state.participant_id
                ),

                "assignment_group": (
                    st.session_state.assignment_group
                ),

                "preference_shown": (
                    preference
                ),

                "preferred_condition": (
                    preferred_condition
                ),

                "reason": (
                    reason
                ),
            }


            try:

                save_final_preference(
                    final_result
                )


                update_participant(
                    st.session_state.participant_id,

                    final_completed=True,

                    last_stage="finished",
                )


                st.session_state.stage = (
                    "finished"
                )


                st.rerun()


            except Exception as error:

                st.error(
                    "Your final response could "
                    "not be saved."
                )

                st.exception(error)


# FINISHED SCREEN
elif st.session_state.stage == "finished":

    st.title(
        "Study Complete"
    )


    st.success(
        "Thank you for participating."
    )


    st.write(
        f"""
Your responses have been recorded.

Your anonymous participant code was:

**{st.session_state.participant_id}**

You may now close this page.
"""
    )