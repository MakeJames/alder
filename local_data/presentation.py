"""Example home selections at the local fixture evaluation baseline.

These selections provide useful development scenarios for presentation.
The evaluator will later select activities, messages and context.
"""

from alder.presentation.models import ContextItem, HomeMessage, HomeSelection

HOME_SELECTIONS = (
    HomeSelection(
        household_id="household-8a2d161e-e124-59d5-8a72-a812c10d1e83",
        activity_ids=(
            "activity-beabe3f3-2baa-562f-8307-d4c7d192cbd9",
            "activity-e4f28848-511b-560f-987c-2c397aa150b1",
        ),
        message=HomeMessage(
            "Ready for the playdate?",
            "A little reset today could make tomorrow's playdate easier.",
        ),
        context=(
            ContextItem(
                "New Year playdate",
                "2 January 2027",
                "calendar-2e0fd0c7-1199-5265-9470-3ae7fb126efc",
            ),
        ),
    ),
    HomeSelection(
        household_id="household-2af2-90d3-5efd-9c3e-1f2b4c5d6e7f",
        activity_ids=(
            "activity-aab9e745-ae5f-5eaf-ae2d-af9c8c7e1290",
            "activity-20f562af-c06f-524b-9c0f-b0c6d0e21656",
        ),
        message=HomeMessage(
            "Time for the conservatory",
            "Choose a little work to make tomorrow afternoon comfortable.",
        ),
        context=(
            ContextItem(
                "Conservatory afternoon",
                "2 January 2027",
                "calendar-c363c006-d155-599d-8892-f718acf2ccc5",
            ),
        ),
    ),
    HomeSelection(
        household_id="household-3b4c5d6e-7f8g-9h0i-1j2k-3l4m5n6o7p8q",
        activity_ids=(
            "activity-ecb89241-a2ed-57d9-b8a4-2a4d75f873ea",
            "activity-37fdedf2-c253-5a6d-8fea-c07cd19681b0",
        ),
        message=HomeMessage(
            "A workshop demonstration tomorrow",
            "Make space for the next invention, or choose a smaller task.",
        ),
        context=(
            ContextItem(
                "Workshop demonstration",
                "2 January 2027",
                "calendar-5219215f-1d15-5159-94d7-0ab659c2c246",
            ),
        ),
    ),
    HomeSelection(
        household_id="household-4c5d6e7f-8g9h-0i1j-2k3l-4m5n6o7p8q9r",
        activity_ids=(
            "activity-e3c598e4-98fa-50f2-b937-3a51e811f8a6",
            "activity-398dd784-b9a1-536f-ab06-64dda25a4298",
        ),
        message=HomeMessage(
            "Preparing for a guest",
            "A visiting river spirit is expected tomorrow.",
        ),
        context=(
            ContextItem(
                "Visiting river spirit",
                "2 January 2027",
                "calendar-b829a4e0-1a23-5bac-8557-26bd3860cbfc",
            ),
        ),
    ),
)
