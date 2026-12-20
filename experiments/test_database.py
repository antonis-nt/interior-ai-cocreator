from utils.db_utils import (
    register_participant,
    update_participant,
    save_task_result,
    save_final_preference,
)


TEST_ID = "TEST-DATABASE"


print("1. Registering test participant...")

register_participant(
    {
        "participant_id": TEST_ID,
        "assignment_group": 0,
        "started": True,

        "task1_condition": "oneshot",
        "task1_room": "A",
        "task1_completed": False,

        "task2_condition": "cocreative",
        "task2_room": "B",
        "task2_completed": False,

        "final_completed": False,
        "last_stage": "task_1_started",
    }
)


print("2. Saving test task result...")

save_task_result(
    {
        "participant_id": TEST_ID,
        "task_number": 1,
        "assignment_group": 0,

        "condition": "oneshot",
        "room_id": "A",

        "user_prompt": "Database connection test",
        "design_name": "Test Design",
        "design_description": "Test description",
        "additional_request": "",

        "number_of_refinements": 0,

        "refinement_1": "",
        "refinement_2": "",
        "refinement_3": "",
        "refinement_4": "",

        "final_image_path": "",

        "design_duration_seconds": 1.0,

        "control": 3,
        "ownership": 3,
        "satisfaction": 3,
        "creativity": 3,
        "useful_ideas": 3,
        "collaboration": 3,

        "open_comment": "Database test",
    }
)


print("3. Saving final preference...")

save_final_preference(
    {
        "participant_id": TEST_ID,
        "assignment_group": 0,
        "preference_shown": "Task 1",
        "preferred_condition": "oneshot",
        "reason": "Database connection test",
    }
)


print("4. Updating participant progress...")

update_participant(
    TEST_ID,
    task1_completed=True,
    task2_completed=True,
    final_completed=True,
    last_stage="finished",
)


print()
print("SUCCESS: Supabase database connection works.")